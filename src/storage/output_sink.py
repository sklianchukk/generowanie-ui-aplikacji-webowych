from __future__ import annotations

import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
import re

_SAFE_CHARS = re.compile(r"[^A-Za-z0-9._-]")


@dataclass(frozen=True)
class SinkEntry:
    """Metadata describing an artefact written to an output sink."""

    sink_name: str
    reference: str
    label: str


class OutputSink(ABC):
    """Abstract destination for generated HTML output."""

    name: str = "OutputSink"

    @abstractmethod
    def write(self, content: str, filename: str | None = None) -> SinkEntry:
        """Persist generated HTML content (or a multi-file JSON bundle later)."""

    @staticmethod
    def sanitize_filename(base: str | None) -> str | None:
        if not base:
            return None
        cleaned = _SAFE_CHARS.sub("_", Path(base).name).lstrip(".")
        return cleaned or None

    @classmethod
    def _make_filename(cls, base: str | None, ext: str = "html") -> str:
        safe = cls.sanitize_filename(base)
        if safe:
            return safe if safe.endswith(f".{ext}") else f"{safe}.{ext}"
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"generated_{ts}.{ext}"
