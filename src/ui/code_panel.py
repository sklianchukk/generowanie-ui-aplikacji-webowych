from __future__ import annotations

import hashlib

import streamlit as st

from src.state.state_store import StateStore
from src.storage.output_sink import OutputSink
from src.storage.output_writer import OutputWriter

_PREVIEW_JS = """
export default function(component) {
    const { data, parentElement } = component;
    if (!data) return;

    let frame = parentElement.querySelector("iframe");
    if (!frame) {
        frame = document.createElement("iframe");
        // Omit allow-same-origin so previewed AI output stays in an opaque origin.
        frame.setAttribute("sandbox", "allow-scripts allow-forms");
        frame.style.cssText = "width:100%;height:" + (data.height || 600) + "px;border:1px solid rgba(128,128,128,0.25);border-radius:6px;background:#fff;";
        parentElement.appendChild(frame);
    }
    if (frame.getAttribute("data-digest") !== data.digest) {
        frame.setAttribute("data-digest", data.digest);
        frame.srcdoc = data.html || "";
    }
}
"""

_sandboxed_preview = st.components.v2.component("sandboxed_html_preview", js=_PREVIEW_JS)


class CodePanel:
    """Displays generated HTML, sandboxed live preview, download, and publish controls."""

    _STORE_KEY = "generated_html"

    def __init__(self, publish_writer: OutputWriter, store: StateStore) -> None:
        self._publish_writer = publish_writer
        self._store = store

    def set_generated_code(self, html: str) -> None:
        self._store.set(self._STORE_KEY, html)

    def render(self) -> None:
        st.subheader("Generated Code & Preview")

        html: str = self._store.get(self._STORE_KEY, "")
        if not html:
            st.info("No code generated yet. Upload a sketch and click Generate.")
            return

        # PoC handles one self-contained HTML file; multi-file JSON output can add file tabs and a .zip download later.
        tab_code, tab_preview = st.tabs(["Source Code", "Live Preview"])
        with tab_code:
            st.code(html, language="html")
        with tab_preview:
            digest = hashlib.sha256(html.encode("utf-8")).hexdigest()
            _sandboxed_preview(
                key="code_preview_frame",
                data={"html": html, "digest": digest, "height": 600},
                height=610,
            )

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
