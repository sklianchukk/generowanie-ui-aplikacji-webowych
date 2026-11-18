from __future__ import annotations

import re

_TOKEN_PATTERNS = re.compile(
    r"(AIza[0-9A-Za-z_-]{10,}|ghp_[0-9A-Za-z]{10,}|github_pat_[0-9A-Za-z_]{10,})"
)


def redact_error(exc: Exception, *secrets: str) -> str:
    """Return an error string with explicit secrets and common API key patterns masked."""
    message = str(exc)
    for secret in secrets:
        if secret:
            message = message.replace(secret, "[REDACTED]")
    return _TOKEN_PATTERNS.sub("[REDACTED]", message)
