from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

from src.config.prompts import (
    DEFAULT_CHAT_SYSTEM_PROMPT,
    DEFAULT_GENERATOR_SYSTEM_PROMPT,
)


@dataclass(frozen=True)
class AppSettings:
    """Runtime settings loaded from .streamlit/secrets.toml or Streamlit Cloud Secrets."""

    generator_model: str
    chat_model: str
    outputs_dir: str
    system_prompt: str
    chat_system_prompt: str


class SettingsLoader:
    """Loads AppSettings from a mapping (defaults to st.secrets)."""

    # Set these in .streamlit/secrets.toml (local) or App Settings -> Secrets (Cloud).
    _FALLBACKS = {
        "GENERATOR_MODEL": "gemini-3.8-flash",
        "CHAT_MODEL": "gemini-3.5-flash-lite",
        "OUTPUTS_DIR": "outputs",
        "SYSTEM_PROMPT": DEFAULT_GENERATOR_SYSTEM_PROMPT,
        "CHAT_SYSTEM_PROMPT": DEFAULT_CHAT_SYSTEM_PROMPT,
    }

    def __init__(self, source: Mapping[str, Any] | None = None) -> None:
        self._source = source

    def load(self) -> AppSettings:
        return AppSettings(
            generator_model=self._read("GENERATOR_MODEL"),
            chat_model=self._read("CHAT_MODEL"),
            outputs_dir=self._read("OUTPUTS_DIR"),
            system_prompt=self._read("SYSTEM_PROMPT"),
            chat_system_prompt=self._read("CHAT_SYSTEM_PROMPT"),
        )

    def _read(self, key: str) -> str:
        default = self._FALLBACKS[key]
        try:
            source = self._source if self._source is not None else st.secrets
            value = source.get(key)
        except (StreamlitSecretNotFoundError, FileNotFoundError):
            return default

        if isinstance(value, str) and value.strip():
            return value
        return default
