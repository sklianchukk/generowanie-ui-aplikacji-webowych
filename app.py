from __future__ import annotations

import streamlit as st

from src.ai.base_client import ChatAssistantClient, CodeGeneratorClient
from src.ai.client_registry import ClientRegistry
from src.ai.gemini_chat import GeminiChatAssistant
from src.ai.gemini_generator import GeminiSingleHtmlGenerator
from src.config.settings import SettingsLoader
from src.state.browser_store import BrowserStorageStore
from src.state.session_store import SessionStateStore  # noqa: F401
from src.state.state_store import StateStore
from src.storage.file_sink import FileSink  # noqa: F401
from src.storage.github_sink import GitHubSink
from src.storage.output_writer import OutputWriter
from src.ui.api_key_panel import ApiKeyPanel
from src.ui.chat_panel import ChatPanel
from src.ui.code_panel import CodePanel
from src.ui.layout import AppLayout
from src.ui.sketch_panel import SketchPanel


def _build_state_store() -> StateStore:
    # Swap to SessionStateStore() for local testing without persistence.
    return BrowserStorageStore()


def main() -> None:
    st.set_page_config(page_title="Sketch to Web App Generator", layout="wide")

    store = _build_state_store()
    store.hydrate()
    client_registry = ClientRegistry()

    try:
        settings = SettingsLoader().load()
        api_key = ApiKeyPanel(store=store, on_clear=client_registry.invalidate).render()

        if not api_key:
            st.title("Sketch to Web App Generator")
            st.info(
                "Enter your Gemini API key in the sidebar to get started. "
                "It stays isolated to your session and is never saved on the server."
            )
            st.stop()

        generator: CodeGeneratorClient = client_registry.get_or_create(
            slot="generator",
            api_key=api_key,
            model_name=settings.generator_model,
            factory=lambda: GeminiSingleHtmlGenerator(
                api_key=api_key,
                model_name=settings.generator_model,
                base_system_prompt=settings.system_prompt,
            ),
        )
        assistant: ChatAssistantClient = client_registry.get_or_create(
            slot="assistant",
            api_key=api_key,
            model_name=settings.chat_model,
            factory=lambda: GeminiChatAssistant(
                api_key=api_key,
                model_name=settings.chat_model,
                system_prompt=settings.chat_system_prompt,
            ),
        )
        # Swap or add FileSink(settings.outputs_dir) here for local folder testing.
        publish_writer = OutputWriter(sinks=[GitHubSink()])

        AppLayout(
            generator=generator,
            sketch_panel=SketchPanel(),
            code_panel=CodePanel(publish_writer=publish_writer, store=store),
            chat_panel=ChatPanel(assistant=assistant, store=store),
        ).render()
    finally:
        store.flush()


if __name__ == "__main__":
    main()
