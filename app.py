"""
The Place — Multi-Location Sales Platform
Entry point. Opens Dashboard.
"""

from pathlib import Path

import streamlit as st

LOGO = Path(__file__).parent / "assets" / "logo.jpg"

st.set_page_config(
    page_title="The Place | Sales Platform",
    page_icon=str(LOGO) if LOGO.exists() else "🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.switch_page("pages/1_Dashboard.py")
