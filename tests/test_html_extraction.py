from src.ai.html_extraction import extract_html

DOC = '<!DOCTYPE html>\n<html lang="en">\n<head><title>App</title></head>\n<body><h1>Hi</h1></body>\n</html>'


def test_plain_html_is_returned_unchanged():
    assert extract_html(DOC) == DOC


def test_markdown_code_block_with_language():
    assert extract_html(f"```html\n{DOC}\n```") == DOC


def test_markdown_code_block_without_language():
    assert extract_html(f"```\n{DOC}\n```") == DOC


def test_html_surrounded_by_commentary():
    raw = f"Here is your app:\n\n{DOC}\n\nLet me know if you want changes."
    assert extract_html(raw) == DOC


def test_code_block_surrounded_by_commentary():
    raw = f"Sure! Below is the code.\n```html\n{DOC}\n```\nEnjoy."
    assert extract_html(raw) == DOC


def test_doctype_is_case_insensitive():
    doc = DOC.replace("<!DOCTYPE html>", "<!doctype html>")
    assert extract_html(f"Result:\n{doc}") == doc


def test_html_without_doctype():
    doc = "<html><body><p>x</p></body></html>"
    assert extract_html(f"Output: {doc} done") == doc


def test_truncated_response_keeps_partial_document():
    raw = "```html\n<!DOCTYPE html>\n<html><body><div>"
    assert extract_html(raw) == "<!DOCTYPE html>\n<html><body><div>"


def test_truncated_response_with_closing_fence():
    raw = "```html\n<!DOCTYPE html>\n<html><body>\n```"
    assert extract_html(raw) == "<!DOCTYPE html>\n<html><body>"


def test_text_without_code_is_returned_stripped():
    assert extract_html("  I cannot generate this.  ") == "I cannot generate this."


def test_fenced_fragment_without_document():
    assert extract_html("```html\n<div>card</div>\n```") == "<div>card</div>"


def test_empty_response():
    assert extract_html("") == ""
    assert extract_html(None) == ""  # type: ignore[arg-type]
