"""Measure the HTTP workflow against a running instance using synthetic tickets."""

import argparse
import json
import time

import httpx


CASES = (
    ("acceso", "No puedo ingresar al aula virtual y olvidé mi contraseña.", "Acceso", "AUL-01@2"),
    ("calendario", "¿Dónde consulto la fecha de cierre de una actividad?", "Calendario", "CAL-01@1"),
    ("certificado", "¿Dónde puedo descargar mi certificado al final de la cursada?", "Certificados", "CER-01@1"),
    ("sin fuente", "Quiero consultar por el menú del comedor universitario.", None, None),
)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8080")
    args = parser.parse_args()
    results = []
    with httpx.Client(base_url=args.url, timeout=30, trust_env=False) as client:
        client.get("/").raise_for_status()
        status_response = client.get("/api/status")
        status_response.raise_for_status()
        status = status_response.json()
        if status["mode"] == "demo":
            parser.error("Iniciá el servidor con un modelo real para esta evaluación.")
        for name, query, category, ref in CASES:
            created = client.post("/api/tickets", json={"query": query})
            created.raise_for_status()
            ticket = created.json()
            started = time.perf_counter()
            response = client.post(
                f"/api/tickets/{ticket['id']}/draft", json={"revision": ticket["revision"]},
            )
            elapsed = (time.perf_counter() - started) * 1000
            response.raise_for_status()
            result = response.json()
            data = result["data"]
            if ref:
                passed = (
                    result["state"] == "review"
                    and data.get("origin") == status["mode"]
                    and data.get("category") == category
                    and data.get("refs") == [ref]
                    and not data.get("reply", "").endswith((":", "…", "..."))
                )
            else:
                passed = result["state"] == "manual"
            results.append({
                "case": name, "ticket_id": ticket["id"], "passed": passed,
                "response_code": response.status_code, "roundtrip_ms": round(elapsed, 2),
                "state": result["state"], "category": data.get("category"),
                "refs": data.get("refs", []), "reply": data.get("reply"),
            })
    print(json.dumps({"inference": status, "results": results}, ensure_ascii=False, indent=2))
    return 0 if all(row["passed"] for row in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
