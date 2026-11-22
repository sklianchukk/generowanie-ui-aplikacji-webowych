from __future__ import annotations

import streamlit as st

from src.state.state_store import StateStore
from src.storage.output_sink import OutputSink
from src.storage.output_writer import OutputWriter


class CodePanel:
    """Displays generated HTML, download, and publish controls."""

    _STORE_KEY = "generated_html"

    def __init__(self, publish_writer: OutputWriter, store: StateStore) -> None:
        self._publish_writer = publish_writer
        self._store = store

    def set_generated_code(self, html: str) -> None:
        self._store.set(self._STORE_KEY, html)

    def render(self) -> None:
        st.subheader("Generated Code")

        html: str = self._store.get(self._STORE_KEY, "")
        if not html:
            st.info("No code generated yet. Upload a sketch and click Generate.")
            return

        # PoC handles one self-contained HTML file; multi-file JSON output can add file tabs and a .zip download later.
        st.code(html, language="html")
        st.divider()
        self._render_actions(html)

    def _render_actions(self, html: str) -> None:
        col_name, col_dl, col_pub = st.columns([3, 1, 1])

        with col_name:
            raw_name = st.text_input(
                "Filename",
                value="",
                placeholder="Leave blank for auto-timestamp",
                key="save_filename",
                label_visibility="collapsed",
            )

        safe_name = OutputSink.sanitize_filename(raw_name) or ""
        dl_name = safe_name if safe_name.endswith(".html") else f"{safe_name or 'generated'}.html"

        with col_dl:
            st.download_button(
                label="Download",
                data=html.encode("utf-8"),
                file_name=dl_name,
                mime="text/html",
                use_container_width=True,
            )

        with col_pub:
            if st.button("Publish", use_container_width=True):
                report = self._publish_writer.write(html, safe_name or None)
                for entry in report.successes:
                    st.success(f"Published: `{entry.reference}`")
                for _, err in report.failures:
                    st.error(f"Publish failed: {err}")
