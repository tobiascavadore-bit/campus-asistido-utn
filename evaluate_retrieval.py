"""Evaluate retrieval against a small, fixed, synthetic benchmark."""

import json
from datetime import date
from pathlib import Path
from statistics import mean

from campus.retrieval import Corpus

CASES = (
    ("acceso anterior", "No puedo ingresar al aula. Olvidé la contraseña.", date(2025, 12, 20), {"AUL-01@1"}),
    ("acceso actualizado", "No puedo ingresar al aula. Olvidé la contraseña.", date(2026, 1, 2), {"AUL-01@2"}),
    ("curso ausente", "El curso de mi inscripción no aparece en Mis cursos.", date(2026, 3, 1), {"AUL-02@1"}),
    ("fechas", "¿Dónde confirmo la fecha de cierre de esta actividad?", date(2026, 3, 1), {"CAL-01@1"}),
    ("certificado", "Quiero descargar el certificado del curso que terminé.", date(2026, 3, 1), {"CER-01@1"}),
    ("consulta mixta", "No puedo entrar al aula y necesito ver la fecha de entrega.", date(2026, 3, 1), {"AUL-01@2", "CAL-01@1"}),
    ("sin respaldo", "¿Cuál es el menú del comedor universitario?", date(2026, 3, 1), set()),
    ("ambiguo", "Quiero resolver algo del curso, ¿qué puedo hacer?", date(2026, 3, 1), set()),
)


def main():
    corpus = Corpus(Path(__file__).parent / "campus" / "corpus.json")
    results = []
    for name, query, day, expected in CASES:
        found = {source.ref for source in corpus.search(query, day)}
        hits = len(found & expected)
        results.append({
            "case": name,
            "date": day.isoformat(),
            "expected": sorted(expected),
            "returned": sorted(found),
            "precision": (hits / len(found) if found else 0.0) if expected else None,
            "recall": (hits / len(expected)) if expected else None,
            "abstained": not found,
            "superseded_or_expired": sorted(found - corpus.active(day).keys()),
        })
    scored = [result for result in results if result["expected"]]
    unsupported = [result for result in results if not result["expected"]]
    summary = {
        "cases": len(results),
        "k_max": 3,
        "macro_precision_at_most_3": mean(row["precision"] for row in scored),
        "macro_recall_at_most_3": mean(row["recall"] for row in scored),
        "correct_abstentions": sum(row["abstained"] for row in unsupported),
        "unsupported_cases": len(unsupported),
        "invalid_version_hits": sum(len(row["superseded_or_expired"]) for row in results),
        "example_cases": results,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
