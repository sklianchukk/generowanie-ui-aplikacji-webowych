from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import streamlit as st


@dataclass
class SketchData:
    """Uploaded sketch payload passed from the UI to the generator."""

    image_bytes: bytes
    mime_type: str
    description: str


class SketchPanel:
    """Renders the sketch upload widget and optional description field."""

    def render(self) -> Optional[SketchData]:
        st.subheader("Sketch Upload")

        uploaded = st.file_uploader(
            "Upload a hand-drawn sketch (PNG, JPG, WEBP)",
            type=["png", "jpg", "jpeg", "webp"],
            key="sketch_uploader",
        )

        description = st.text_area(
            "Sketch description (optional)",
            placeholder="Describe what the web app should do, layout details, etc.",
            height=80,
            key="sketch_description",
        )

        if uploaded is None:
            return None

        st.image(uploaded, caption="Uploaded sketch preview", use_container_width=True)
        return SketchData(
            image_bytes=uploaded.getvalue(),
            mime_type=uploaded.type or "image/png",
            description=description,
        )
