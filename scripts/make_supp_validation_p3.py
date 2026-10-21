#!/usr/bin/env python
"""Build supplementary tables S15-S17 for validation analyses."""

from __future__ import annotations

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from p3_table_schema import display_headers, display_value


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
DEST = ROOT / "稿件" / "Supplementary_Tables_S15-S17.xlsx"

SHEETS = [
    ("S15_within_study", OUT / "within_study_split_half.csv"),
    ("S16_heldout_crop", OUT / "heldout_crop_validation.csv"),
    ("S17_alternative_null", OUT / "alternative_null_results.csv"),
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
