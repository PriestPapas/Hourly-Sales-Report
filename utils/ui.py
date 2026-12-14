"""Shared branding — high contrast, logo colors."""

from pathlib import Path
import base64

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "assets" / "logo.jpg"

RED = "#D9241B"
RED_DARK = "#9E1410"
GOLD = "#E0B044"
GOLD_LIGHT = "#F5D78A"
CREAM = "#FFF8F0"
CREAM_DARK = "#F3E6D6"
INK = "#1A1A1A"
WHITE = "#FFFFFF"


def page_setup(title: str):
    st.set_page_config(
        page_title=f"{title} | The Place",
        page_icon=str(LOGO) if LOGO.exists() else "🍽️",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    inject_styles()


def inject_styles():
    st.markdown(
        f"""
<style>
html, body, [data-testid="stAppViewContainer"] {{
  background: linear-gradient(160deg, {CREAM} 0%, {WHITE} 50%, {CREAM_DARK} 100%);
  color: {INK};
}}
[data-testid="stHeader"] {{ background: transparent; }}
.block-container {{
  padding-top: 1.1rem !important;
  padding-bottom: 2rem !important;
  max-width: 1180px;
}}
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] li,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] span,
[data-testid="stAppViewContainer"] .stMarkdown,
[data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"] {{
  color: {INK} !important;
}}
[data-testid="stCaption"] {{ color: #444 !important; }}
[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, {RED_DARK} 0%, {RED} 60%, #b81c16 100%);
  border-right: 3px solid {GOLD};
}}
[data-testid="stSidebar"] * {{ color: {WHITE} !important; }}
section[data-testid="stSidebar"] a {{
  border-radius: 10px !important;
  margin: 4px 8px !important;
  padding: 0.6rem 0.9rem !important;
  font-weight: 700 !important;
}}
section[data-testid="stSidebar"] a:hover {{
  background: rgba(224, 176, 68, 0.28) !important;
}}
section[data-testid="stSidebar"] a[aria-current="page"] {{
  background: {GOLD} !important;
}}
section[data-testid="stSidebar"] a[aria-current="page"] * {{
  color: {INK} !important;
}}
div[data-testid="stSidebarNav"]::before {{
  content: "THE PLACE";
  display: block;
  text-align: center;
  font-weight: 800;
  letter-spacing: 0.2em;
  font-size: 0.75rem;
  color: {GOLD_LIGHT} !important;
  margin: 0.75rem 0 1rem 0;
}}
.tp-hero {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.2rem;
  background: linear-gradient(120deg, {RED_DARK} 0%, {RED} 55%, #e23a2f 100%);
  border: 2px solid {GOLD};
  border-radius: 18px;
  padding: 1.15rem 1.4rem;
  margin-bottom: 1.2rem;
  box-shadow: 0 10px 28px rgba(158, 20, 16, 0.22);
}}
.tp-hero-text h1 {{
  margin: 0;
  color: {WHITE} !important;
  font-size: 1.7rem;
  font-weight: 800;
}}
.tp-hero-text p {{
  margin: 0.35rem 0 0 0;
  color: {GOLD_LIGHT} !important;
  font-size: 0.95rem;
}}
.tp-hero-logo {{
  background: {WHITE};
  border-radius: 50%;
  padding: 6px;
  border: 3px solid {GOLD};
  box-shadow: 0 4px 14px rgba(0,0,0,0.18);
  flex-shrink: 0;
}}
.tp-hero-logo img {{
  display: block;
  width: 86px;
  height: 86px;
  object-fit: contain;
  border-radius: 50%;
}}
.tp-card {{
  background: {WHITE};
  border: 1px solid {CREAM_DARK};
  border-left: 5px solid {RED};
  border-radius: 14px;
  padding: 1rem 1.15rem 0.9rem 1.15rem;
  margin-bottom: 1rem;
  box-shadow: 0 4px 16px rgba(26, 26, 26, 0.06);
  color: {INK};
}}
.tp-card.gold {{ border-left-color: {GOLD}; }}
.tp-card h3 {{
  margin: 0 0 0.65rem 0;
  color: {RED_DARK} !important;
  font-size: 1.08rem;
  font-weight: 700;
}}
.tp-card p, .tp-card li {{ color: {INK} !important; }}
[data-testid="stMetric"] {{
  background: {WHITE};
  border: 1px solid {CREAM_DARK};
  border-top: 4px solid {RED};
  border-radius: 12px;
  padding: 0.75rem 0.9rem;
}}
[data-testid="stMetricLabel"] {{ color: {INK} !important; }}
[data-testid="stMetricValue"] {{ color: {RED_DARK} !important; }}
.stButton > button, .stDownloadButton > button {{
  background: linear-gradient(90deg, {RED} 0%, {RED_DARK} 100%) !important;
  color: {WHITE} !important;
  border: none !important;
  border-radius: 10px !important;
  font-weight: 700 !important;
  box-shadow: 0 4px 12px rgba(217, 36, 27, 0.28) !important;
}}
hr {{ border: none; border-top: 2px solid {GOLD}; opacity: 0.5; }}
[data-testid="stDataFrame"] {{
  border: 1px solid {CREAM_DARK};
  border-radius: 12px;
  overflow: hidden;
}}
</style>
""",
        unsafe_allow_html=True,
    )


def hero(title: str, subtitle: str):
    logo_html = ""
    if LOGO.exists():
        b64 = base64.b64encode(LOGO.read_bytes()).decode("ascii")
        logo_html = (
            '<div class="tp-hero-logo">'
            f'<img src="data:image/jpeg;base64,{b64}" alt="The Place logo" />'
            "</div>"
        )
    st.markdown(
        f"""
<div class="tp-hero">
  <div class="tp-hero-text">
    <h1>{title}</h1>
    <p>{subtitle}</p>
  </div>
  {logo_html}
</div>
""",
        unsafe_allow_html=True,
    )
