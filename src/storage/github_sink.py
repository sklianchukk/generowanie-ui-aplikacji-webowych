from __future__ import annotations

from src.storage.output_sink import OutputSink, SinkEntry


class GitHubSink(OutputSink):
    """Placeholder sink for pushing generated HTML to GitHub Pages via the REST API."""

    name = "GitHubSink"

    def __init__(
        self,
        token: str = "",       # Would be set by the client
        repo_owner: str = "",  # Would be set by the client
        repo_name: str = "",   # Would be set by the client
        branch: str = "main",
    ) -> None:
        self._token = token
        self._repo_owner = repo_owner
        self._repo_name = repo_name
        self._branch = branch

    def write(self, content: str, filename: str | None = None) -> SinkEntry:
        # Needs to be set: implement GitHub REST API file push & GitHub Pages trigger
        raise NotImplementedError(
            "GitHubSink is not implemented yet. "
            "It will push the generated HTML to GitHub and return the Pages URL."
        )
