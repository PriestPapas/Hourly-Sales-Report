"""Dashboard — compare quantity sold across locations."""

from pathlib import Path

import pandas as pd
import streamlit as st

from utils.data import MONTH_ORDER, combined_data, ensure_session_store, session_locations

st.set_page_config(
    page_title="Dashboard | The Place",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

logo = Path(__file__).resolve().parent.parent / "assets" / "logo.jpg"
if logo.exists():
    st.sidebar.image(str(logo), width=140)

st.title("Dashboard")
st.caption("Compare **quantity sold** (AdjQty) across locations — not revenue.")

ensure_session_store()
df = combined_data()

if df.empty:
    st.info(
        "No location data loaded yet. Go to **Data Upload**, upload a raw Excel file, "
        "name the location, and save it. Then return here."
    )
    st.stop()

locations = sorted(df["Location"].unique().tolist())
st.sidebar.markdown(f"**Loaded locations:** {len(locations)}")
for loc in locations:
    st.sidebar.write(f"• {loc}")

# KPI row
total_qty = float(df["AdjQty"].sum())
n_tx = len(df)
n_products = df["Items"].nunique()
n_loc = df["Location"].nunique()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total quantity", f"{total_qty:,.1f}")
c2.metric("Transactions", f"{n_tx:,}")
c3.metric("Products", f"{n_products:,}")
c4.metric("Locations", f"{n_loc}")

st.divider()

# Quantity by location
by_loc = (
    df.groupby("Location", as_index=False)["AdjQty"]
    .sum()
    .sort_values("AdjQty", ascending=False)
)
st.subheader("Quantity by location")
st.bar_chart(by_loc.set_index("Location")["AdjQty"])

col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Hourly pattern (all locations)")
    by_hour = (
        df.groupby("Adj_Hour", as_index=False)["AdjQty"]
        .sum()
        .sort_values("Adj_Hour")
    )
    by_hour["Hour"] = by_hour["Adj_Hour"].map(lambda h: f"{int(h)}:00")
    st.bar_chart(by_hour.set_index("Hour")["AdjQty"])

with col_b:
    st.subheader("Top products")
    top = (
        df.groupby("Items", as_index=False)["AdjQty"]
        .sum()
        .sort_values("AdjQty", ascending=False)
        .head(15)
    )
    st.dataframe(top.rename(columns={"Items": "Product", "AdjQty": "Quantity"}), width="stretch", hide_index=True)

st.subheader("Month breakdown")
if "Month" in df.columns:
    by_month = df.groupby(["Location", "Month"], as_index=False)["AdjQty"].sum()
    # Pivot locations as columns
    order = [m for m in MONTH_ORDER if m in by_month["Month"].unique()]
    pivot = by_month.pivot_table(index="Month", columns="Location", values="AdjQty", aggfunc="sum", fill_value=0)
    if order:
        pivot = pivot.reindex([m for m in order if m in pivot.index])
    st.dataframe(pivot.style.format("{:,.1f}"), width="stretch")
