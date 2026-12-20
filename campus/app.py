import json
import hashlib
import hmac
import logging
import os
import re
import secrets
import time
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from .contracts import NewTicket, ReviewedText, Revision
from .drafting import InferenceUnavailable, generate_draft, redact, sample_draft
from .retrieval import Corpus
from .storage import Tickets

PACKAGE = Path(__file__).parent
WEB = PACKAGE / "static"
COOKIE = "campus_demo"
LOG = logging.getLogger("uvicorn.error")


class LimitRequestBody:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or scope["method"] != "POST" or not scope["path"].startswith("/api/"):
            await self.app(scope, receive, send)
            return
        body = bytearray()
        while True:
            event = await receive()
            if event["type"] == "http.disconnect":
                return
            if len(body) + len(event["body"]) > 12000:
                response = JSONResponse({"detail": "La solicitud es demasiado extensa."}, status_code=413)
                await response(scope, receive, send)
                return
            body.extend(event["body"])
            if not event.get("more_body"):
                break
        pending = True

        async def replay():
            nonlocal pending
            if pending:
                pending = False
                return {"type": "http.request", "body": bytes(body), "more_body": False}
            return await receive()

        await self.app(scope, replay, send)


def create_app(database: Path, corpus_path: Path = PACKAGE / "corpus.json") -> FastAPI:
    mode = os.getenv("CAMPUS_MODE", "demo")
    if mode not in {"demo", "ollama", "llama.cpp", "groq"}:
        raise ValueError("Modo de inferencia desconocido")
    headers = {}
    if mode == "llama.cpp":
        model = os.getenv("LLAMA_MODEL", "qwen2.5-1.5b-instruct")
        inference_url = os.getenv("LLAMA_URL", "http://127.0.0.1:8091")
    elif mode == "groq":
        model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
        inference_url = "https://api.groq.com/openai"
        key = os.getenv("GROQ_API_KEY")
        if not key:
            raise ValueError("Configurá GROQ_API_KEY en el servidor")
        headers = {"Authorization": f"Bearer {key}"}
    else:
        model = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
        inference_url = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434")
    corpus = Corpus(corpus_path)
    store = Tickets(database)
    running: set[str] = set()
    signing_key = os.getenv("CAMPUS_SESSION_SECRET", "").encode() or secrets.token_bytes(32)
    public_origin = os.getenv("RENDER_EXTERNAL_URL", "").rstrip("/")

    def sign(session: str) -> str:
        return hmac.new(signing_key, session.encode(), hashlib.sha256).hexdigest()

    def verified_session(request: Request) -> str | None:
        value = request.cookies.get(COOKIE, "")
        session, _, signature = value.partition(".")
        if re.fullmatch(r"[a-f0-9]{64}", session) and hmac.compare_digest(signature, sign(session)):
            return session
        return None

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        async with httpx.AsyncClient(
            base_url=inference_url,
            timeout=httpx.Timeout(24, connect=2), trust_env=False, headers=headers,
        ) as client:
            app.state.inference = client
            yield

    app = FastAPI(title="Mesa de Ayuda · Campus", version="0.1.0", lifespan=lifespan)
    app.mount("/static", StaticFiles(directory=WEB), name="static")

    @app.exception_handler(RequestValidationError)
    async def invalid_input(_: Request, __: RequestValidationError):
        return JSONResponse({"detail": "Revisá el texto y los campos requeridos."}, status_code=422)

    @app.middleware("http")
    async def browser_headers(request: Request, call_next):
        # The demo frontend sends same-origin JSON. Reject cross-origin writes.
        if request.method == "POST":
            if request.headers.get("sec-fetch-site") not in (None, "same-origin", "none"):
                return JSONResponse({"detail": "Solicitud de otro sitio."}, status_code=403)
            origin = request.headers.get("origin")
            expected_origin = public_origin or f"{request.url.scheme}://{request.url.netloc}"
            if origin and origin != expected_origin:
                return JSONResponse({"detail": "Origen no autorizado."}, status_code=403)
            if request.headers.get("content-type", "").partition(";")[0] != "application/json":
                return JSONResponse({"detail": "Se esperaba una solicitud JSON."}, status_code=415)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        if request.url.path == "/":
            response.headers["Content-Security-Policy"] = (
                "default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
            )
        return response

    app.add_middleware(LimitRequestBody)

    def owner(request: Request) -> str:
        value = verified_session(request)
        if value is None:
            raise HTTPException(401, "Volvé a abrir la bandeja para iniciar una sesión.")
        return value

    def limited(request: Request, session: str, action: str, limit: int) -> None:
        ip = request.client.host if request.client else "local"
        if not store.consume(
            (f"{action}:session:{session}", limit),
            (f"{action}:ip:{ip}", limit * 3),
            (f"{action}:global", limit * 8),
        ):
            raise HTTPException(429, "Alcanzaste el límite temporal. Probá de nuevo en un minuto.")

    def current(session: str, ticket_id: str, revision: int) -> dict:
        ticket = store.get(session, ticket_id)
        if ticket is None:
            raise HTTPException(404, "No encontramos esa consulta.")
        if ticket["revision"] != revision or ticket["state"] == "resolved":
            raise HTTPException(409, "La consulta cambió. Revisá su estado antes de continuar.")
        return ticket

    def update(session: str, ticket: dict, state: str, data: dict) -> dict:
        result = store.update(session, ticket, state, data)
        if result is None:
            raise HTTPException(409, "La consulta cambió mientras trabajabas. Volvé a abrirla.")
        return result

    @app.get("/", include_in_schema=False)
    def index(request: Request) -> Response:
        response = FileResponse(WEB / "index.html", headers={"Cache-Control": "no-store"})
        if verified_session(request) is None:
            session = secrets.token_hex(32)
            response.set_cookie(
                COOKIE, f"{session}.{sign(session)}", httponly=True, samesite="strict",
                secure=bool(public_origin) or request.url.scheme == "https",
            )
        return response

    @app.get("/api/status")
    def status() -> dict:
        return {"mode": mode, "model": model if mode != "demo" else None}

    @app.get("/api/tickets")
    def list_tickets(request: Request) -> list[dict]:
        return store.list(owner(request))

    @app.post("/api/tickets", status_code=201)
    def create_ticket(payload: NewTicket, request: Request) -> dict:
        session = owner(request)
        limited(request, session, "tickets", 15)
        query = redact(payload.query)
        if len(query) < 15:
            raise HTTPException(422, "Describí la consulta sin incluir datos personales.")
        return store.create(session, query)

    @app.post("/api/tickets/{ticket_id}/draft")
    async def draft(ticket_id: str, payload: Revision, request: Request) -> dict:
        session = owner(request)
        ticket = current(session, ticket_id, payload.revision)
        if ticket_id in running:
            raise HTTPException(409, "Ya se está preparando un borrador para esta consulta.")
        if len(running) >= 3:
            raise HTTPException(429, "Hay varias consultas en proceso. Probá en un momento.")
        limited(request, session, "draft", 6)
        running.add(ticket_id)
        start = time.perf_counter()
        result = None
        try:
            sources = corpus.search(ticket["query"], date.today())
            if sources:
                if mode == "demo":
                    result = sample_draft(sources)
                else:
                    try:
                        result = await generate_draft(
                            request.app.state.inference, mode, model, ticket["query"], sources,
                        )
                    except InferenceUnavailable:
                        pass
            active = corpus.active(date.today())
            if result and all(ref in active for ref in result.draft.refs):
                data = {
                    **result.draft.model_dump(), "origin": result.origin,
                    "sources": [active[ref].as_context() for ref in result.draft.refs],
                }
                saved = update(session, ticket, "review", data)
            else:
                message = "Revisá la consulta y redactá una respuesta manual."
                if not sources:
                    message = "No encontramos una fuente vigente para esta consulta. Redactá la respuesta manualmente."
                elif result is None:
                    message = "El modelo no pudo preparar un borrador. Podés redactar la respuesta manualmente."
                saved = update(session, ticket, "manual", {"message": message})
            LOG.info("draft %s", json.dumps({
                "ticket": ticket_id, "payload": payload.model_dump(), "http": 200,
                "state": saved["state"], "mode": mode, "model": model if mode != "demo" else None,
                "refs": saved["data"].get("refs", []),
                "elapsed_ms": round((time.perf_counter() - start) * 1000, 2),
                "provider_http": result.provider_status if result else None,
                "prompt_tokens": result.prompt_tokens if result else None,
                "completion_tokens": result.completion_tokens if result else None,
            }))
            return saved
        finally:
            running.remove(ticket_id)

    @app.post("/api/tickets/{ticket_id}/approve")
    def approve(ticket_id: str, payload: ReviewedText, request: Request) -> dict:
        session = owner(request)
        limited(request, session, "review", 20)
        ticket = current(session, ticket_id, payload.revision)
        data = ticket["data"]
        refs = data.get("refs", [])
        if ticket["state"] != "review" or not refs or not set(refs) <= corpus.active(date.today()).keys():
            raise HTTPException(422, "Para aprobar el borrador necesitás fuentes vigentes. Usá la redacción manual.")
        return update(session, ticket, "resolved", {**data, "reply": redact(payload.reply)})

    @app.post("/api/tickets/{ticket_id}/manual")
    def manual(ticket_id: str, payload: ReviewedText, request: Request) -> dict:
        session = owner(request)
        limited(request, session, "review", 20)
        ticket = current(session, ticket_id, payload.revision)
        return update(session, ticket, "resolved", {"origin": "manual", "reply": redact(payload.reply)})

    return app


def app_factory() -> FastAPI:
    return create_app(Path(os.getenv("CAMPUS_DB", "runtime/campus.sqlite3")))
