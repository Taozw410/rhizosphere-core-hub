#!/usr/bin/env python
"""Create a multi-sheet workbook for the core-hub covariate assembly."""

from __future__ import annotations

import csv
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"


def read_csv(path: Path) -> tuple[list[str], list[list[str]]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        rows = list(reader)
    return rows[0], rows[1:]


def add_sheet(book: Workbook, title: str, header: list[str], rows: list[list[str]]) -> None:
    sheet = book.create_sheet(title)
    sheet.append(header)
    for row in rows:
        sheet.append(row)
    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    for idx, column in enumerate(sheet.columns, start=1):
        width = min(42, max(10, max(len(str(cell.value or "")) for cell in column) + 2))
        sheet.column_dimensions[get_column_letter(idx)].width = width


def main() -> None:
    book = Workbook()
    book.remove(book.active)

    header, rows = read_csv(DATA / "45_project_covariates.csv")
    add_sheet(book, "主表", header, rows)

    simple_header = [
        "project",
        "crop",
        "country",
        "lat",
        "lon",
        "system_group",
        "system_type",
        "ph_best",
        "ph_best_source",
        "soc_best_g_kg",
        "soc_best_source",
        "texture_best",
        "texture_best_source",
        "coord_confidence",
        "system_confidence",
        "pmid",
    ]
    index = {name: i for i, name in enumerate(header)}
    simple_rows = [[row[index[name]] for name in simple_header] for row in rows]
    add_sheet(book, "精简表", simple_header, simple_rows)

    with (DATA / "45_project_covariates_simple.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as handle:
        writer = csv.writer(handle)
        writer.writerow(simple_header)
        writer.writerows(simple_rows)

    header, rows = read_csv(DATA / "soilgrids_points.csv")
    add_sheet(book, "SoilGrids点", header, rows)

    header, rows = read_csv(DATA / "project_publications.csv")
    add_sheet(book, "关联论文", header, rows)

    header, rows = read_csv(DATA / "ena_project_metadata.csv")
    add_sheet(book, "ENA项目汇总", header, rows)

    dictionary = [
        ["project", "BioProject 号", "ENA / NCBI"],
        ["crop", "玉米/水稻/小麦", "项目台账"],
        ["country", "ENA country 字段（前 5 个值）", "ENA read_run"],
        ["site", "ENA location 字段（前 5 个值）", "ENA read_run"],
        ["lat", "项目代表纬度（多站点取均值）", "ENA lat 或手工补"],
        ["lon", "项目代表经度（多站点取均值）", "ENA lon 或手工补"],
        ["coord_source", "坐标来源", "本表"],
        ["coord_confidence", "坐标置信度 high/medium/low", "本表"],
        ["system_type", "field / pot-greenhouse / greenhouse / growth chamber / mixed / unknown", "BioProject 描述或论文"],
        ["system_group", "field / controlled / mixed / unknown（分析用粗分组）", "本表"],
        ["system_evidence", "判定依据原文或推断说明", "BioProject 描述"],
        ["system_confidence", "系统类型置信度", "本表"],
        ["pmid / doi / paper_title / paper_year", "关联论文", "Europe PMC"],
        ["ph_soilgrids_0_5", "SoilGrids 0-5 cm pH(H2O) 预测值", "ISRIC SoilGrids 250 m"],
        ["soc_soilgrids_0_5_g_kg", "SoilGrids 0-5 cm SOC 预测值 (g/kg)", "ISRIC SoilGrids 250 m"],
        ["clay/silt/sand_soilgrids_0_5_pct", "SoilGrids 0-5 cm 黏粒/粉粒/砂粒 (%)", "ISRIC SoilGrids 250 m"],
        ["texture_soilgrids", "由 SoilGrids 比例判定的 USDA 质地类", "本表"],
        ["n_soilgrids_0_5_pct", "SoilGrids 0-5 cm 全氮 (g/kg)", "ISRIC SoilGrids 250 m"],
        ["cec_soilgrids_0_5_cmol_kg", "SoilGrids 0-5 cm CEC (cmol(c)/kg)", "ISRIC SoilGrids 250 m"],
        ["ph_soilgrids_5_15", "SoilGrids 5-15 cm pH(H2O) 预测值", "ISRIC SoilGrids 250 m"],
        ["ph_measured", "论文实测 pH", "开放全文"],
        ["ph_method", "实测 pH 方法（水提/比例等）", "开放全文"],
        ["soc_measured_g_kg", "论文实测或 OM×0.58 换算 SOC (g/kg)", "开放全文"],
        ["tn_measured_g_kg", "论文实测全氮 (g/kg)", "开放全文"],
        ["clay/silt/sand_measured_pct", "论文实测质地 (%)", "开放全文"],
        ["texture_measured", "由实测比例判定的 USDA 质地类", "本表"],
        ["ph_best / ph_best_source", "优先实测、否则 SoilGrids 的 pH 及其来源", "本表"],
        ["soc_best_g_kg / soc_best_source", "优先实测、否则 SoilGrids 的 SOC 及其来源", "本表"],
        ["texture_best / texture_best_source", "优先实测、否则 SoilGrids 的质地类及其来源", "本表"],
        ["gap_flags", "该行仍缺的变量或需注意的置信度标记", "本表"],
        ["measured_source", "实测值出处", "开放全文"],
        ["notes", "换算或单位说明", "本表"],
    ]
    add_sheet(book, "数据字典", ["字段", "含义", "来源"], dictionary)

    out = DATA / "45_project_covariates.xlsx"
    book.save(out)
    print(f"saved {out}")


if __name__ == "__main__":
    main()
