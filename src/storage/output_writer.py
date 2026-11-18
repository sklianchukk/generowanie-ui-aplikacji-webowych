from __future__ import annotations

from dataclasses import dataclass, field

from src.storage.output_sink import OutputSink, SinkEntry


@dataclass
class WriteReport:
    """Aggregated outcome of writing content across all registered sinks."""

    successes: list[SinkEntry] = field(default_factory=list)
    failures: list[tuple[str, str]] = field(default_factory=list)


class OutputWriter:
    """Writes generated output across injected OutputSink instances."""

    def __init__(self, sinks: list[OutputSink] | None = None) -> None:
        self._sinks: list[OutputSink] = list(sinks or [])

    def add_sink(self, sink: OutputSink) -> None:
        if sink not in self._sinks:
            self._sinks.append(sink)

    def remove_sink(self, sink: OutputSink) -> None:
        if sink in self._sinks:
            self._sinks.remove(sink)

    def write(self, content: str, filename: str | None = None) -> WriteReport:
        report = WriteReport()
        for sink in self._sinks:
            try:
                report.successes.append(sink.write(content, filename))
            except Exception as exc:  # noqa: BLE001
                report.failures.append((sink.name, str(exc)))
        return report
