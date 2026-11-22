from __future__ import annotations

import json
from typing import Any

import streamlit as st

from src.state.state_store import StateStore

_BRIDGE_JS = """
export default function(component) {
    const { data, setStateValue } = component;
    if (!data) return;

    const { namespace, hydrated, write_seq, payload } = data;
    if (write_seq > 0) {
        const seqKey = "__stv2_seq_" + namespace;
        if (window[seqKey] !== write_seq) {
            window[seqKey] = write_seq;
            if (payload === null) {
                window.localStorage.removeItem(namespace);
            } else {
                window.localStorage.setItem(namespace, payload);
            }
        }
    }
    if (!hydrated) {
        setStateValue("snapshot", window.localStorage.getItem(namespace) || "{}");
    }
}
"""

_storage_bridge = st.components.v2.component(
    "browser_storage_bridge",
    css=":host { display: none; }",
    js=_BRIDGE_JS,
)


class BrowserStorageStore(StateStore):
    """Stores per-user state in the browser's localStorage via a hidden component."""

    def __init__(self, namespace: str = "sketch_to_web_state") -> None:
        self._namespace = namespace
        self._bucket_key = f"_browser_bucket_{namespace}"
        self._meta_key = f"_browser_meta_{namespace}"
        self._bridge_key = f"_browser_bridge_{namespace}"

    def _bucket(self) -> dict[str, Any]:
        return st.session_state.setdefault(self._bucket_key, {})

    def _meta(self) -> dict[str, Any]:
        return st.session_state.setdefault(
            self._meta_key, {"hydrated": False, "write_seq": 0, "cleared": False}
        )

    def _apply_snapshot(self) -> None:
        meta = self._meta()
        bridge_state = st.session_state.get(self._bridge_key)
        raw = bridge_state.get("snapshot") if bridge_state else None
        if meta["hydrated"] or raw is None:
            return

        try:
            parsed = json.loads(raw)
        except (TypeError, ValueError):
            parsed = {}

        if isinstance(parsed, dict):
            bucket = self._bucket()
            for key, value in parsed.items():
                if isinstance(key, str):
                    bucket.setdefault(key, value)
        meta["hydrated"] = True

    def hydrate(self) -> None:
        self._apply_snapshot()

    def get(self, key: str, default: Any = None) -> Any:
        return self._bucket().get(key, default)

    def set(self, key: str, value: Any) -> None:
        self._bucket()[key] = value
        self._mark_dirty(cleared=False)

    def delete(self, key: str) -> None:
        if key in self._bucket():
            del self._bucket()[key]
            self._mark_dirty(cleared=False)

    def clear(self) -> None:
        st.session_state[self._bucket_key] = {}
        self._mark_dirty(cleared=True)

    def _mark_dirty(self, *, cleared: bool) -> None:
        meta = self._meta()
        meta["cleared"] = cleared
        meta["write_seq"] += 1

    def flush(self) -> None:
        meta = self._meta()
        payload = (
            json.dumps(self._bucket())
            if meta["write_seq"] > 0 and not meta["cleared"]
            else None
        )
        _storage_bridge(
            key=self._bridge_key,
            data={
                "namespace": self._namespace,
                "hydrated": meta["hydrated"],
                "write_seq": meta["write_seq"],
                "payload": payload,
            },
            on_snapshot_change=self._apply_snapshot,
        )
