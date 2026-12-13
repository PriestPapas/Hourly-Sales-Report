"""
Data processing for The Place Report Generator.

Matches Excel logic:
  AdjQty  = IFERROR(IFS(Unit="half Portion", Qty/2, Unit="Large Portion", Qty*1.5), Qty)
  Time    = VLOOKUP(Rcpt.No, S:W, 3, 0)   → secondary Time column
  Adj_Hour = HOUR(Time) + IF(HOUR(Time)<7, 12, 0)
  Adj Date / Week Type / Month / Day / Year derived from Rcpt. Date
  Location = sheet name (or override)
"""

from __future__ import annotations

import re
from datetime import datetime, time
from typing import Optional

import pandas as pd


def clean_product_name(name: str) -> str:
    if not isinstance(name, str) or not name.strip():
        return ""
    cleaned = re.sub(r"\s+", " ", name.strip())
    cleaned = re.sub(r"\s*-\s*", "-", cleaned)
    return " ".join(w.capitalize() for w in cleaned.split(" ") if w)


def parse_time_value(val) -> Optional[time]:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return None
    if isinstance(val, time):
        return val
    if isinstance(val, datetime):
        return val.time()
    if isinstance(val, str):
        val = val.strip()
        for fmt in ("%H:%M:%S", "%H:%M", "%I:%M:%S %p", "%I:%M %p"):
            try:
                return datetime.strptime(val, fmt).time()
            except ValueError:
                continue
        try:
            parts = val.split(":")
            h, m = int(parts[0]), int(parts[1]) if len(parts) > 1 else 0
            s = int(parts[2]) if len(parts) > 2 else 0
            return time(h % 24, m, s)
        except Exception:
            return None
    return None


def adjust_hour(t: Optional[time]) -> Optional[int]:
    """HOUR(t) + IF(HOUR(t)<7, 12, 0)"""
    if t is None:
        return None
    h = t.hour
    return h + 12 if h < 7 else h


def derive_week_type(day_name: str) -> str:
    if day_name in ("Sat", "Sun", "Saturday", "Sunday"):
        return "Weekend"
    return "Weekday"


def compute_adj_qty(quantity, unit) -> float:
    """
    =IFERROR(IFS(F="half Portion", E/2, F="Large Portion", E*1.5), E)
    Case-insensitive match on unit.
    """
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        return 0.0
    u = str(unit or "").strip().lower()
    if u in ("half portion", "halfportion", "half"):
        return qty / 2.0
    if u in ("large portion", "largeportion", "large"):
        return qty * 1.5
    return qty


def parse_date_flexible(val) -> pd.Timestamp:
    """
    Parse dates preferring day-first (DD/MM/YYYY) which matches
    Nigerian / most non-US system formats.
    Already-parsed datetime objects are kept as-is.
    """
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return pd.NaT
    if isinstance(val, datetime):
        return pd.Timestamp(val)
    if isinstance(val, pd.Timestamp):
        return val
    if isinstance(val, str):
        val = val.strip()
        # Try day-first first (01/08/2026 = 1 Aug)
        for dayfirst in (True, False):
            try:
                return pd.to_datetime(val, dayfirst=dayfirst, errors="raise")
            except Exception:
                continue
        return pd.NaT
    try:
        return pd.to_datetime(val, dayfirst=True, errors="coerce")
    except Exception:
        return pd.NaT


def process_raw_data(
    df: pd.DataFrame,
    location_name: Optional[str] = None,
) -> pd.DataFrame:
    """
    Process one sheet of raw POS data into enriched rows.
    Location defaults to the name provided (usually the sheet name).
    """
    df = df.copy()
    # Normalise headers
    df.columns = [
        str(c).strip() if c is not None else f"col_{i}"
        for i, c in enumerate(df.columns)
    ]
    lower = {c.lower(): c for c in df.columns}

    def col(*names):
        for n in names:
            if n.lower() in lower:
                return lower[n.lower()]
        return None

    items_c = col("Items", "Item", "Product", "Product Name")
    qty_c = col("Quantity", "Qty")
    unit_c = col("Unit")
    date_c = col("Rcpt. Date", "Date", "Rcpt Date", "Receipt Date")
    rcpt_c = col("Rcpt. No.", "Rcpt No.", "Rcpt.No.", "Rcpt No")

    # Secondary block: prefer explicit "Receipt No." and second Time column (Time.1)
    sec_rcpt_c = col("Receipt No.", "Receipt No")
    time_hits = [c for c in df.columns if c.lower() == "time" or c.lower().startswith("time.")]
    # Primary time is first; secondary VLOOKUP time is last (Time.1)
    sec_time_c = time_hits[-1] if time_hits else None
    primary_time_c = time_hits[0] if time_hits else None

    # Fallback by position (S=18, U=20)
    if sec_rcpt_c is None and df.shape[1] > 18:
        sec_rcpt_c = df.columns[18]
    if sec_time_c is None and df.shape[1] > 20:
        sec_time_c = df.columns[20]

    if items_c is None:
        raise ValueError("Could not find Items / Product column.")

    out = pd.DataFrame()
    out["Items"] = df[items_c].astype(str).map(clean_product_name)

    # --- AdjQty from Quantity + Unit ---
    qty_series = pd.to_numeric(df[qty_c], errors="coerce").fillna(0) if qty_c else pd.Series(1.0, index=df.index)
    unit_series = df[unit_c] if unit_c else pd.Series("", index=df.index)
    out["AdjQty"] = [
        compute_adj_qty(q, u) for q, u in zip(qty_series, unit_series)
    ]

    # --- Time via VLOOKUP(Rcpt.No → secondary Receipt No. → Time) ---
    def _key(v):
        """Normalise receipt numbers so 1209116 and 1209116.0 match."""
        if v is None or (isinstance(v, float) and pd.isna(v)):
            return None
        try:
            return int(float(v))
        except (TypeError, ValueError):
            return str(v).strip()

    time_map = {}
    if sec_rcpt_c is not None and sec_time_c is not None:
        sec = df[[sec_rcpt_c, sec_time_c]].copy()
        sec["_k"] = sec[sec_rcpt_c].map(_key)
        sec = sec.dropna(subset=["_k"])
        for k, t in zip(sec["_k"], sec[sec_time_c]):
            time_map[k] = t

    if rcpt_c and time_map:
        looked_up = df[rcpt_c].map(_key).map(time_map)
    else:
        looked_up = pd.Series([None] * len(df), index=df.index)

    # Fallback: primary Time column if VLOOKUP misses
    if primary_time_c and primary_time_c != sec_time_c:
        looked_up = looked_up.fillna(df[primary_time_c])

    times = looked_up.map(parse_time_value)
    out["Time"] = times
    out["Adj_Hour"] = times.map(adjust_hour)

    # --- Dates (day-first for string dates) ---
    if date_c:
        out["Rcpt_Date"] = df[date_c].map(parse_date_flexible)
    else:
        out["Rcpt_Date"] = pd.NaT

    out["Adj_Date"] = out["Rcpt_Date"]  # same source; formatted on export
    out["Year"] = out["Rcpt_Date"].dt.year
    out["Month"] = out["Rcpt_Date"].dt.strftime("%b")
    out["Day"] = out["Rcpt_Date"].dt.strftime("%a")
    out["Week_Type"] = out["Day"].map(
        lambda d: derive_week_type(d) if pd.notna(d) else None
    )

    out["Location"] = (location_name or "Unknown").strip()

    # Keep receipt no for reference
    if rcpt_c:
        out["Rcpt_No"] = df[rcpt_c]

    out = out[out["Items"].str.len() > 0].copy().reset_index(drop=True)
    return out


def generate_report(
    df: pd.DataFrame,
    months: Optional[list] = None,
    days: Optional[list] = None,
    week_filter: str = "All",
    locations: Optional[list] = None,
    year: Optional[int] = None,
) -> pd.DataFrame:
    """Product × Hour (7–23) pivot of AdjQty (quantity sold)."""
    data = df.copy()
    if year is not None:
        data = data[data["Year"] == year]
    if months:
        data = data[data["Month"].isin(months)]
    if locations:
        data = data[data["Location"].isin(locations)]
    if week_filter == "Weekdays":
        data = data[data["Week_Type"] == "Weekday"]
    elif week_filter == "Weekends":
        data = data[data["Week_Type"] == "Weekend"]
    elif week_filter == "Custom" and days:
        data = data[data["Day"].isin(days)]

    data = data[data["Adj_Hour"].notna()]
    data = data[(data["Adj_Hour"] >= 7) & (data["Adj_Hour"] <= 23)]

    hours = list(range(7, 24))
    labels = [f"{h}:00" for h in hours]
    if data.empty:
        return pd.DataFrame(columns=["Product"] + labels + ["Total"])

    pivot = data.groupby(["Items", "Adj_Hour"])["AdjQty"].sum().unstack(fill_value=0)
    for h in hours:
        if h not in pivot.columns:
            pivot[h] = 0
    pivot = pivot[hours]
    pivot.columns = labels
    pivot["Total"] = pivot.sum(axis=1)
    pivot = pivot.reset_index().rename(columns={"Items": "Product"})
    pivot = pivot.sort_values("Product").reset_index(drop=True)
    for c in pivot.columns:
        if c != "Product":
            pivot[c] = pivot[c].round(2)
    return pivot


def get_available_filters(df: pd.DataFrame) -> dict:
    order = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    months = [m for m in order if m in set(df["Month"].dropna().unique())]
    return {
        "months": months,
        "days": ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"],
        "locations": sorted(
            x for x in df["Location"].dropna().unique().tolist()
            if x and x != "Unknown"
        ),
        "years": sorted(df["Year"].dropna().unique().astype(int).tolist()),
        "products": sorted(df["Items"].dropna().unique().tolist()),
    }
