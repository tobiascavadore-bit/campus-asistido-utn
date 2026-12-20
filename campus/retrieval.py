import json
import re
import unicodedata
from dataclasses import dataclass
from datetime import date
from pathlib import Path


@dataclass(frozen=True)
class Source:
    id: str
    version: int
    title: str
    body: str
    valid_from: str
    keywords: list[str]
    valid_until: str | None = None

    @property
    def ref(self) -> str:
        return f"{self.id}@{self.version}"

    def as_context(self) -> dict[str, str]:
        return {"ref": self.ref, "title": self.title, "body": self.body}


def terms(text: str) -> set[str]:
    normalized = unicodedata.normalize("NFKD", text.casefold())
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    return set(re.findall(r"[a-z]+", normalized))


class Corpus:
    def __init__(self, path: Path):
        self.sources = tuple(Source(**row) for row in json.loads(path.read_text(encoding="utf-8")))
        self.keywords = {source.ref: terms(" ".join(source.keywords)) for source in self.sources}

    def active(self, on: date) -> dict[str, Source]:
        day = on.isoformat()
        latest = {}
        for source in sorted(self.sources, key=lambda item: item.version):
            if source.valid_from <= day and (source.valid_until is None or day <= source.valid_until):
                latest[source.id] = source
        return {source.ref: source for source in latest.values()}

    def search_lexical(self, query: str, on: date, limit: int = 3) -> list[Source]:
        query_terms = terms(query)
        scored = [
            (len(query_terms & self.keywords[source.ref]), source)
            for source in self.active(on).values()
        ]
        scored.sort(key=lambda row: (-row[0], row[1].ref))
        return [source for score, source in scored if score >= 2][:limit]

    def search(self, query: str, on: date, limit: int = 3) -> list[Source]:
        """Retrieve only current articles when there is an unambiguous domain signal."""
        words = terms(query)
        # Different expressions of the intent are mapped to versioned topic IDs.
        # Generic mentions of a course or an aula alone do not identify a problem.
        signals = {
            "AUL-01": (
                {"contrasena", "clave", "credenciales", "login", "acceso", "ingreso", "sesion"},
                {"acceder", "ingresar", "entrar", "iniciar"} & words and {"aula", "campus", "sesion"} & words,
            ),
            "AUL-02": (
                {"desaparecio", "matricula", "inscripcion", "figura", "aparece"},
                {"visible", "listado", "lista", "registrado", "habilitado"} & words and {"curso", "cursos", "materia", "aula", "aulas"} & words,
            ),
            "CAL-01": (
                {"cronograma", "calendario", "vencimiento", "plazo", "fecha", "fechas", "deadline", "prorroga"},
                {"cuando", "cierre", "vence", "vencen", "tarde"} & words and {"entrega", "actividad", "parcial", "examen", "practico", "tarea"} & words,
            ),
            "CER-01": (
                {"certificado", "certificados", "diploma", "diplomas", "constancia", "certificacion"},
                {"comprobante", "acreditar", "acredite"} & words and {"cursada", "curso", "termine", "finalice", "aprobe"} & words,
            ),
        }
        # Potentially unrelated requests are sent to manual review when explicit
        # high-risk instructions or unrelated administrative domains appear.
        if words & {"pago", "pagar", "tarjeta", "comedor", "bicicleta", "biblioteca", "factura"}:
            return []
        result = []
        for source in self.active(on).values():
            matched, combined = signals.get(source.id, (set(), False))
            if words & matched or combined:
                result.append(source)
        return result[:limit]
