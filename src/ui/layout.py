from __future__ import annotations

import streamlit as st

from src.ai.base_client import CodeGeneratorClient
from src.ui.chat_panel import ChatPanel
from src.ui.code_panel import CodePanel
from src.ui.sketch_panel import SketchPanel


class AppLayout:
    """Composes the main page panels and connects sketch generation to the code panel."""

    def __init__(
        self,
        generator: CodeGeneratorClient,
        sketch_panel: SketchPanel,
        code_panel: CodePanel,
        chat_panel: ChatPanel,
    ) -> None:
        self._generator = generator
        self._sketch_panel = sketch_panel
        self._code_panel = code_panel
        self._chat_panel = chat_panel

    def render(self) -> None:
        st.title("Sketch to Web App Generator")
        st.caption(
            "Upload a hand-drawn sketch to generate a client-side HTML/CSS/JS web app "
            "ready for GitHub Pages."
        )
        st.divider()

        left_col, right_col = st.columns([1, 2], gap="large")

        with left_col:
            sketch_data = self._sketch_panel.render()
            st.divider()
            generate_clicked = st.button(
                "Generate Web App",
                type="primary",
                use_container_width=True,
                disabled=(sketch_data is None),
            )

        with right_col:
            if generate_clicked and sketch_data is not None:
                with st.spinner("Analyzing sketch and generating code..."):
                    try:
                        html = self._generator.generate_from_sketch(
                            image_bytes=sketch_data.image_bytes,
                            image_mime=sketch_data.mime_type,
                            description=sketch_data.description,
                            system_prompt="",
                        )
                        self._code_panel.set_generated_code(html)
                        st.success("Code generated.")
                    except Exception as exc:
                        st.error(f"Generation failed: {exc}")

            self._code_panel.render()

        st.divider()
        self._chat_panel.render()
