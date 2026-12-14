"""Build hourly quantity reports and Excel downloads."""

from __future__ import annotations

from datetime import datetime
from io import BytesIO

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

HOURS = list(range(7, 24))


def generate_report(
    df: pd.DataFrame,
    selected_locations: list[str] | None,
    selected_months: list[str] | None,
    day_filter: str,
    selected_days: list[str] | None = None,
) -> tuple[pd.DataFrame, int]:
    """
    day_filter: 'All days' | 'Weekday' | 'Weekend' | 'Specific'
    Returns (pivot table, row count used).
    """
    data = df
    if selected_locations:
        data = data[data["Location"].isin(selected_locations)]
    if selected_months and "All" not in selected_months:
        data = data[data["Month"].isin(selected_months)]
    if day_filter == "Weekday":
        data = data[data["Week Type"] == "Weekday"]
    elif day_filter == "Weekend":
        data = data[data["Week Type"] == "Weekend"]
    elif day_filter == "Specific" and selected_days:
        data = data[data["Day"].isin(selected_days)]

    data = data[data["Adj_Hour"].between(7, 23)]
    if data.empty:
        return pd.DataFrame(), 0

    pivot = pd.pivot_table(
        data,
        values="AdjQty",
        index="Items",
        columns="Adj_Hour",
        aggfunc="sum",
        fill_value=0,
    )
    for h in HOURS:
        if h not in pivot.columns:
            pivot[h] = 0
    pivot = pivot[HOURS].sort_index()
    pivot["Total"] = pivot.sum(axis=1)
    totals = pivot.sum(axis=0)
    totals.name = "TOTAL"
    pivot = pd.concat([pivot, totals.to_frame().T])
    return pivot, len(data)


def create_excel_download(pivot: pd.DataFrame, filter_info: dict) -> BytesIO:
    wb = Workbook()
    ws = wb.active
    ws.title = "Report"

    header_fill = PatternFill("solid", fgColor="C41230")
    header_font = Font(name="Arial", bold=True, size=10, color="FFFFFF")
    total_fill = PatternFill("solid", fgColor="E0B044")
    total_font = Font(name="Arial", bold=True, size=10)
    normal_font = Font(name="Arial", size=10)
    thin = Border(
        left=Side(style="thin", color="B0B0B0"),
        right=Side(style="thin", color="B0B0B0"),
        top=Side(style="thin", color="B0B0B0"),
        bottom=Side(style="thin", color="B0B0B0"),
    )
    center = Alignment(horizontal="center", vertical="center")

    ws["A1"] = "The Place — PRODUCT HOURLY SALES (Quantity / AdjQty)"
    ws["A1"].font = Font(name="Arial", bold=True, size=14, color="C41230")
    ws.merge_cells("A1:S1")
    ws["A2"] = f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    ws["A2"].font = Font(name="Arial", size=9, italic=True)

    row = 3
    for k, v in filter_info.items():
        ws.cell(row=row, column=1, value=f"{k}:").font = Font(name="Arial", bold=True, size=9)
        ws.cell(row=row, column=2, value=str(v)).font = Font(name="Arial", size=9)
        row += 1

    header_row = row + 1
    cell = ws.cell(row=header_row, column=1, value="Product")
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = center
    cell.border = thin

    labels = [f"{h}:00" for h in HOURS] + ["Total"]
    for i, label in enumerate(labels, start=2):
        cell = ws.cell(row=header_row, column=i, value=label)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = center
        cell.border = thin

    for r_idx, (product, row_data) in enumerate(pivot.iterrows()):
        excel_row = header_row + 1 + r_idx
        is_total = product == "TOTAL"
        cell = ws.cell(row=excel_row, column=1, value=product)
        cell.font = total_font if is_total else normal_font
        cell.border = thin
        if is_total:
            cell.fill = total_fill

        for c_idx, h in enumerate(HOURS + ["Total"], start=2):
            val = row_data[h] if h != "Total" else row_data["Total"]
            try:
                num = round(float(val), 2)
            except (TypeError, ValueError):
                num = 0
            cell = ws.cell(row=excel_row, column=c_idx, value=num)
            cell.font = total_font if is_total else normal_font
            cell.alignment = center
            cell.border = thin
            cell.number_format = "#,##0.00"
            if is_total:
                cell.fill = total_fill

    ws.column_dimensions["A"].width = 42
    for i in range(2, 20):
        ws.column_dimensions[get_column_letter(i)].width = 9
    ws.freeze_panes = f"B{header_row + 1}"

    buf = BytesIO()
    wb.save(buf)
    buf.seek(0)
    return buf


def cleaned_excel_download(df: pd.DataFrame) -> BytesIO:
    """Download the cleaned per-location transaction rows."""
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Cleaned")
    buf.seek(0)
    return buf
