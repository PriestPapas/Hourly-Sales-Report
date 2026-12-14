"""Load, clean, and store location sales data."""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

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


def compute_adj_qty(qty, unit):
    """Excel: IFERROR(IFS(half Portion -> /2, Large Portion -> *1.5), qty)."""
    try:
        qty = float(qty)
    except (TypeError, ValueError):
        return 0.0
    unit = str(unit or "").strip().lower()
    if "half" in unit and "portion" in unit:
        return qty / 2.0
    if "large" in unit and "portion" in unit:
        return qty * 1.5
    if unit == "half portion" or unit.startswith("half "):
        return qty / 2.0
    if unit == "large portion" or unit.startswith("large "):
        return qty * 1.5
    return qty


def parse_hour_from_time(value):
    if value is None or (isinstance(value, float) and np.isnan(value)):
        return np.nan
    if isinstance(value, pd.Timestamp):
        return int(value.hour)
    if hasattr(value, "hour") and not isinstance(value, (int, float)):
        try:
            return int(value.hour)
        except Exception:
            pass
    s = str(value).strip()
    if not s or s.lower() in ("nan", "nat", "none"):
        return np.nan
    if ":" in s:
        try:
            return int(s.split(":")[0])
        except ValueError:
            return np.nan
    try:
        f = float(s)
        if 0 <= f < 1:
            return int(f * 24) % 24
        if 0 <= f <= 23:
            return int(f)
    except ValueError:
        pass
    try:
        ts = pd.to_datetime(s, errors="coerce")
        if pd.notna(ts):
            return int(ts.hour)
    except Exception:
        pass
    return np.nan


def adjust_hour(value):
    """Adj_Hour = HOUR(time) + IF(HOUR(time)<7, 12, 0)."""
    h = parse_hour_from_time(value)
    if h is None or (isinstance(h, float) and np.isnan(h)):
        return np.nan
    h = int(h)
    if h < 7:
        h += 12
    if h < 7 or h > 23:
        return np.nan
    return float(h)


def parse_date_series(series: pd.Series) -> pd.Series:
    if pd.api.types.is_datetime64_any_dtype(series):
        return pd.to_datetime(series, errors="coerce")
    parsed = pd.to_datetime(series, errors="coerce", dayfirst=True)
    if parsed.isna().mean() > 0.5:
        parsed2 = pd.to_datetime(series, errors="coerce", dayfirst=False)
        if parsed2.notna().sum() > parsed.notna().sum():
            parsed = parsed2
    return parsed


def derive_calendar(dates: pd.Series) -> pd.DataFrame:
    out = pd.DataFrame(index=dates.index)
    out["Year"] = dates.dt.year
    out["Month"] = dates.dt.strftime("%b").replace({"Sep": "Sept"})
    out["Day"] = dates.dt.strftime("%a")
    out["Week Type"] = np.where(dates.dt.dayofweek >= 5, "Weekend", "Weekday")
    return out


def vlookup_time(primary: pd.DataFrame, raw: pd.DataFrame) -> pd.Series:
    """VLOOKUP(A, S:W, 3, 0) — Time from column U."""
    if "Receipt No." in raw.columns and "Time" in raw.columns:
        lookup = raw[["Receipt No.", "Time"]].copy()
    elif raw.shape[1] > 20:
        lookup = raw.iloc[:, [18, 20]].copy()
        lookup.columns = ["Receipt No.", "Time"]
    else:
        return pd.Series(np.nan, index=primary.index)

    lookup["Receipt No."] = pd.to_numeric(lookup["Receipt No."], errors="coerce")
    lookup = lookup.dropna(subset=["Receipt No."])
    lookup = lookup.drop_duplicates(subset=["Receipt No."], keep="first")

    keys = pd.to_numeric(primary["Rcpt. No."], errors="coerce")
    return keys.map(lookup.set_index("Receipt No.")["Time"])


def prepare_from_raw(raw: pd.DataFrame, location_name: str) -> pd.DataFrame:
    colmap = {}
    for c in raw.columns:
        cl = str(c).strip().lower()
        if cl in ("rcpt. no.", "rcpt no", "rcpt.no."):
            colmap[c] = "Rcpt. No."
        elif cl in ("rcpt. date", "rcpt date"):
            colmap[c] = "Rcpt. Date"
        elif cl == "items":
            colmap[c] = "Items"
        elif cl == "rate":
            colmap[c] = "Rate"
        elif cl == "quantity":
            colmap[c] = "Quantity"
        elif cl == "unit":
            colmap[c] = "Unit"
        elif cl in ("net. amt.", "net amt", "net amount"):
            colmap[c] = "Net. Amt."

    df = raw.rename(columns=colmap)

    if "Items" not in df.columns and raw.shape[1] >= 6:
        df = raw.iloc[:, :7].copy()
        df.columns = [
            "Rcpt. No.", "Rcpt. Date", "Items", "Rate",
            "Quantity", "Unit", "Net. Amt.",
        ][: df.shape[1]]

    if "Items" in df.columns:
        df = df[df["Items"].astype(str).str.strip().str.lower() != "items"]

    df["Time"] = vlookup_time(df, raw)
    df["AdjQty"] = [compute_adj_qty(q, u) for q, u in zip(df["Quantity"], df["Unit"])]
    df["Adj_Hour"] = df["Time"].map(adjust_hour)

    dates = parse_date_series(df["Rcpt. Date"])
    if "Date" in raw.columns:
        dates = dates.fillna(parse_date_series(raw["Date"]))
    df["Adj Date"] = dates

    cal = derive_calendar(dates)
    df["Month"] = cal["Month"]
    df["Day"] = cal["Day"]
    df["Week Type"] = cal["Week Type"]
    df["Year"] = cal["Year"]

    df["Items"] = df["Items"].map(clean_item_name)
    df["Location"] = str(location_name).strip() or "Unknown"

    keep = [
        "Location", "Items", "AdjQty", "Adj_Hour",
        "Month", "Day", "Week Type", "Year", "Adj Date", "Time",
        "Quantity", "Unit", "Rcpt. No.",
    ]
    keep = [c for c in keep if c in df.columns]
    out = df[keep].copy()
    out = out.dropna(subset=["Items", "Adj_Hour"])
    out = out[out["Adj_Hour"].between(7, 23)]
    out["AdjQty"] = pd.to_numeric(out["AdjQty"], errors="coerce").fillna(0.0)
    out["Adj_Hour"] = out["Adj_Hour"].astype(int)
    return out


@st.cache_data(show_spinner="Reading Excel…", max_entries=4)
def load_raw_excel(file_bytes: bytes, location_name: str | None = None):
    """Returns (cleaned_df, sheet_name, location_used). Location defaults to sheet name."""
    try:
        xl = pd.ExcelFile(BytesIO(file_bytes), engine="openpyxl")
        sheets = xl.sheet_names
        best = sheets[0]
        for s in sheets:
            try:
                head = pd.read_excel(xl, sheet_name=s, nrows=3)
                cols = {str(c).strip().lower() for c in head.columns}
                if "items" in cols or "quantity" in cols or "rcpt. no." in cols:
                    best = s
                    break
            except Exception:
                continue

        raw = pd.read_excel(xl, sheet_name=best, engine="openpyxl")
        loc = (location_name or "").strip() or str(best).strip()
        cleaned = prepare_from_raw(raw, location_name=loc)
        return cleaned, best, loc
    except MemoryError as e:
        raise MemoryError(
            "File is too large for available memory. "
            "Upload one location or a smaller date range."
        ) from e


def _safe_name(location: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in location.strip())[:80]


def save_location(df: pd.DataFrame, location: str) -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    path = DATA_DIR / f"{_safe_name(location)}.parquet"
    df.to_parquet(path, index=False)
    return path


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
        st.session_state["locations_data"] = {}


def store_in_session(location: str, df: pd.DataFrame):
    ensure_session_store()
    st.session_state["locations_data"][location] = df


def session_locations() -> list[str]:
    ensure_session_store()
    return sorted(st.session_state["locations_data"].keys())


def combined_data() -> pd.DataFrame:
    ensure_session_store()
    frames = list(st.session_state["locations_data"].values())
    disk = load_all_saved()
    if not disk.empty:
        session_names = set(st.session_state["locations_data"].keys())
        disk = disk[~disk["Location"].isin(session_names)]
        if not disk.empty:
            frames.append(disk)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)
