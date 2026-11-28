from __future__ import annotations

from typing import Iterator

from google import genai
from google.genai import types

from src.ai.base_client import ChatAssistantClient, ChatMessage
from src.ai.error_utils import redact_error


class GeminiChatAssistant(ChatAssistantClient):
    """Chat assistant."""

    _ROLE_MAP = {
        "user": "user",
        "assistant": "model",
        "model": "model",
    }

    def __init__(
        self,
        api_key: str,
        model_name: str = "gemini-3.5-flash-lite",  # Should come from app settings
        system_prompt: str = "",
    ) -> None:
        self._api_key = api_key
        self._client = genai.Client(api_key=api_key)
        self._model_name = model_name
        self._system_prompt = system_prompt.strip()

    def send_message(self, message: str, history: list[ChatMessage]) -> str:
        try:
            chat = self._start_chat(history)
            response = chat.send_message(message)
            return response.text or ""
        except Exception as exc:
            raise RuntimeError(redact_error(exc, self._api_key)) from None

    def stream_message(
        self, message: str, history: list[ChatMessage]
    ) -> Iterator[str]:
        try:
            chat = self._start_chat(history)
            for chunk in chat.send_message_stream(message):
                if chunk.text:
                    yield chunk.text
        except Exception as exc:
            raise RuntimeError(redact_error(exc, self._api_key)) from None

    def _start_chat(self, history: list[ChatMessage]):
        sdk_history = [
            types.Content(
                role=self._ROLE_MAP.get(msg.role, "user"),
                parts=[types.Part.from_text(text=msg.content)],
            )
            for msg in history
        ]
        config = (
            types.GenerateContentConfig(system_instruction=self._system_prompt)
            if self._system_prompt
            else None
        )
        return self._client.chats.create(
            model=self._model_name,
            history=sdk_history or None,
            config=config,
        )
