"""
Dashboard — multi-location comparison (first page).
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

from utils.storage import list_locations, load_all_locations, location_summary
from utils.theme import CUSTOM_CSS, GOLD, PRIMARY_RED

st.set_page_config(page_title="Dashboard | The Place", page_icon="📈", layout="wide")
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
                <h1>Dashboard</h1>
                <p>Compare quantity sold across locations · Hourly patterns · Top products</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

locations = list_locations()
if not locations:
    st.markdown(
        '<div class="hint">No locations uploaded yet. Go to <b>Data Upload</b> in the sidebar and add your first location.</div>',
        unsafe_allow_html=True,
    )
    st.stop()

# Overview
st.markdown("### Location overview")
summary = location_summary()
st.dataframe(summary, use_container_width=True, hide_index=True)

st.markdown("### Compare locations")
selected = st.multiselect(
    "Select locations to compare",
    options=locations,
    default=locations[: min(6, len(locations))],
    help="Pick one or more locations",
)

if not selected:
    st.info("Select at least one location above.")
    st.stop()

data = load_all_locations(selected)
if data.empty:
    st.warning("No data for the selected locations.")
    st.stop()

months = sorted(data["Month"].dropna().unique().tolist())
month_sel = st.multiselect("Filter by month (optional)", options=months, default=months)
if month_sel:
    data = data[data["Month"].isin(month_sel)]

# KPIs
st.markdown("### Quantity by location")
kpi = (
    data.groupby("Location")
    .agg(Total_Qty=("AdjQty", "sum"), Products=("Items", "nunique"), Transactions=("Items", "count"))
    .reset_index()
)
kpi["Total_Qty"] = kpi["Total_Qty"].round(1)

n = min(4, len(kpi))
cols = st.columns(n)
for i, (_, row) in enumerate(kpi.iterrows()):
    with cols[i % n]:
        st.metric(
            label=str(row["Location"]),
            value=f"{row['Total_Qty']:,.0f}",
            delta=f"{int(row['Products'])} products",
        )

# Bar chart – total qty
st.markdown("### Total quantity sold by location")
fig_bar = px.bar(
    kpi.sort_values("Total_Qty", ascending=False),
    x="Location",
    y="Total_Qty",
    color="Location",
    color_discrete_sequence=px.colors.qualitative.Set2,
    text="Total_Qty",
)
fig_bar.update_traces(texttemplate="%{text:,.0f}", textposition="outside")
fig_bar.update_layout(
    height=380,
    showlegend=False,
    margin=dict(l=10, r=10, t=20, b=40),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    yaxis_title="Quantity sold",
    font=dict(color="#1A1A1A"),
)
st.plotly_chart(fig_bar, use_container_width=True)

# Hourly pattern
st.markdown("### Hourly quantity pattern (7:00 – 23:00)")
hourly = (
    data[data["Adj_Hour"].between(7, 23)]
    .groupby(["Location", "Adj_Hour"])["AdjQty"]
    .sum()
    .reset_index()
)
hourly["Hour"] = hourly["Adj_Hour"].astype(int).map(lambda h: f"{h}:00")

fig_line = px.line(hourly, x="Hour", y="AdjQty", color="Location", markers=True)
fig_line.update_layout(
    height=400,
    margin=dict(l=10, r=10, t=20, b=40),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    yaxis_title="Quantity sold",
    xaxis_title="",
    font=dict(color="#1A1A1A"),
)
st.plotly_chart(fig_line, use_container_width=True)

# Top products
st.markdown("### Top 15 products by quantity")
top = (
    data.groupby("Items")["AdjQty"]
    .sum()
    .sort_values(ascending=False)
    .head(15)
    .reset_index()
)
top.columns = ["Product", "Quantity"]
fig_top = px.bar(
    top,
    x="Quantity",
    y="Product",
    orientation="h",
    color_discrete_sequence=[PRIMARY_RED],
)
fig_top.update_layout(
    height=480,
    yaxis={"categoryorder": "total ascending"},
    margin=dict(l=10, r=10, t=10, b=10),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#1A1A1A"),
)
st.plotly_chart(fig_top, use_container_width=True)

# Weekday vs Weekend
st.markdown("### Weekday vs Weekend quantity")
ww = data.groupby(["Location", "Week_Type"])["AdjQty"].sum().reset_index()
fig_ww = px.bar(
    ww,
    x="Location",
    y="AdjQty",
    color="Week_Type",
    barmode="group",
    color_discrete_map={"Weekday": PRIMARY_RED, "Weekend": GOLD},
)
fig_ww.update_layout(
    height=360,
    margin=dict(l=10, r=10, t=20, b=40),
    plot_bgcolor="rgba(0,0,0,0)",
    paper_bgcolor="rgba(0,0,0,0)",
    yaxis_title="Quantity sold",
    font=dict(color="#1A1A1A"),
)
st.plotly_chart(fig_ww, use_container_width=True)

st.markdown(
    '<div class="footer">All figures are <b>quantity sold</b> (not amount) · Midnight–6:59 AM is counted +12 hours</div>',
    unsafe_allow_html=True,
)
