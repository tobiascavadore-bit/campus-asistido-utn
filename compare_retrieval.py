"""Compare lexical and multilingual E5 retrieval on fixed synthetic queries."""

import argparse
import json
import time
from datetime import date
from pathlib import Path
from statistics import mean

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from campus.retrieval import Corpus


BEFORE = date(2025, 12, 20)
AFTER = date(2026, 3, 1)
CALIBRATION = (
    ("Recuperar la contraseña para entrar al aula", AFTER, {"AUL-01@2"}),
    ("Descargar la constancia al finalizar", AFTER, {"CER-01@1"}),
    ("¿Dónde publican el menú del comedor?", AFTER, set()),
    ("¿Cuál es el teléfono de la biblioteca?", AFTER, set()),
)
EVALUATION = (
    ("Perdí la clave y no logro iniciar sesión.", BEFORE, {"AUL-01@1"}),
    ("Perdí la clave y no logro iniciar sesión.", AFTER, {"AUL-01@2"}),
    ("Mi materia no está en el listado de aulas.", AFTER, {"AUL-02@1"}),
    ("¿Hasta cuándo se puede subir el práctico?", AFTER, {"CAL-01@1"}),
    ("¿Cómo obtengo el comprobante de que terminé la cursada?", AFTER, {"CER-01@1"}),
    ("No puedo acceder al aula y necesito confirmar el vencimiento de una entrega.", AFTER, {"AUL-01@2", "CAL-01@1"}),
    ("¿Dónde estaciono la bicicleta cuando voy a la facultad?", AFTER, set()),
    ("¿Pueden decirme si puedo pagar la cuota con tarjeta?", AFTER, set()),
    ("No me queda claro qué tengo que hacer, ¿me pueden ayudar?", AFTER, set()),
)
THRESHOLDS = (0.70, 0.75, 0.80, 0.82, 0.84, 0.86, 0.88)


def encode(session, tokenizer, texts):
    rows = tokenizer.encode_batch(texts)
    mask = np.array([row.attention_mask for row in rows], dtype=np.int64)
    values = {
        "input_ids": np.array([row.ids for row in rows], dtype=np.int64),
        "attention_mask": mask,
        "token_type_ids": np.array([row.type_ids for row in rows], dtype=np.int64),
    }
    feed = {field.name: values[field.name] for field in session.get_inputs()}
    hidden, *_ = session.run(None, feed)
    pooled = (hidden * mask[..., None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
    return pooled / np.linalg.norm(pooled, axis=1, keepdims=True)


def summarize(rows):
    answered = [row for row in rows if row["expected"]]
    unsupported = [row for row in rows if not row["expected"]]
    def hits(row):
        return len(set(row["expected"]) & set(row["returned"]))

    return {
        "precision_at_most_3": mean(hits(row) / len(row["returned"]) if row["returned"] else 0 for row in answered),
        "recall_at_most_3": mean(hits(row) / len(row["expected"]) for row in answered),
        "correct_abstentions": sum(not row["returned"] for row in unsupported),
        "unsupported_cases": len(unsupported),
        "invalid_version_hits": sum(len(row["invalid_versions"]) for row in rows),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model_dir", type=Path, help="Directory with tokenizer.json and model_int8.onnx")
    args = parser.parse_args()
    corpus = Corpus(Path(__file__).parent / "campus" / "corpus.json")
    tokenizer = Tokenizer.from_file(str(args.model_dir / "tokenizer.json"))
    tokenizer.enable_truncation(max_length=512)
    tokenizer.enable_padding(pad_id=tokenizer.token_to_id("<pad>"), pad_token="<pad>")
    options = ort.SessionOptions()
    options.intra_op_num_threads = 4
    session = ort.InferenceSession(
        str(args.model_dir / "model_int8.onnx"), sess_options=options,
        providers=["CPUExecutionProvider"],
    )
    docs = [f"passage: {source.title}. {source.body}" for source in corpus.sources]
    vectors = dict(zip((source.ref for source in corpus.sources), encode(session, tokenizer, docs), strict=True))

    def rank(cases):
        rows = []
        for query, day, expected in cases:
            start = time.perf_counter()
            vector = encode(session, tokenizer, [f"query: {query}"])[0]
            active = set(corpus.active(day))
            scores = sorted(
                ((ref, float(vector @ vectors[ref])) for ref in active),
                key=lambda item: (-item[1], item[0]),
            )[:3]
            rows.append((query, day, expected, active, scores, (time.perf_counter()-start)*1000))
        return rows

    def rows_at(rows, threshold):
        result = []
        for query, day, expected, active, scores, ms in rows:
            start = time.perf_counter()
            returned = (
                [source.ref for source in corpus.search_lexical(query, day)]
                if threshold is None else [ref for ref, score in scores if score >= threshold]
            )
            elapsed = (time.perf_counter()-start)*1000 if threshold is None else ms
            result.append({
                "query": query, "date": day.isoformat(), "expected": sorted(expected),
                "returned": returned, "invalid_versions": sorted(set(returned) - active),
                "top_candidate": None if threshold is None or not scores else scores[0][0],
                "elapsed_ms": round(elapsed, 3),
            })
        return result

    calibration = rank(CALIBRATION)
    # Maximize exact set matches on calibration, favoring the higher cutoff on ties.
    def exact_matches(threshold):
        return sum(set(row["expected"]) == set(row["returned"]) for row in rows_at(calibration, threshold))

    cutoff = max(THRESHOLDS, key=lambda threshold: (exact_matches(threshold), threshold))
    evaluation = rank(EVALUATION)
    lexical = rows_at(evaluation, None)
    vector = rows_at(evaluation, cutoff)
    supported_vector = [row for row in vector if row["expected"]]
    print(json.dumps({
        "calibration_count": len(CALIBRATION), "evaluation_count": len(EVALUATION),
        "threshold": cutoff, "threshold_candidates": THRESHOLDS,
        "e5_top1_hits_before_cutoff": sum(row["top_candidate"] in row["expected"] for row in supported_vector),
        "supported_cases": len(supported_vector),
        "lexical": summarize(lexical), "e5": summarize(vector),
        "lexical_cases": lexical, "e5_cases": vector,
    }, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
