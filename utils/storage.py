"""
Persistent storage for location data.
Each location is saved as a parquet file under data/.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)


def _safe_name(location: str) -> str:
    return "".join(c if c.isalnum() or c in "-_" else "_" for c in location.strip()).strip("_") or "unknown"


def location_path(location: str) -> Path:
    return DATA_DIR / f"{_safe_name(location)}.parquet"


def save_location_data(df: pd.DataFrame, location: str, mode: str = "replace") -> None:
    """
    Save processed data for a location.
    mode: 'replace' overwrites, 'append' concatenates with existing.
    """
    path = location_path(location)
    df = df.copy()
    df["Location"] = location

    if mode == "append" and path.exists():
        existing = pd.read_parquet(path)
        combined = pd.concat([existing, df], ignore_index=True)
        combined.to_parquet(path, index=False)
    else:
        df.to_parquet(path, index=False)


def load_location_data(location: str) -> Optional[pd.DataFrame]:
    path = location_path(location)
    if not path.exists():
        return None
    return pd.read_parquet(path)


def load_all_locations(locations: Optional[list[str]] = None) -> pd.DataFrame:
    """Load one or more locations into a single DataFrame."""
    frames = []
    available = list_locations()
    targets = locations if locations else available
    for loc in targets:
        if loc in available:
            df = load_location_data(loc)
            if df is not None and not df.empty:
                frames.append(df)
    if not frames:
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True)


def list_locations() -> list[str]:
    files = sorted(DATA_DIR.glob("*.parquet"))
    names = []
    for f in files:
        try:
            df = pd.read_parquet(f, columns=["Location"])
            loc = df["Location"].iloc[0] if len(df) else f.stem
            names.append(str(loc))
        except Exception:
            names.append(f.stem.replace("_", " "))
    # unique preserve order
    seen = set()
    out = []
    for n in names:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def delete_location(location: str) -> bool:
    path = location_path(location)
    if path.exists():
        path.unlink()
        return True
    return False


def location_summary() -> pd.DataFrame:
    rows = []
    for loc in list_locations():
        df = load_location_data(loc)
        if df is None or df.empty:
            continue
        rows.append({
            "Location": loc,
            "Rows": len(df),
            "Products": df["Items"].nunique(),
            "Total Qty": round(df["AdjQty"].sum(), 1),
            "Months": ", ".join(sorted(df["Month"].dropna().unique().tolist())),
            "Date From": str(df["Rcpt_Date"].min().date()) if df["Rcpt_Date"].notna().any() else "—",
            "Date To": str(df["Rcpt_Date"].max().date()) if df["Rcpt_Date"].notna().any() else "—",
        })
    return pd.DataFrame(rows)
