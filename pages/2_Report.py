"""Report — filter and download hourly product quantity tables."""

from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.data import MONTH_ORDER, combined_data, ensure_session_store
from utils.report import create_excel_download, generate_report

st.set_page_config(
    page_title="Report | The Place",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

logo = Path(__file__).resolve().parent.parent / "assets" / "logo.jpg"
if logo.exists():
    st.sidebar.image(str(logo), width=140)

st.title("Hourly quantity report")
st.caption("Filter by location, month, and day. Values are **AdjQty (quantity sold)**.")

ensure_session_store()
df = combined_data()

if df.empty:
    st.info("No data yet. Upload locations on the **Data Upload** page first.")
    st.stop()

# ---- Filters ----
st.sidebar.header("Filters")

all_locations = sorted(df["Location"].dropna().unique().tolist())
selected_locations = st.sidebar.multiselect(
    "Location(s)",
    options=all_locations,
    default=all_locations,
)

all_months = sorted(
    df["Month"].dropna().unique().tolist(),
    key=lambda m: MONTH_ORDER.index(m) if m in MONTH_ORDER else 99,
)
selected_months = st.sidebar.multiselect(
    "Month(s)",
    options=["All"] + all_months,
    default=["All"],
    help="Pick All, or one/more months (summed together).",
)

day_mode = st.sidebar.radio(
    "Day filter",
    options=["All days", "Weekdays only", "Weekends only", "Specific day(s)"],
    index=0,
)
selected_days = None
if day_mode == "Specific day(s)":
    selected_days = st.sidebar.multiselect(
        "Select day(s)",
        options=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        default=["Wed"],
    )

if day_mode == "All days":
    day_filter = "All days"
elif day_mode == "Weekdays only":
    day_filter = "Weekday"
elif day_mode == "Weekends only":
    day_filter = "Weekend"
else:
    day_filter = "Specific"

gen = st.sidebar.button("Generate report", type="primary", width="stretch")

if gen or "report_pivot" in st.session_state:
    if gen:
        months_to_use = (
            None if "All" in selected_months or not selected_months else selected_months
        )
        pivot, n_rows = generate_report(
            df,
            selected_locations=selected_locations,
            selected_months=months_to_use,
            day_filter=day_filter,
            selected_days=selected_days,
        )
        st.session_state["report_pivot"] = pivot
        st.session_state["report_n_rows"] = n_rows
        st.session_state["report_filters"] = {
            "Location(s)": ", ".join(selected_locations) if selected_locations else "None",
            "Month(s)": ", ".join(selected_months) if selected_months else "All",
            "Day filter": day_mode + (f" ({', '.join(selected_days)})" if selected_days else ""),
            "Rows used": f"{n_rows:,}",
        }

    pivot = st.session_state.get("report_pivot")
    n_rows = st.session_state.get("report_n_rows", 0)
    filter_info = st.session_state.get("report_filters", {})

    if pivot is None or pivot.empty:
        st.warning("No rows matched those filters.")
    else:
        st.subheader("Preview")
        st.caption(str(filter_info))

        display = pivot.copy()
        display.columns = [
            f"{int(c)}:00" if isinstance(c, (int, float)) else c for c in display.columns
        ]
        st.dataframe(display.style.format("{:,.1f}"), width="stretch", height=480)

        buf = create_excel_download(pivot, filter_info)
        st.download_button(
            "Download Excel report",
            data=buf,
            file_name=f"The_Place_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            type="primary",
        )
        st.success(
            f"{len(pivot) - 1} products + TOTAL · {n_rows:,} transactions"
        )
else:
    st.info("Set filters in the sidebar, then click **Generate report**.")
