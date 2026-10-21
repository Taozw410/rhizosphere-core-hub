#!/usr/bin/env python
"""Build supplementary tables S18-S21 for the second revision."""

from __future__ import annotations

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

from p3_table_schema import display_headers, display_value


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
DEST = ROOT / "稿件" / "Supplementary_Tables_S18-S21.xlsx"

SHEETS = [
    ("S18_confounding", OUT / "joint_prevalence_abundance_permutation.csv"),
    ("S18_partial_freedman", OUT / "partial_core_hub_freedman_lane.csv"),
    ("S18_missing_nodes", OUT / "missing_node_sensitivity.csv"),
    ("S19_project_bootstrap", OUT / "project_bootstrap_core_hub_summary.csv"),
    ("S20_leave_one_project", OUT / "leave_one_project_out_summary.csv"),
    ("S21_module_multistart", OUT / "core_module_metrics_multistart.csv"),
    ("S21_module_level", OUT / "module_level_core_multistart_summary.csv"),
]


def read_csv(path: Path) -> list[list[str]]:
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.reader(handle))


def main() -> None:
    book = Workbook()
    book.remove(book.active)
    for title, path in SHEETS:
        if not path.exists():
            continue
        rows = read_csv(path)
        rows[0] = display_headers(rows[0])
        sheet = book.create_sheet(title)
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
