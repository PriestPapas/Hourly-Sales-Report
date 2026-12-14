"""Shared branding and layout helpers."""

from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
LOGO = ROOT / "assets" / "logo.jpg"

# Brand palette from The Place logo
RED = "#D9241B"
RED_DARK = "#9E1410"
GOLD = "#E0B044"
GOLD_LIGHT = "#F5D78A"
CREAM = "#FFF8F0"
CREAM_DARK = "#F3E6D6"
INK = "#2A1216"


def page_setup(title: str, wide: bool = True):
    st.set_page_config(
        page_title=f"{title} | The Place",
        page_icon=str(LOGO) if LOGO.exists() else "🍽️",
        layout="wide" if wide else "centered",
        initial_sidebar_state="expanded",
    )
    inject_styles()


def inject_styles():
    st.markdown(
        f"""
<style>
/* ---- App shell ---- */
html, body, [data-testid="stAppViewContainer"] {{
  background: linear-gradient(160deg, {CREAM} 0%, #fff 45%, {CREAM_DARK} 100%);
}}
[data-testid="stHeader"] {{
  background: transparent;
}}
.block-container {{
  padding-top: 1.2rem !important;
  padding-bottom: 2rem !important;
  max-width: 1200px;
}}

/* ---- Sidebar: navigation only ---- */
[data-testid="stSidebar"] {{
  background: linear-gradient(180deg, {RED_DARK} 0%, {RED} 55%, #b81c16 100%);
  border-right: 3px solid {GOLD};
}}
[data-testid="stSidebar"] * {{
  color: #fff !important;
}}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
[data-testid="stSidebar"] label {{
  color: #fff !important;
}}
section[data-testid="stSidebar"] a {{
  border-radius: 10px !important;
  margin: 4px 8px !important;
  padding: 0.55rem 0.85rem !important;
  font-weight: 600 !important;
  letter-spacing: 0.02em;
}}
section[data-testid="stSidebar"] a:hover {{
  background: rgba(224, 176, 68, 0.25) !important;
}}
section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-current="page"],
section[data-testid="stSidebar"] a[aria-current="page"] {{
  background: {GOLD} !important;
  color: {INK} !important;
}}
section[data-testid="stSidebar"] a[aria-current="page"] span {{
  color: {INK} !important;
}}
/* Hide default sidebar chrome we don't need */
[data-testid="stSidebar"] [data-testid="stSidebarHeader"],
[data-testid="stSidebarUserContent"] {{
  padding-top: 0.5rem;
}}
div[data-testid="stSidebarNav"] {{
  padding-top: 0.75rem;
}}
div[data-testid="stSidebarNav"]::before {{
  content: "THE PLACE";
  display: block;
  text-align: center;
  font-weight: 800;
  letter-spacing: 0.18em;
  font-size: 0.72rem;
  color: {GOLD_LIGHT} !important;
  margin: 0.5rem 0 1rem 0;
}}

/* ---- Hero / header card ---- */
.tp-hero {{
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1.25rem;
  background: linear-gradient(120deg, {RED_DARK} 0%, {RED} 50%, #e23a2f 100%);
  border: 2px solid {GOLD};
  border-radius: 18px;
  padding: 1.1rem 1.4rem;
  margin-bottom: 1.25rem;
  box-shadow: 0 10px 28px rgba(158, 20, 16, 0.25);
}}
.tp-hero-text h1 {{
  margin: 0;
  color: #fff;
  font-size: 1.65rem;
  font-weight: 800;
  letter-spacing: -0.02em;
}}
.tp-hero-text p {{
  margin: 0.35rem 0 0 0;
  color: {GOLD_LIGHT};
  font-size: 0.95rem;
}}
.tp-hero-logo {{
  background: #fff;
  border-radius: 50%;
  padding: 6px;
  border: 3px solid {GOLD};
  box-shadow: 0 4px 14px rgba(0,0,0,0.2);
  flex-shrink: 0;
}}
.tp-hero-logo img {{
  display: block;
  width: 88px;
  height: 88px;
  object-fit: contain;
  border-radius: 50%;
}}

/* ---- Section cards ---- */
.tp-card {{
  background: #fff;
  border: 1px solid {CREAM_DARK};
  border-left: 5px solid {RED};
  border-radius: 14px;
  padding: 1rem 1.15rem 0.85rem 1.15rem;
  margin-bottom: 1rem;
  box-shadow: 0 4px 16px rgba(42, 18, 22, 0.06);
}}
.tp-card.gold {{
  border-left-color: {GOLD};
}}
.tp-card h3 {{
  margin: 0 0 0.65rem 0;
  color: {RED_DARK};
  font-size: 1.05rem;
  font-weight: 700;
}}

/* ---- Metrics polish ---- */
[data-testid="stMetric"] {{
  background: #fff;
  border: 1px solid {CREAM_DARK};
  border-top: 4px solid {RED};
  border-radius: 12px;
  padding: 0.75rem 0.9rem;
  box-shadow: 0 3px 12px rgba(42, 18, 22, 0.05);
}}
[data-testid="stMetricLabel"] {{
  color: {INK} !important;
}}
[data-testid="stMetricValue"] {{
  color: {RED_DARK} !important;
}}

/* ---- Buttons ---- */
.stButton > button, .stDownloadButton > button {{
  background: linear-gradient(90deg, {RED} 0%, {RED_DARK} 100%) !important;
  color: #fff !important;
  border: none !important;
  border-radius: 10px !important;
  font-weight: 700 !important;
  padding: 0.55rem 1.2rem !important;
  box-shadow: 0 4px 12px rgba(217, 36, 27, 0.3) !important;
}}
.stButton > button:hover, .stDownloadButton > button:hover {{
  filter: brightness(1.08);
  box-shadow: 0 6px 16px rgba(217, 36, 27, 0.4) !important;
}}
.stButton > button[kind="secondary"] {{
  background: #fff !important;
  color: {RED} !important;
  border: 2px solid {RED} !important;
  box-shadow: none !important;
}}

/* ---- Inputs ---- */
div[data-baseweb="select"] > div,
.stTextInput input, .stMultiSelect {{
  border-radius: 10px !important;
}}

/* ---- Divider ---- */
hr {{
  border: none;
  border-top: 2px solid {GOLD};
  opacity: 0.55;
}}

/* ---- Success / info ---- */
[data-testid="stAlert"] {{
  border-radius: 12px;
}}

/* ---- Dataframes ---- */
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
    """Top banner: title on the left, circular logo on the right."""
    logo_html = ""
    if LOGO.exists():
        import base64

        b64 = base64.b64encode(LOGO.read_bytes()).decode("ascii")
        logo_html = (
            f'<div class="tp-hero-logo">'
            f'<img src="data:image/jpeg;base64,{b64}" alt="The Place logo" />'
            f"</div>"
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


def card_start(title: str, gold: bool = False):
    cls = "tp-card gold" if gold else "tp-card"
    st.markdown(f'<div class="{cls}"><h3>{title}</h3>', unsafe_allow_html=True)


def card_end():
    st.markdown("</div>", unsafe_allow_html=True)
