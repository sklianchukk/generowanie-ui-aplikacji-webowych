from __future__ import annotations

import streamlit as st

from src.ui.layout import AppLayout


def main() -> None:
    st.set_page_config(page_title="Sketch to Web App Generator", layout="wide")
    AppLayout().render()


if __name__ == "__main__":
    main()
