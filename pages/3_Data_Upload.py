"""Data Upload — ingest raw Excel per location."""

from datetime import datetime

import streamlit as st

from utils.data import (
    ensure_session_store,
    load_raw_excel,
    save_location,
    session_locations,
    store_in_session,
)
from utils.report import cleaned_excel_download
from utils.ui import hero, page_setup

page_setup("Data Upload")
hero(
    "Data upload",
    "One location at a time · names & times cleaned automatically",
)

ensure_session_store()

loaded = session_locations()
if loaded:
    chips = " · ".join(loaded)
    st.markdown(
        f'<div class="tp-card gold"><h3>Loaded this session</h3><p>{chips}</p></div>',
        unsafe_allow_html=True,
    )

st.markdown('<div class="tp-card"><h3>Upload raw Excel</h3>', unsafe_allow_html=True)

c1, c2 = st.columns([1.4, 1])
with c1:
    uploaded = st.file_uploader(
        "Raw Excel (.xlsx)",
        type=["xlsx"],
        help="Abeokuta-style sheet: Items, Quantity/Unit or AdjQty, Time or Adj_Hour, dates.",
    )
with c2:
    location_name = st.text_input(
        "Location name",
        value="",
        placeholder="e.g. Abeokuta, Ikeja, VI…",
    )
    st.caption("Use a clear name — it appears on Report & Dashboard.")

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
    elif st.button("Process & save location", type="primary"):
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
                disk_msg = f" Also saved to `{path.name}`."
            except Exception:
                disk_msg = " (Session only — disk save skipped on this host.)"

            st.success(
                f"**{location_name.strip()}** ready — {len(df):,} rows "
                f"from sheet **{sheet}**.{disk_msg}"
            )
            st.session_state["last_cleaned"] = df
            st.session_state["last_cleaned_name"] = location_name.strip()
        except MemoryError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"Could not process file: {e}")

st.markdown("</div>", unsafe_allow_html=True)

if "last_cleaned" in st.session_state:
    df = st.session_state["last_cleaned"]
    name = st.session_state.get("last_cleaned_name", "location")
    st.markdown(
        f'<div class="tp-card gold"><h3>Cleaned preview — {name}</h3>',
        unsafe_allow_html=True,
    )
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
        type="primary",
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown(
    """
<div class="tp-card">
<h3>Tips</h3>
<ul>
<li>Upload <b>Abeokuta</b>, then <b>Ikeja</b>, then <b>VI</b> — one file per location.</li>
<li>Times between <b>12:00 AM and 6:59 AM</b> are shifted <b>+12 hours</b>.</li>
<li>Product names are normalized (extra spaces + consistent casing).</li>
<li>On Streamlit Cloud, large (~50 MB) uploads can disconnect — split the file if needed.</li>
</ul>
</div>
""",
    unsafe_allow_html=True,
)
