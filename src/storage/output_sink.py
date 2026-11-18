from __future__ import annotations

import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass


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
        """Persist generated HTML content and return a SinkEntry reference."""

    @staticmethod
    def _make_filename(base: str | None, ext: str = "html") -> str:
        if base:
            return base if base.endswith(f".{ext}") else f"{base}.{ext}"
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"generated_{ts}.{ext}"
