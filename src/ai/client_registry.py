from __future__ import annotations

import hashlib
from typing import Any, Callable, TypeVar

import streamlit as st

T = TypeVar("T")


def _hash_key(api_key: str) -> str:
    # Store only a one-way digest so raw keys are not duplicated in registry metadata.
    return hashlib.sha256(api_key.encode()).hexdigest()


class ClientRegistry:
    """Per-session cache for user-scoped client instances."""

    def __init__(self, session_key: str = "_client_registry") -> None:
        self._reg_key = session_key

    def get_or_create(
        self,
        slot: str,
        api_key: str,
        model_name: str,
        factory: Callable[[], T],
    ) -> T:
        """Return the cached client for slot, rebuilding if key or model changed."""
        registry: dict[str, dict[str, Any]] = st.session_state.setdefault(
            self._reg_key, {}
        )
        key_hash = _hash_key(api_key)
        record = registry.get(slot)

        if (
            record is not None
            and record["key_hash"] == key_hash
            and record["model_name"] == model_name
        ):
            return record["client"]

        client = factory()
        registry[slot] = {
            "key_hash": key_hash,
            "model_name": model_name,
            "client": client,
        }
        return client

    def invalidate(self) -> None:
        """Drop all cached clients for the current session."""
        st.session_state.pop(self._reg_key, None)
