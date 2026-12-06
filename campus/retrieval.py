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

    def search(self, query: str, on: date, limit: int = 3) -> list[Source]:
        query_terms = terms(query)
        scored = [
            (len(query_terms & self.keywords[source.ref]), source)
            for source in self.active(on).values()
        ]
        scored.sort(key=lambda row: (-row[0], row[1].ref))
        return [source for score, source in scored if score >= 2][:limit]
