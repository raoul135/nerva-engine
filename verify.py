"""Check one quoted span against a separately selected fictional source."""
import json
from dataclasses import dataclass, replace
from pathlib import Path


@dataclass(frozen=True)
class Reading:
    document: str
    edition: int
    line: str


@dataclass(frozen=True)
class Citation:
    document: str
    edition: int
    start: int
    stop: int
    words: str


def verify(record: Reading, claim: Citation) -> str:
    """Return the first failed condition. Positions count Python code points."""
    if not record.document.strip() or claim.document != record.document:
        return "Wrong document"
    if type(claim.edition) is not int or claim.edition != record.edition:
        return "Stale edition"
    a, b = claim.start, claim.stop
    if type(a) is not int or type(b) is not int or not 0 <= a < b <= len(record.line):
        return "Invalid span"
    if not claim.words.strip() or record.line[a:b] != claim.words:
        return "Text differs"
    return "Exact match"


def example():
    path = Path(__file__).with_name("fixtures") / "reading.json"
    record = Reading(**json.loads(path.read_text(encoding="utf-8")))
    claim = Citation("cistern-07", 3, 29, 38, "18 litres")
    return record, claim


if __name__ == "__main__":
    record, original = example()
    print(record.line)
    print(" " * original.start + "^" * (original.stop - original.start))
    for candidate in (original, replace(original, words="81 litres")):
        print(f"{candidate.words}  /  {verify(record, candidate)}")
