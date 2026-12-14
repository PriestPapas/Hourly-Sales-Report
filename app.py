"""
The Place — Multi-Location Sales Platform
Entry point. Opens Dashboard.
"""

from pathlib import Path

import streamlit as st

st.set_page_config(
    page_title="The Place | Sales Platform",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Brand header in sidebar
logo = Path(__file__).parent / "assets" / "logo.jpg"
if logo.exists():
    st.sidebar.image(str(logo), width=160)

st.sidebar.markdown("### The Place")
st.sidebar.caption("Quantity-based hourly sales")

# Jump to Dashboard
st.switch_page("pages/1_Dashboard.py")
