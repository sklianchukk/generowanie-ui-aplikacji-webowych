from __future__ import annotations

import re

# ```html ... ``` (or a bare ``` ... ```) anywhere in the response.
_FENCED_BLOCK = re.compile(
    r"```[ \t]*(?:html|HTML)?[ \t]*\r?\n(.*?)(?:\r?\n)?```", re.DOTALL
)
# Unclosed fence, e.g. when the model output was cut off mid-block.
_OPEN_FENCE = re.compile(r"```[ \t]*(?:html|HTML)?[ \t]*\r?\n(.*)\Z", re.DOTALL)
_DOCUMENT_START = re.compile(r"<!DOCTYPE\s+html[^>]*>|<html[\s>]", re.IGNORECASE)
_DOCUMENT_END = re.compile(r"</html\s*>", re.IGNORECASE)


def extract_html(raw: str) -> str:
    """Return the HTML document contained in a model response.

    Handles plain HTML, Markdown code blocks and HTML surrounded by commentary.
    Falls back to the stripped text when no HTML document can be found.
    """
    text = (raw or "").strip()
    if not text:
        return ""

    document = _find_document(text)
    if document is not None:
        return document

    fenced = _FENCED_BLOCK.search(text) or _OPEN_FENCE.search(text)
    if fenced:
        inner = fenced.group(1).strip()
        return _find_document(inner) or inner

    return text


def _find_document(text: str) -> str | None:
    """Slice <!DOCTYPE html>…</html>; a missing </html> keeps the rest of the text."""
    start = _DOCUMENT_START.search(text)
    if start is None:
        return None
    ends = list(_DOCUMENT_END.finditer(text, start.start()))
    if ends:
        return text[start.start() : ends[-1].end()].strip()
    # Truncated response: return what we have and leave completeness checks to the caller.
    return _strip_trailing_fence(text[start.start() :])


def _strip_trailing_fence(text: str) -> str:
    return text.rstrip().removesuffix("```").strip()
