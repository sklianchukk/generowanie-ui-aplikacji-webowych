from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import streamlit as st

from src.ai.image_preparation import (
    MAX_FILE_SIZE_BYTES,
    ImagePreparationError,
    PreparedImage,
    prepare_sketch_image,
)


@st.cache_data(show_spinner=False, max_entries=8)
def _prepare_cached(image_bytes: bytes) -> PreparedImage:
    # Streamlit reruns the script on every interaction; avoid re-encoding the same upload.
    return prepare_sketch_image(image_bytes)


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
            "Upload a hand-drawn sketch (PNG, JPG, WEBP, "
            f"max {MAX_FILE_SIZE_BYTES // (1024 * 1024)} MB)",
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

        try:
            prepared = _prepare_cached(uploaded.getvalue())
        except ImagePreparationError as exc:
            st.error(str(exc))
            return None

        st.image(uploaded, caption="Uploaded sketch preview", use_container_width=True)
        if prepared.was_resized:
            st.caption(
                f"Image downscaled to {prepared.width}x{prepared.height} px for the model."
            )
        return SketchData(
            image_bytes=prepared.image_bytes,
            mime_type=prepared.mime_type,
            description=description,
        )
