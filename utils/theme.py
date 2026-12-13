"""Shared branding and high-contrast CSS for The Place apps."""

PRIMARY_RED = "#C8102E"
DARK_RED = "#8B0000"
GOLD = "#D4AF37"
LIGHT_GOLD = "#F5E6C8"
SOFT_BG = "#FFF9F5"
WHITE = "#FFFFFF"
TEXT_DARK = "#1A1A1A"
TEXT_MUTED = "#4A4A4A"

CUSTOM_CSS = f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Poppins', sans-serif;
        color: {TEXT_DARK};
    }}

    .stApp {{
        background: linear-gradient(180deg, {SOFT_BG} 0%, #FFFFFF 50%);
        color: {TEXT_DARK};
    }}

    /* Main content text always dark on light background */
    .main .block-container, .main p, .main span, .main label,
    .main div[data-testid="stMarkdownContainer"] {{
        color: {TEXT_DARK} !important;
    }}

    h1, h2, h3, h4 {{
        color: {DARK_RED} !important;
        font-weight: 700 !important;
    }}

    /* Brand banner */
    .brand-banner {{
        background: linear-gradient(135deg, {PRIMARY_RED} 0%, {DARK_RED} 100%);
        padding: 1.1rem 1.5rem;
        border-radius: 16px;
        margin-bottom: 1.4rem;
        box-shadow: 0 8px 24px rgba(200, 16, 46, 0.25);
    }}
    .brand-banner h1 {{
        color: {GOLD} !important;
        font-size: 1.7rem !important;
        margin: 0 !important;
    }}
    .brand-banner p {{
        color: #FFE8E0 !important;
        margin: 0.25rem 0 0 0 !important;
        font-size: 0.92rem !important;
    }}

    /* Metric cards */
    div[data-testid="stMetric"] {{
        background: white;
        border-radius: 14px;
        padding: 1rem 1.15rem;
        border-left: 5px solid {PRIMARY_RED};
        box-shadow: 0 4px 14px rgba(0,0,0,0.07);
    }}
    div[data-testid="stMetric"] label {{
        color: {TEXT_MUTED} !important;
    }}
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {{
        color: {DARK_RED} !important;
        font-weight: 700 !important;
    }}

    /* Buttons */
    .stDownloadButton > button, .stButton > button {{
        background: linear-gradient(135deg, {PRIMARY_RED}, {DARK_RED}) !important;
        color: {GOLD} !important;
        border: 2px solid {GOLD} !important;
        border-radius: 12px !important;
        font-weight: 600 !important;
        padding: 0.55rem 1.3rem !important;
    }}
    .stDownloadButton > button:hover, .stButton > button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 18px rgba(200, 16, 46, 0.35);
    }}

    /* Sidebar – dark with white text */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #1C1212 0%, #2A1010 100%);
    }}
    section[data-testid="stSidebar"] * {{
        color: #F5F5F5 !important;
    }}
    section[data-testid="stSidebar"] .stRadio label,
    section[data-testid="stSidebar"] .stSelectbox label,
    section[data-testid="stSidebar"] .stMultiSelect label,
    section[data-testid="stSidebar"] .stTextInput label,
    section[data-testid="stSidebar"] .stFileUploader label {{
        color: {GOLD} !important;
        font-weight: 600 !important;
    }}
    section[data-testid="stSidebar"] a {{
        color: #EEEEEE !important;
    }}
    section[data-testid="stSidebar"] [data-testid="stSidebarNavLink"][aria-selected="true"] {{
        background: rgba(200, 16, 46, 0.35) !important;
        border-radius: 8px;
    }}

    .stTextInput input, .stSelectbox div, .stMultiSelect div {{
        color: {TEXT_DARK} !important;
    }}

    .stAlert {{
        color: {TEXT_DARK} !important;
    }}

    .stDataFrame {{
        border-radius: 12px;
        overflow: hidden;
        box-shadow: 0 4px 16px rgba(0,0,0,0.06);
    }}

    .footer {{
        text-align: center;
        color: #888 !important;
        font-size: 0.82rem;
        margin-top: 2.2rem;
        padding-top: 1rem;
        border-top: 1px solid #eee;
    }}

    .hint {{
        background: {LIGHT_GOLD};
        color: {TEXT_DARK};
        padding: 0.6rem 1rem;
        border-radius: 10px;
        border-left: 4px solid {GOLD};
        font-size: 0.9rem;
        margin-bottom: 1rem;
    }}
</style>
"""
