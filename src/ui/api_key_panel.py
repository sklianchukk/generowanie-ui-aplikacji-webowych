from __future__ import annotations

from typing import Callable, Optional

import streamlit as st

from src.state.state_store import StateStore


class ApiKeyPanel:
    """Collects the user's Gemini API key via an injected StateStore."""

    _STORE_KEY = "user_gemini_api_key"

    def __init__(
        self,
        store: StateStore,
        on_clear: Callable[[], None] | None = None,
    ) -> None:
        self._store = store
        self._on_clear = on_clear

    def render(self) -> Optional[str]:
        with st.sidebar:
            st.subheader("Gemini API Key")
            self._render_body()

        return self._store.get(self._STORE_KEY) or None

    def _render_body(self) -> None:
        active: str = self._store.get(self._STORE_KEY, "")

        if active:
            st.success("API key is set.")
            if st.button("Clear key", use_container_width=True):
                self._store.delete(self._STORE_KEY)
                if self._on_clear is not None:
                    self._on_clear()
                st.rerun()

            if st.button("Clear all saved data", use_container_width=True):
                self._store.clear()
                if self._on_clear is not None:
                    self._on_clear()
                st.rerun()
            return

        st.info(
            "Enter your personal Gemini API key below. "
            "It stays isolated to your session and is sent only to the Gemini API."
        )

        raw = st.text_input(
            "API key",
            type="password",
            placeholder="AIza...",
            label_visibility="collapsed",
        )

        if st.button("Apply", type="primary", use_container_width=True):
            cleaned = raw.strip()
            if cleaned:
                self._store.set(self._STORE_KEY, cleaned)
                st.rerun()
            else:
                st.warning("Key cannot be empty.")
