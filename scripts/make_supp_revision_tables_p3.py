#!/usr/bin/env python
"""Build supplementary tables S11-S14 for revision analyses."""

from __future__ import annotations

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from p3_table_schema import display_headers, display_value


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
DEST = ROOT / "稿件" / "Supplementary_Tables_S11-S14.xlsx"

SHEETS = [
    ("S11_density", OUT / "network_density_summary.csv"),
    ("S12_rank_interaction", OUT / "core_estimator_rank_interaction_results.csv"),
    ("S13_project_random", OUT / "project_random_interaction_results.csv"),
    ("S14_threshold_grid", OUT / "stable_broker_threshold_grid.csv"),
]


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.reader(handle))


def main() -> None:
    book = Workbook()
    book.remove(book.active)
    for title, path in SHEETS:
        if not path.exists():
            continue
        rows = read_csv(path)
        sheet = book.create_sheet(title)
        rows[0] = display_headers(rows[0])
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
    book.save(DEST)
    print(DEST)


if __name__ == "__main__":
    main()
