"""Build a self-contained comparison from the exact Python verifier."""

from dataclasses import replace
from html import escape
from pathlib import Path

from verify import example, verify


def highlight(line, start, stop):
    """Show the selected slice. A visible space is a display convention only."""
    selected = line[start:stop]
    leading = len(selected) - len(selected.lstrip(" "))
    visible = "␠" * leading + selected[leading:]
    return f"{escape(line[:start])}<mark>{escape(visible)}</mark>{escape(line[stop:])}"


def cases():
    record, quote = example()
    for label, candidate in [
        ("81 litres", replace(quote, words="81 litres")),
        ("18 litres", quote),
        ("Moved span", replace(quote, start=quote.start - 1, stop=quote.stop - 1)),
        ("Old revision", replace(quote, edition=2)),
        ("Wrong source", replace(quote, document="cistern-08")),
    ]:
        a, b = candidate.start, candidate.stop
        span = f"[{a}, {b})"
        heading = f"{record.document} · v{record.edition} · {span}"
        metadata = f"{candidate.document} · v{candidate.edition} · {span}"
        yield (
            label, heading, highlight(record.line, a, b),
            verify(record, candidate), metadata, candidate.words,
        )


def page():
    buttons = []
    panels = []
    reasons = {
        "Text differs": "Compare the highlighted characters with the proposed quote.",
        "Exact match": "The document, revision, location and wording all match.",
        "Stale edition": "The draft cites a different version of the same document.",
        "Wrong document": "The draft cites a different document.",
        "Invalid span": "The selected range lies outside the trusted record.",
    }
    for i, (label, heading, body, status, metadata, words) in enumerate(cases()):
        buttons.append(
            f'<button type="button" aria-pressed="{str(i == 0).lower()}" '
            f'aria-controls="case-{i}">{escape(label)}</button>'
        )
        hidden = " hidden" if i else ""
        reason = reasons[status]
        if status == "Text differs" and label == "Moved span":
            reason = "The selection starts one character early. ␠ marks a space. The final “s” falls outside."
        elif status == "Text differs" and label == "81 litres":
            reason = "Check the order of the digits in the highlighted reading."
        panels.append(
            f'<section id="case-{i}"{hidden}>'
            f'<div><small>Trusted source</small><p class="meta">{escape(heading)}</p>'
            f'<blockquote>{body}</blockquote></div>'
            f'<div><small>Proposed quote</small><p class="meta">{escape(metadata)}</p>'
            f'<blockquote>“{escape(words)}”</blockquote></div>'
            f'<footer><h2>{escape(status)}</h2><p>{escape(reason)}</p></footer></section>'
        )
    template = Path(__file__).with_name("layout.html").read_text(encoding="utf-8")
    return template.replace("@buttons", "\n".join(buttons)).replace("@panels", "\n".join(panels))


if __name__ == "__main__":
    Path(__file__).with_name("demo.html").write_text(page(), encoding="utf-8", newline="\n")
