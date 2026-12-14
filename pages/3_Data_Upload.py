"""Data Upload — ingest raw Excel per location."""

from datetime import datetime
from pathlib import Path

import streamlit as st

from utils.data import (
    load_raw_excel,
    save_location,
    session_locations,
    store_in_session,
    ensure_session_store,
)
from utils.report import cleaned_excel_download

st.set_page_config(
    page_title="Data Upload | The Place",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

logo = Path(__file__).resolve().parent.parent / "assets" / "logo.jpg"
if logo.exists():
    st.sidebar.image(str(logo), width=140)

st.title("Data upload")
st.caption(
    "Upload one location’s raw Excel at a time. Names and times are cleaned automatically. "
    "On Streamlit Cloud, prefer files **under ~40 MB** to avoid disconnects."
)

ensure_session_store()

st.sidebar.header("Already loaded")
loaded = session_locations()
if loaded:
    for name in loaded:
        st.sidebar.write(f"• {name}")
else:
    st.sidebar.caption("No locations in this session yet.")

uploaded = st.file_uploader(
    "Raw Excel (.xlsx)",
    type=["xlsx"],
    help="Abeokuta-style sheet: Items, Quantity/Unit or AdjQty, Time or Adj_Hour, dates.",
)

location_name = st.text_input(
    "Location name",
    value="",
    placeholder="e.g. Abeokuta, Ikeja, VI, Lekki…",
)

if uploaded is not None:
    size_mb = uploaded.size / (1024 * 1024)
    st.info(f"Selected **{uploaded.name}** ({size_mb:.1f} MB)")

    if size_mb > 80:
        st.error(
            "This file is too large for Streamlit Cloud. "
            "Split by month or location and upload a smaller file."
        )
        st.stop()

    if not location_name.strip():
        st.warning("Enter a location name before processing.")
        st.stop()

    if st.button("Process & save location", type="primary"):
        try:
            with st.spinner(f"Reading {uploaded.name}…"):
                file_bytes = uploaded.getvalue()
                df, sheet = load_raw_excel(file_bytes, location_name.strip())
            if df.empty:
                st.error("No usable rows found. Check Items / Time / Quantity columns.")
                st.stop()

            store_in_session(location_name.strip(), df)
            try:
                path = save_location(df, location_name.strip())
                disk_msg = f" Also saved to `{path.name}` (local disk)."
            except Exception:
                disk_msg = " (Session only — disk save skipped on this host.)"

            st.success(
                f"**{location_name.strip()}** ready — {len(df):,} rows from sheet **{sheet}**.{disk_msg}"
            )
            st.session_state["last_cleaned"] = df
            st.session_state["last_cleaned_name"] = location_name.strip()
        except MemoryError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"Could not process file: {e}")

# Show last cleaned + download
if "last_cleaned" in st.session_state:
    df = st.session_state["last_cleaned"]
    name = st.session_state.get("last_cleaned_name", "location")
    st.subheader(f"Cleaned preview — {name}")
    st.dataframe(df.head(20), width="stretch")
    st.write(
        f"Rows: **{len(df):,}** · Products: **{df['Items'].nunique()}** · "
        f"Months: {sorted(df['Month'].dropna().unique().tolist())}"
    )
    buf = cleaned_excel_download(df)
    st.download_button(
        "Download cleaned Excel",
        data=buf,
        file_name=f"{name}_cleaned_{datetime.now().strftime('%Y%m%d')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )

st.divider()
st.markdown(
    """
**Tips**
- Upload **Abeokuta**, then **Ikeja**, then **VI**, etc. — one file per location.
- Times between **12:00 AM and 6:59 AM** are shifted **+12 hours**.
- Product names are normalized (extra spaces + consistent casing).
- On **Streamlit Cloud**, large (~50 MB) uploads can disconnect; split the file if that happens.
- Go to **Report** or **Dashboard** after saving locations.
"""
)
