"""
Report — filtered hourly quantity report + Excel download.
"""

from __future__ import annotations

import io
from datetime import datetime
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.data_processor import generate_report, get_available_filters
from utils.storage import list_locations, load_all_locations
from utils.theme import CUSTOM_CSS, GOLD, PRIMARY_RED

st.set_page_config(page_title="Report | The Place", page_icon="📊", layout="wide")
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
                <h1>Report</h1>
                <p>Hourly quantity sold by product · Filter by location, month and day · Download Excel</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

st.markdown(
    '<div class="hint">This report shows <b>quantity sold</b> (AdjQty), not sales amount.</div>',
    unsafe_allow_html=True,
)

locations = list_locations()
if not locations:
    st.warning("No location data found. Go to **Data Upload** and add at least one location.")
    st.stop()

# Filters
st.markdown("### Filters")
f1, f2, f3 = st.columns(3)
with f1:
    selected_locs = st.multiselect(
        "Location(s)",
        options=locations,
        default=[locations[0]],
    )
with f2:
    week_option = st.radio(
        "Day filter",
        options=["All days", "Weekdays", "Weekends", "Pick days"],
        horizontal=True,
    )
with f3:
    year_mode = st.selectbox("Year", options=["All", "2025", "2026", "2027"], index=0)

data = load_all_locations(selected_locs if selected_locs else None)
if data.empty:
    st.warning("No data for the selected location(s).")
    st.stop()

filters = get_available_filters(data)

m1, m2 = st.columns(2)
with m1:
    month_sel = st.multiselect(
        "Month(s)",
        options=filters["months"],
        default=filters["months"],
    )
with m2:
    day_sel = []
    if week_option == "Pick days":
        day_sel = st.multiselect(
            "Specific days",
            options=filters["days"],
            default=["Mon", "Tue", "Wed", "Thu", "Fri"],
        )

if week_option == "All days":
    week_filter = "All"
elif week_option == "Weekdays":
    week_filter = "Weekdays"
elif week_option == "Weekends":
    week_filter = "Weekends"
else:
    week_filter = "Custom"

year_filter = None if year_mode == "All" else int(year_mode)

report = generate_report(
    data,
    months=month_sel if month_sel else None,
    days=day_sel if day_sel else None,
    week_filter=week_filter,
    locations=selected_locs if selected_locs else None,
    year=year_filter,
)

# Summary metrics
st.markdown("### Summary")
total_qty = report["Total"].sum() if not report.empty and "Total" in report.columns else 0
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.metric("Products", f"{len(report):,}")
with k2:
    st.metric("Total quantity sold", f"{total_qty:,.1f}")
with k3:
    st.metric("Locations", ", ".join(selected_locs) if selected_locs else "—")
with k4:
    st.metric("Day filter", week_option)

# Hourly chart
st.markdown("### Quantity by hour (7:00 – 23:00)")
if not report.empty:
    hour_cols = [c for c in report.columns if c.endswith(":00")]
    hourly_totals = report[hour_cols].sum()
    chart_df = pd.DataFrame({"Hour": hourly_totals.index, "Quantity": hourly_totals.values})
    fig = px.bar(chart_df, x="Hour", y="Quantity", color_discrete_sequence=[PRIMARY_RED])
    fig.update_layout(
        height=320,
        margin=dict(l=10, r=10, t=20, b=20),
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        yaxis_title="Quantity sold",
        xaxis_title="",
        font=dict(color="#1A1A1A"),
    )
    st.plotly_chart(fig, use_container_width=True)
else:
    st.info("No data matches the current filters. Try changing months or day filter.")

# Table
st.markdown("### Product × Hour (quantity sold)")
if not report.empty:
    st.dataframe(report, use_container_width=True, height=440, hide_index=True)

    meta = {
        "Generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Locations": ", ".join(selected_locs) if selected_locs else "All",
        "Months": ", ".join(month_sel) if month_sel else "All",
        "Day Filter": week_option,
        "Specific Days": ", ".join(day_sel) if day_sel else "—",
        "Year": year_mode,
        "Total Quantity Sold": f"{total_qty:,.2f}",
        "Product Count": len(report),
        "Note": "Values are quantity sold (AdjQty), not amount",
    }

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="xlsxwriter") as writer:
        pd.DataFrame({"Parameter": list(meta.keys()), "Value": list(meta.values())}).to_excel(
            writer, sheet_name="Report Info", index=False
        )
        report.to_excel(writer, sheet_name="Hourly Quantity", index=False)
        wb = writer.book
        ws = writer.sheets["Hourly Quantity"]
        header_fmt = wb.add_format(
            {"bold": True, "bg_color": PRIMARY_RED, "font_color": GOLD, "border": 1, "align": "center"}
        )
        for col_num, value in enumerate(report.columns.values):
            ws.write(0, col_num, value, header_fmt)
        ws.set_column("A:A", 28)
        for i in range(1, len(report.columns)):
            ws.set_column(i, i, 9)
    buffer.seek(0)

    st.download_button(
        label="⬇️ Download Report (Excel)",
        data=buffer.getvalue(),
        file_name=f"ThePlace_Quantity_Report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )

st.markdown(
    '<div class="footer">Values are <b>quantity sold</b> · Midnight–6:59 AM shifted +12 hours</div>',
    unsafe_allow_html=True,
)
