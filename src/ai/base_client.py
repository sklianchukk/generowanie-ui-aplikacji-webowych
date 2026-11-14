from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Iterator


@dataclass
class ChatMessage:
    """Single turn in a chat conversation."""

    role: str  # "user" or "assistant"
    content: str


class CodeGeneratorClient(ABC):
    """Contract for multimodal sketch-to-code generators."""

    @abstractmethod
    def generate_from_sketch(
        self,
        image_bytes: bytes,
        image_mime: str,
        description: str,
        system_prompt: str,
    ) -> str:
        """Generate a standalone HTML document from a sketch image."""


class ChatAssistantClient(ABC):
    """Contract for multi-turn chat assistants."""

    @abstractmethod
    def send_message(self, message: str, history: list[ChatMessage]) -> str:
        """Return the full assistant reply."""

    @abstractmethod
    def stream_message(
        self, message: str, history: list[ChatMessage]
    ) -> Iterator[str]:
        """Yield chunks of the assistant reply as they arrive."""
