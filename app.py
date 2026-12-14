"""The Place — Dashboard (home / first page)."""

from pathlib import Path

import streamlit as st

from utils.data import MONTH_ORDER, combined_data, ensure_session_store
from utils.ui import LOGO, hero, page_setup

page_setup("Dashboard")
hero(
    "Dashboard",
    "Compare quantity sold across locations · hourly patterns · top products",
)

ensure_session_store()
df = combined_data()

if df.empty:
    st.markdown(
        '<div class="tp-card gold">'
        "<h3>Get started</h3>"
        "<p>No location data loaded yet. Pre-loaded data should appear automatically. "
        "If empty, open <b>Data Upload</b> and upload a raw Excel (location from sheet name).</p>"
        "</div>",
        unsafe_allow_html=True,
    )
    st.stop()

locations = sorted(df["Location"].unique().tolist())

st.markdown('<div class="tp-card"><h3>View options</h3>', unsafe_allow_html=True)
f1, f2 = st.columns([2, 1])
with f1:
    view_locs = st.multiselect(
        "Locations to include",
        options=locations,
        default=locations,
        key="dash_locs",
    )
with f2:
    st.write("")
    st.caption(f"{len(view_locs)} of {len(locations)} selected")
st.markdown("</div>", unsafe_allow_html=True)

if view_locs:
    df = df[df["Location"].isin(view_locs)]
if df.empty:
    st.warning("Select at least one location.")
    st.stop()

total_qty = float(df["AdjQty"].sum())
n_tx = len(df)
n_products = df["Items"].nunique()
n_loc = df["Location"].nunique()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total quantity", f"{total_qty:,.1f}")
c2.metric("Transactions", f"{n_tx:,}")
c3.metric("Products", f"{n_products:,}")
c4.metric("Locations", f"{n_loc}")

st.markdown('<div class="tp-card"><h3>Quantity by location</h3>', unsafe_allow_html=True)
by_loc = (
    df.groupby("Location", as_index=False)["AdjQty"]
    .sum()
    .sort_values("AdjQty", ascending=False)
)
st.bar_chart(by_loc.set_index("Location")["AdjQty"], color="#D9241B")
st.markdown("</div>", unsafe_allow_html=True)

col_a, col_b = st.columns(2)
with col_a:
    st.markdown('<div class="tp-card gold"><h3>Hourly pattern</h3>', unsafe_allow_html=True)
    by_hour = (
        df.groupby("Adj_Hour", as_index=False)["AdjQty"]
        .sum()
        .sort_values("Adj_Hour")
    )
    by_hour["Hour"] = by_hour["Adj_Hour"].map(lambda h: f"{int(h)}:00")
    st.bar_chart(by_hour.set_index("Hour")["AdjQty"], color="#E0B044")
    st.markdown("</div>", unsafe_allow_html=True)

with col_b:
    st.markdown('<div class="tp-card gold"><h3>Top products</h3>', unsafe_allow_html=True)
    top = (
        df.groupby("Items", as_index=False)["AdjQty"]
        .sum()
        .sort_values("AdjQty", ascending=False)
        .head(15)
    )
    st.dataframe(
        top.rename(columns={"Items": "Product", "AdjQty": "Quantity"}),
        width="stretch",
        hide_index=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown('<div class="tp-card"><h3>Month breakdown</h3>', unsafe_allow_html=True)
if "Month" in df.columns:
    by_month = df.groupby(["Location", "Month"], as_index=False)["AdjQty"].sum()
    order = [m for m in MONTH_ORDER if m in by_month["Month"].unique()]
    pivot = by_month.pivot_table(
        index="Month", columns="Location", values="AdjQty", aggfunc="sum", fill_value=0
    )
    if order:
        pivot = pivot.reindex([m for m in order if m in pivot.index])
    st.dataframe(pivot.style.format("{:,.1f}"), width="stretch")
st.markdown("</div>", unsafe_allow_html=True)
