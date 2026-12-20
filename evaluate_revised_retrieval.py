"""Re-run the December 6 benchmark after revising domain rules."""

from pathlib import Path
from compare_retrieval import EVALUATION, summarize
from campus.retrieval import Corpus
import json

corpus = Corpus(Path(__file__).parent / "campus/corpus.json")
rows = []
for query, day, expected in EVALUATION:
    found = {source.ref for source in corpus.search(query, day)}
    rows.append({
        "query": query, "date": day.isoformat(), "expected": sorted(expected),
        "returned": sorted(found), "invalid_versions": sorted(found - corpus.active(day).keys()),
    })
print(json.dumps({"metrics": summarize(rows), "cases": rows}, indent=2, ensure_ascii=False))
