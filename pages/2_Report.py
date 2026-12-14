"""Report — filter and download hourly product quantity tables."""

from datetime import datetime

import streamlit as st

from utils.data import MONTH_ORDER, combined_data, ensure_session_store
from utils.report import create_excel_download, generate_report
from utils.ui import hero, page_setup

page_setup("Report")
hero(
    "Hourly quantity report",
    "Filter on this page · download Excel · values are AdjQty (quantity sold)",
)

ensure_session_store()
df = combined_data()

if df.empty:
    st.markdown(
        '<div class="tp-card gold">'
        "<h3>No data yet</h3>"
        "<p>Upload locations on the <b>Data Upload</b> page first, then return here.</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.stop()

# ---- Filters on main page ----
st.markdown('<div class="tp-card"><h3>Filters</h3>', unsafe_allow_html=True)

all_locations = sorted(df["Location"].dropna().unique().tolist())
all_months = sorted(
    df["Month"].dropna().unique().tolist(),
    key=lambda m: MONTH_ORDER.index(m) if m in MONTH_ORDER else 99,
)

r1c1, r1c2 = st.columns(2)
with r1c1:
    selected_locations = st.multiselect(
        "Location(s)",
        options=all_locations,
        default=all_locations,
        help="Select one or more locations.",
    )
with r1c2:
    selected_months = st.multiselect(
        "Month(s)",
        options=["All"] + all_months,
        default=["All"],
        help="Pick All, or one/more months (summed together).",
    )

r2c1, r2c2, r2c3 = st.columns([1.2, 1.2, 0.8])
with r2c1:
    day_mode = st.radio(
        "Day filter",
        options=["All days", "Weekdays only", "Weekends only", "Specific day(s)"],
        index=0,
        horizontal=True,
    )
with r2c2:
    selected_days = None
    if day_mode == "Specific day(s)":
        selected_days = st.multiselect(
            "Select day(s)",
            options=["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
            default=["Wed"],
        )
    else:
        st.caption("Specific days unlock when that option is selected.")
with r2c3:
    st.write("")
    gen = st.button("Generate report", type="primary", width="stretch")

st.markdown("</div>", unsafe_allow_html=True)

if day_mode == "All days":
    day_filter = "All days"
elif day_mode == "Weekdays only":
    day_filter = "Weekday"
elif day_mode == "Weekends only":
    day_filter = "Weekend"
else:
    day_filter = "Specific"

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
        st.markdown('<div class="tp-card gold"><h3>Preview</h3>', unsafe_allow_html=True)
        st.caption(str(filter_info))

        display = pivot.copy()
        display.columns = [
            f"{int(c)}:00" if isinstance(c, (int, float)) else c for c in display.columns
        ]
        st.dataframe(display.style.format("{:,.1f}"), width="stretch", height=480)

        buf = create_excel_download(pivot, filter_info)
        d1, d2 = st.columns([1, 2])
        with d1:
            st.download_button(
                "Download Excel report",
                data=buf,
                file_name=f"The_Place_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                type="primary",
                width="stretch",
            )
        with d2:
            st.success(
                f"{len(pivot) - 1} products + TOTAL · {n_rows:,} transactions"
            )
        st.markdown("</div>", unsafe_allow_html=True)
else:
    st.info("Adjust filters above, then click **Generate report**.")
