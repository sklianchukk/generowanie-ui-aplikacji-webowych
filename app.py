from __future__ import annotations

import streamlit as st

from src.ai.client_registry import ClientRegistry
from src.config.settings import SettingsLoader
from src.state.session_store import SessionStateStore
from src.state.state_store import StateStore
from src.ui.api_key_panel import ApiKeyPanel
from src.ui.layout import AppLayout


def _build_state_store() -> StateStore:
    return SessionStateStore()


def main() -> None:
    st.set_page_config(page_title="Sketch to Web App Generator", layout="wide")

    store = _build_state_store()
    store.hydrate()
    client_registry = ClientRegistry()

    try:
        _ = SettingsLoader().load()
        api_key = ApiKeyPanel(store=store, on_clear=client_registry.invalidate).render()

        if not api_key:
            st.title("Sketch to Web App Generator")
            st.info(
                "Enter your Gemini API key in the sidebar to get started. "
                "It stays isolated to your session and is never saved on the server."
            )
            st.stop()

        AppLayout().render()
    finally:
        store.flush()


if __name__ == "__main__":
    main()
