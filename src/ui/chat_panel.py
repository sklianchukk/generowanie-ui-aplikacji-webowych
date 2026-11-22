from __future__ import annotations

import streamlit as st

from src.ai.base_client import ChatAssistantClient, ChatMessage
from src.state.state_store import StateStore


class ChatPanel:
    """Multi-turn chat UI backed by an injected ChatAssistantClient and StateStore."""

    _STORE_KEY = "chat_history"

    def __init__(self, assistant: ChatAssistantClient, store: StateStore) -> None:
        self._assistant = assistant
        self._store = store

    def render(self) -> None:
        st.subheader("Chat Assistant")

        raw_stored = self._store.get(self._STORE_KEY, [])
        raw_history: list[dict[str, str]] = [
            {"role": item["role"], "content": item["content"]}
            for item in (raw_stored if isinstance(raw_stored, list) else [])
            if isinstance(item, dict)
            and item.get("role") in ("user", "assistant")
            and isinstance(item.get("content"), str)
        ]

        for item in raw_history:
            with st.chat_message(item["role"]):
                st.markdown(item["content"])

        user_input = st.chat_input("Ask anything about your sketch or the generated app...")
        if user_input:
            self._handle_user_message(user_input, raw_history)

    def _handle_user_message(
        self, user_input: str, raw_history: list[dict[str, str]]
    ) -> None:
        prior_messages = [
            ChatMessage(role=item["role"], content=item["content"])
            for item in raw_history
        ]

        with st.chat_message("user"):
            st.markdown(user_input)
        raw_history.append({"role": "user", "content": user_input})

        with st.chat_message("assistant"):
            placeholder = st.empty()
            full_reply = ""
            try:
                for chunk in self._assistant.stream_message(user_input, prior_messages):
                    full_reply += chunk
                    placeholder.markdown(full_reply)
            except Exception as exc:
                full_reply = f"Error: {exc}"
                placeholder.markdown(full_reply)

        raw_history.append({"role": "assistant", "content": full_reply})
        self._store.set(self._STORE_KEY, raw_history)
