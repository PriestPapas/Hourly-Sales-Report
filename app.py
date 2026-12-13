"""
The Place — entry point.
Immediately opens the Dashboard (first page).
"""

import streamlit as st

st.set_page_config(
    page_title="The Place | Sales Platform",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Jump straight to Dashboard — no separate home page
st.switch_page("pages/1_Dashboard.py")
