"""Data Upload — ingest raw Excel; location from sheet name."""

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
    "Data Upload",
    "14 locations are already embedded · upload more if needed (sheet name = location)",
)

ensure_session_store()

from utils.data import load_all_saved
disk_df = load_all_saved()
if not disk_df.empty:
    locs = sorted(disk_df["Location"].unique().tolist())
    chips = " · ".join(locs)
    st.markdown(
        f'<div class="tp-card gold"><h3>Pre-loaded locations ({len(locs)})</h3><p>{chips}</p>'
        f'<p style="margin-top:0.5rem;opacity:0.8">{len(disk_df):,} rows ready — no upload needed</p></div>',
        unsafe_allow_html=True,
    )

loaded = session_locations()
if loaded:
    chips = " · ".join(loaded)
    st.markdown(
        f'<div class="tp-card"><h3>Also loaded this session</h3><p>{chips}</p></div>',
        unsafe_allow_html=True,
    )

st.markdown('<div class="tp-card"><h3>Upload raw Excel</h3>', unsafe_allow_html=True)

uploaded = st.file_uploader(
    "Raw Excel (.xlsx)",
    type=["xlsx"],
    help="Columns A–G transactions + S–W receipt/time table (VLOOKUP).",
)

override = st.text_input(
    "Location name override (optional)",
    value="",
    placeholder="Leave blank to use the sheet name (e.g. AA Abuja)",
)
st.caption("By default the **sheet name** becomes the location (e.g. sheet `AA Abuja` → location AA Abuja).")

if uploaded is not None:
    size_mb = uploaded.size / (1024 * 1024)
    st.info(f"Selected **{uploaded.name}** ({size_mb:.1f} MB)")

    if size_mb > 80:
        st.error(
            "This file is too large for Streamlit Cloud. "
            "Split by month or location and upload a smaller file."
        )
        st.stop()

    if st.button("Process & save", type="primary"):
        try:
            with st.spinner(f"Reading {uploaded.name}…"):
                file_bytes = uploaded.getvalue()
                loc_arg = override.strip() or None
                df, sheet, loc = load_raw_excel(file_bytes, location_name=loc_arg)
            if df.empty:
                st.error(
                    "No usable rows after cleaning. "
                    "Check that receipt numbers in column A match column S, and Time is in column U."
                )
                st.stop()

            store_in_session(loc, df)
            try:
                path = save_location(df, loc)
                disk_msg = f" Saved as `{path.name}`."
            except Exception:
                disk_msg = " (Session only — disk save skipped on this host.)"

            st.success(
                f"**{loc}** ready — {len(df):,} rows from sheet **{sheet}**.{disk_msg}"
            )
            st.session_state["last_cleaned"] = df
            st.session_state["last_cleaned_name"] = loc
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
    show = [c for c in ["Location", "Items", "AdjQty", "Adj_Hour", "Month", "Day", "Week Type", "Time"] if c in df.columns]
    st.dataframe(df[show].head(25), width="stretch")
    st.write(
        f"Rows: **{len(df):,}** · Products: **{df['Items'].nunique()}** · "
        f"Months: {sorted(df['Month'].dropna().unique().tolist())}"
    )
    # Quick check AdjQty rule
    if "Unit" in df.columns:
        sample_units = df.groupby("Unit")["AdjQty"].count().sort_values(ascending=False).head(8)
        st.caption("Unit mix (row counts): " + ", ".join(f"{u}: {n}" for u, n in sample_units.items()))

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
<h3>How each file is processed</h3>
<ul>
<li><b>Location</b> — sheet name (override optional).</li>
<li><b>AdjQty</b> — Half Portion → qty/2 · Large Portion → qty×1.5 · else qty.</li>
<li><b>Time</b> — VLOOKUP receipt no. (col A) against col S → Time from col U.</li>
<li><b>Adj_Hour</b> — hour of time; if hour &lt; 7, add 12.</li>
<li><b>Month / Day / Week Type / Year</b> — from receipt date (day-first when ambiguous).</li>
<li>Report is <b>quantity sold</b>, not amount.</li>
</ul>
</div>
""",
    unsafe_allow_html=True,
)
