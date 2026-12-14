"""Load, clean, and store location sales data."""

from __future__ import annotations

import os
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

NEEDED_HINTS = {
    "items", "quantity", "unit", "adjqty", "time", "adj_hour",
    "adj date", "week type", "month", "day", "year", "location",
    "rcpt. date", "rcpt. no.",
}

MONTH_ORDER = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sept", "Sep", "Oct", "Nov", "Dec",
]


def clean_item_name(name):
    if pd.isna(name):
        return name
    s = " ".join(str(name).strip().split())
    s = s.title()
    for old, new in [
        ("Xl Vm-", "XL VM-"),
        ("Xl VM-", "XL VM-"),
        ("Vm-", "VM-"),
        ("Vm ", "VM "),
        ("F/Rice", "F/rice"),
        ("J/Rice", "J/rice"),
        ("Smokey J/Rice", "Smokey J/rice"),
        ("Chick In Stew", "Chick in stew"),
        ("In Stew", "in stew"),
        ("In Pepper", "in Pepper"),
    ]:
        s = s.replace(old, new)
    return s


def adjust_hour(value):
    """12:00 AM – 6:59 AM → +12 hours."""
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan
    try:
        if isinstance(value, str) and ":" in value:
            h = int(value.strip().split(":")[0])
        else:
            h = int(float(value))
    except (TypeError, ValueError):
        return np.nan
    if 0 <= h <= 6:
        h += 12
    if h < 7 or h > 23:
        return np.nan
    return float(h)


def compute_adj_qty(qty, unit):
    try:
        qty = float(qty)
    except (TypeError, ValueError):
        return 0.0
    unit = str(unit or "").strip().lower()
    if "half" in unit:
        return qty / 2.0
    if "large" in unit:
        return qty * 1.5
    return qty


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    col_map = {}
    seen_time = False
    for c in df.columns:
        cl = str(c).strip().lower()
        if cl in ("rcpt. date", "rcpt date"):
            col_map[c] = "Rcpt. Date"
        elif cl == "items":
            col_map[c] = "Items"
        elif cl == "quantity":
            col_map[c] = "Quantity"
        elif cl == "unit":
            col_map[c] = "Unit"
        elif cl == "adjqty":
            col_map[c] = "AdjQty"
        elif cl == "time" and not seen_time:
            col_map[c] = "Time"
            seen_time = True
        elif cl == "adj_hour":
            col_map[c] = "Adj_Hour"
        elif cl == "adj date":
            col_map[c] = "Adj Date"
        elif cl == "week type":
            col_map[c] = "Week Type"
        elif cl == "month":
            col_map[c] = "Month"
        elif cl == "day":
            col_map[c] = "Day"
        elif cl == "year":
            col_map[c] = "Year"
        elif cl in ("location", "location name", "loc"):
            col_map[c] = "Location"
    df = df.rename(columns=col_map)
    df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]
    return df


def prepare_dataframe(df: pd.DataFrame, location_name: str) -> pd.DataFrame:
    df = normalize_columns(df)

    if "Items" in df.columns:
        df["Items"] = df["Items"].map(clean_item_name)

    if "AdjQty" not in df.columns or df["AdjQty"].isna().all():
        if "Quantity" in df.columns:
            units = df["Unit"] if "Unit" in df.columns else pd.Series([""] * len(df))
            df["AdjQty"] = [
                compute_adj_qty(q, u) for q, u in zip(df["Quantity"], units)
            ]
        else:
            df["AdjQty"] = 0.0
    else:
        df["AdjQty"] = pd.to_numeric(df["AdjQty"], errors="coerce").fillna(0.0)

    if "Time" in df.columns:
        df["Adj_Hour"] = df["Time"].map(adjust_hour)
    elif "Adj_Hour" in df.columns:
        df["Adj_Hour"] = pd.to_numeric(df["Adj_Hour"], errors="coerce").map(adjust_hour)
    else:
        df["Adj_Hour"] = np.nan

    date_col = None
    if "Adj Date" in df.columns and df["Adj Date"].notna().any():
        date_col = "Adj Date"
    elif "Rcpt. Date" in df.columns:
        date_col = "Rcpt. Date"

    if date_col:
        dates = pd.to_datetime(df[date_col], errors="coerce")
        if "Month" not in df.columns or df["Month"].isna().all():
            df["Month"] = dates.dt.strftime("%b").replace({"Sep": "Sept"})
        if "Day" not in df.columns or df["Day"].isna().all():
            df["Day"] = dates.dt.strftime("%a")
        if "Week Type" not in df.columns or df["Week Type"].isna().all():
            df["Week Type"] = np.where(dates.dt.dayofweek >= 5, "Weekend", "Weekday")
        if "Year" not in df.columns or df["Year"].isna().all():
            df["Year"] = dates.dt.year

    # Always stamp the chosen location name (upload flow)
    df["Location"] = str(location_name).strip() or "Unknown"

    if "Week Type" in df.columns:
        df["Week Type"] = df["Week Type"].astype(str).str.strip().str.title()
    if "Day" in df.columns:
        day_map = {
            "Monday": "Mon", "Tuesday": "Tue", "Wednesday": "Wed",
            "Thursday": "Thu", "Friday": "Fri", "Saturday": "Sat", "Sunday": "Sun",
            "Mon": "Mon", "Tue": "Tue", "Wed": "Wed", "Thu": "Thu",
            "Fri": "Fri", "Sat": "Sat", "Sun": "Sun",
        }
        df["Day"] = (
            df["Day"].astype(str).str.strip()
            .map(lambda x: day_map.get(x, x[:3].title() if len(x) >= 3 else x))
        )
    if "Month" in df.columns:
        month_map = {
            "January": "Jan", "February": "Feb", "March": "Mar", "April": "Apr",
            "May": "May", "June": "Jun", "July": "Jul", "August": "Aug",
            "September": "Sept", "Sep": "Sept", "Sept": "Sept",
            "October": "Oct", "November": "Nov", "December": "Dec",
        }
        df["Month"] = df["Month"].astype(str).str.strip().replace(month_map)

    keep = [
        c for c in [
            "Location", "Items", "AdjQty", "Adj_Hour",
            "Month", "Day", "Week Type", "Year",
        ]
        if c in df.columns
    ]
    out = df[keep].copy()
    out = out.dropna(subset=["Items", "Adj_Hour"])
    out = out[out["Adj_Hour"].between(7, 23)]
    out["AdjQty"] = pd.to_numeric(out["AdjQty"], errors="coerce").fillna(0.0)
    out["Adj_Hour"] = out["Adj_Hour"].astype(int)
    return out


@st.cache_data(show_spinner="Reading Excel…", max_entries=4)
def load_raw_excel(file_bytes: bytes, location_name: str) -> tuple[pd.DataFrame, str]:
    """Parse workbook bytes into a cleaned frame for one location."""
    try:
        xl = pd.ExcelFile(BytesIO(file_bytes), engine="openpyxl")
        sheets = xl.sheet_names
        best = sheets[0]
        for s in sheets:
            try:
                head = pd.read_excel(xl, sheet_name=s, nrows=3)
                cols = {str(c).strip().lower() for c in head.columns}
                if cols & NEEDED_HINTS:
                    best = s
                    break
            except Exception:
                continue

        head = pd.read_excel(xl, sheet_name=best, nrows=1)
        # Keep A–P so column P can carry Location if present
        usecols = list(range(min(16, head.shape[1]))) if head.shape[1] else None
        df = pd.read_excel(xl, sheet_name=best, engine="openpyxl", usecols=usecols)
        cleaned = prepare_dataframe(df, location_name=location_name)
        return cleaned, best
    except MemoryError as e:
        raise MemoryError(
            "File is too large for available memory. "
            "Upload one location or a smaller date range."
        ) from e


def _safe_name(location: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in location.strip())[:80]


def save_location(df: pd.DataFrame, location: str) -> Path:
    """Persist a location parquet locally (works on local runs; ephemeral on Cloud)."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / f"{_safe_name(location)}.parquet"
    df.to_parquet(path, index=False)
    return path


def list_saved_locations() -> list[str]:
    if not DATA_DIR.exists():
        return []
    names = []
    for p in DATA_DIR.glob("*.parquet"):
        try:
            meta = pd.read_parquet(p, columns=["Location"])
            loc = str(meta["Location"].iloc[0]) if len(meta) else p.stem
            names.append(loc)
        except Exception:
            names.append(p.stem)
    return sorted(set(names))


def load_saved_location(location: str) -> pd.DataFrame | None:
    path = DATA_DIR / f"{_safe_name(location)}.parquet"
    if not path.exists():
        # try match by stem scan
        for p in DATA_DIR.glob("*.parquet"):
            try:
                df = pd.read_parquet(p)
                if str(df["Location"].iloc[0]) == location:
                    return df
            except Exception:
                continue
        return None
    return pd.read_parquet(path)


def load_all_saved() -> pd.DataFrame:
    frames = []
    for p in DATA_DIR.glob("*.parquet"):
        try:
            frames.append(pd.read_parquet(p))
        except Exception:
            continue
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def ensure_session_store():
    if "locations_data" not in st.session_state:
        st.session_state["locations_data"] = {}  # name -> DataFrame


def store_in_session(location: str, df: pd.DataFrame):
    ensure_session_store()
    st.session_state["locations_data"][location] = df


def session_locations() -> list[str]:
    ensure_session_store()
    return sorted(st.session_state["locations_data"].keys())


def combined_data(prefer_session: bool = True) -> pd.DataFrame:
    """Merge session-loaded locations and any parquet files on disk."""
    ensure_session_store()
    frames = list(st.session_state["locations_data"].values())
    disk = load_all_saved()
    if not disk.empty:
        # Prefer session copy when both exist for the same location
        session_names = set(st.session_state["locations_data"].keys())
        disk = disk[~disk["Location"].isin(session_names)]
        if not disk.empty:
            frames.append(disk)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)
