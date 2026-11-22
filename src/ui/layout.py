from __future__ import annotations

import streamlit as st


class AppLayout:
    """Composes the main page layout."""

    def render(self) -> None:
        st.title("Sketch to Web App Generator")
        st.caption(
            "Upload a hand-drawn sketch to generate a client-side HTML/CSS/JS web app "
            "ready for GitHub Pages."
        )
        st.divider()
