#!/usr/bin/env python
"""Build supplementary tables S1-S7 as one Excel workbook."""

from __future__ import annotations

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from p3_table_schema import display_headers, display_value


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
DATA = ROOT / "数据"
DEST = ROOT / "稿件" / "Supplementary_Tables_S1-S7.xlsx"

SHEETS = [
    ("S1_nine_settings", OUT / "core_hub_sensitivity.csv"),
    ("S2_core_threshold", OUT / "core_null_threshold_sensitivity.csv"),
    ("S3_covariate_regression", OUT / "core_hub_covariate_regression.csv"),
    ("S4a_pH_moderator", OUT / "core_hub_ph_moderator.csv"),
    ("S4b_pH_strata", OUT / "core_hub_ph_strata.csv"),
    ("S5_project_design", DATA / "45_project_design_covariates.csv"),
    ("S6a_core_noncore_means", OUT / "core_null_group_summary.csv"),
    ("S6b_core_noncore_diff", OUT / "core_null_group_diff.csv"),
    ("S7_taxon_profile", OUT / "core_taxon_profile.csv"),
]


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))
    return rows[0], rows[1:]


def add_sheet(book: Workbook, title: str, header: list[str], rows: list[list[str]]) -> None:
    sheet = book.create_sheet(title)
    sheet.append(header)
    for row in rows:
        sheet.append([display_value(value) for value in row])
    fill = PatternFill("solid", fgColor="1F4E78")
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for idx, col in enumerate(sheet.columns, start=1):
        width = min(42, max(10, max(len(str(c.value or "")) for c in col) + 2))
        sheet.column_dimensions[get_column_letter(idx)].width = width


def main() -> None:
    book = Workbook()
    book.remove(book.active)
    for title, path in SHEETS:
        if not path.exists():
            continue
        header, rows = read_csv(path)
        add_sheet(book, title, display_headers(header), rows)
    book.save(DEST)
    print(DEST)


if __name__ == "__main__":
    main()
