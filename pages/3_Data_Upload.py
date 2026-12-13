"""
Data Upload — upload workbook, auto-detect location from sheet name,
apply Excel formulas (AdjQty, Time VLOOKUP, Adj_Hour), save & download.
"""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.data_processor import process_raw_data
from utils.storage import (
    delete_location,
    list_locations,
    location_summary,
    save_location_data,
)
from utils.theme import CUSTOM_CSS

st.set_page_config(page_title="Data Upload | The Place", page_icon="📂", layout="wide")
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

logo = Path(__file__).resolve().parent.parent / "assets" / "logo.jpg"
c1, c2 = st.columns([1, 7])
with c1:
    if logo.exists():
        st.image(str(logo), width=78)
with c2:
    st.markdown(
        """
        <div class="brand-banner">
            <div>
                <h1>Data Upload</h1>
                <p>Upload Excel · Location = sheet name · Auto AdjQty, Time &amp; Hour · Save &amp; download</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    """
    <!--<div class="hint">
    <b>How it works</b><br>
    • Location is taken from the <b>sheet name</b> (e.g. sheet “Alausa” → location Alausa)<br>
    • <b>AdjQty</b> = Quantity, or Quantity/2 for Half Portion, Quantity×1.5 for Large Portion<br>
    • <b>Time</b> is looked up by matching Rcpt.&nbsp;No. (col A) to Receipt No. (col S) → Time (col U)<br>
    • <b>Adj_Hour</b> = hour + 12 if hour is before 7:00 AM<br>
    • Month / Day / Week Type / Year are calculated from the receipt date
    </div>-->
    """,
    unsafe_allow_html=True,
)

st.markdown("### Upload Excel workbook")
uploaded = st.file_uploader("Choose a raw Excel file (.xlsx)", type=["xlsx"])

save_mode = st.radio(
    "If a location (sheet) already exists",
    options=["Replace existing data", "Append to existing data"],
    horizontal=True,
)

# Optional override if user wants one name for whole file
override = st.text_input(
    "Override location name (optional)",
    value="",
    placeholder="Leave blank to use each sheet name as location",
    help="Only fill this if you want every sheet saved under one location name.",
)

if uploaded and st.button("Process & Save all sheets", type="primary", use_container_width=True):
    with st.spinner("Reading sheets, calculating AdjQty / Time / Adj_Hour…"):
        try:
            xl = pd.ExcelFile(io.BytesIO(uploaded.getvalue()))
            mode = "append" if "Append" in save_mode else "replace"
            results = []
            all_processed = []

            for sheet in xl.sheet_names:
                # Skip empty / utility sheets
                if sheet.lower() in ("report", "sheet1", "summary"):
                    continue
                raw = pd.read_excel(xl, sheet_name=sheet, engine="openpyxl")
                if raw.empty or raw.shape[1] < 5:
                    continue
                loc = override.strip() if override.strip() else sheet.strip()
                processed = process_raw_data(raw, location_name=loc)
                if processed.empty:
                    continue
                save_location_data(processed, loc, mode=mode)
                results.append(
                    f"**{loc}** — {len(processed):,} rows · {processed['Items'].nunique()} products"
                )
                all_processed.append(processed)

            if not results:
                st.warning("No usable data found in any sheet.")
            else:
                st.success("Saved:\n\n" + "\n\n".join(results))
                combined = pd.concat(all_processed, ignore_index=True)
                st.session_state["last_processed"] = combined
                st.session_state["last_location"] = (
                    override.strip() if override.strip()
                    else ", ".join(xl.sheet_names)
                )
        except Exception as e:
            st.error(f"Could not process file: {e}")
            st.exception(e)

# Preview + download
if "last_processed" in st.session_state:
    df = st.session_state["last_processed"]
    loc = st.session_state.get("last_location", "")
    st.markdown(f"### Cleaned data preview")
    st.caption("AdjQty = quantity sold (Half Portion ÷2, Large Portion ×1.5). Time from VLOOKUP.")
    st.dataframe(df.head(300), use_container_width=True, hide_index=True)

    # Stats
    s1, s2, s3 = st.columns(3)
    with s1:
        st.metric("Rows", f"{len(df):,}")
    with s2:
        st.metric("Products", f"{df['Items'].nunique()}")
    with s3:
        st.metric("Total AdjQty", f"{df['AdjQty'].sum():,.1f}")

    buf = io.BytesIO()
    export = df.copy()
    # Format Adj_Date for readability (system-style day-first display)
    if "Adj_Date" in export.columns:
        export["Adj_Date"] = pd.to_datetime(export["Adj_Date"], errors="coerce").dt.strftime("%d/%m/%Y")
    if "Rcpt_Date" in export.columns:
        export["Rcpt_Date"] = pd.to_datetime(export["Rcpt_Date"], errors="coerce").dt.strftime("%d/%m/%Y")
    with pd.ExcelWriter(buf, engine="xlsxwriter") as writer:
        export.to_excel(writer, sheet_name="Cleaned Data", index=False)
    buf.seek(0)
    st.download_button(
        label="⬇️ Download Cleaned Data (Excel)",
        data=buf.getvalue(),
        file_name=f"ThePlace_Cleaned_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

# Saved locations
st.markdown("---")
st.markdown("### Saved locations")
summary = location_summary()
if summary.empty:
    st.info("No locations saved yet. Upload a workbook above.")
else:
    st.dataframe(summary, use_container_width=True, hide_index=True)
    st.markdown("#### Delete a location")
    locs = list_locations()
    to_delete = st.selectbox("Select location", options=["—"] + locs)
    if to_delete != "—" and st.button("Delete location"):
        if delete_location(to_delete):
            st.success(f"Deleted **{to_delete}**")
            st.rerun()

st.markdown(
    '<div class="footer">Location = sheet name · AdjQty uses Half/Large Portion rules · Time from receipt VLOOKUP</div>',
    unsafe_allow_html=True,
)
