from __future__ import annotations

from pathlib import Path

from src.storage.output_sink import OutputSink, SinkEntry


class FileSink(OutputSink):
    """Writes generated HTML files to a local directory."""

    name = "FileSink"

    def __init__(self, outputs_dir: str = "outputs") -> None:
        self._dir = Path(outputs_dir).resolve()
        self._dir.mkdir(parents=True, exist_ok=True)

    def write(self, content: str, filename: str | None = None) -> SinkEntry:
        name = self._make_filename(filename)
        dest = (self._dir / name).resolve()
        if dest.parent != self._dir:
            raise ValueError("Invalid output filename.")

        dest.write_text(content, encoding="utf-8")
        return SinkEntry(sink_name=self.name, reference=dest.name, label=name)
