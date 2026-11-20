from __future__ import annotations

from typing import Any

import streamlit as st

from src.state.state_store import StateStore


class SessionStateStore(StateStore):
    # Mainly for testing, doesnt store anything after restart

    def __init__(self, namespace: str = "_session_state_store") -> None:
        self._bucket_key = namespace

    def _bucket(self) -> dict[str, Any]:
        return st.session_state.setdefault(self._bucket_key, {})

    def get(self, key: str, default: Any = None) -> Any:
        return self._bucket().get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._bucket()[key] = value

    def delete(self, key: str) -> None:
        self._bucket().pop(key, None)

    def clear(self) -> None:
        st.session_state[self._bucket_key] = {}
