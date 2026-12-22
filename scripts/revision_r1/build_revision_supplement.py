from __future__ import annotations

from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill


ROOT = Path(r"D:\CodexWork\mic-re")
ANALYSIS = ROOT / "paper3_revision_20261222" / "analysis"
INPUT = ROOT / "paper3_revision_20261222" / "inputs"
OUT = ROOT / "paper3_revision_20261222" / "Supplement_Tables_S0-S27_R1.xlsx"
BASE = (
    ROOT
    / "论文3-core_hub"
    / "投稿"
    / "EJSOBI_20261021"
    / "06_Supplementary"
    / "Supplementary_Tables_S0-S21.xlsx"
)


def write_sheet(workbook, name: str, frame: pd.DataFrame) -> None:
    if name in workbook.sheetnames:
        del workbook[name]
    sheet = workbook.create_sheet(name[:31])
    sheet.append(list(frame.columns))
    for row in frame.itertuples(index=False, name=None):
        sheet.append(
            [
                None if pd.isna(value) else value
                for value in row
            ]
        )
    header_fill = PatternFill("solid", fgColor="1F4E78")
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = header_fill
        cell.alignment = Alignment(vertical="center", wrap_text=True)
    sheet.freeze_panes = "A2"
    for column in sheet.columns:
        width = min(
            45,
            max(11, max(len(str(cell.value or "")) for cell in column) + 2),
        )
        sheet.column_dimensions[column[0].column_letter].width = width


def main() -> None:
    workbook = load_workbook(BASE)

    density = pd.read_csv(ANALYSIS / "revision_density_core_degree_summary.csv")
    density_net = pd.read_csv(ANALYSIS / "revision_density_network_aggregate.csv")
    density = density.merge(density_net, on=["estimator", "specification"], how="left")
    write_sheet(workbook, "S22_density_matching", density)

    stars = pd.read_csv(ANALYSIS / "revision_stars_extended_sensitivity.csv")
    write_sheet(workbook, "S23_stars_extended", stars)

    lcc = pd.read_csv(ANALYSIS / "revision_lcc_retention_all_networks.csv")
    write_sheet(workbook, "S24a_LCC_retention", lcc)
    common = pd.read_csv(ANALYSIS / "revision_lcc_common_intersection_stable_associations.csv")
    write_sheet(workbook, "S24b_common_assoc", common)
    common_counts = pd.read_csv(ANALYSIS / "revision_lcc_common_intersection_counts.csv")
    write_sheet(workbook, "S24c_common_counts", common_counts)

    czm_summary = pd.read_csv(ANALYSIS / "revision_czm_core_degree_summary.csv")
    write_sheet(workbook, "S25a_CZM_summary", czm_summary)
    czm_feature = pd.read_csv(ANALYSIS / "revision_czm_feature_summary.csv")
    write_sheet(workbook, "S25b_CZM_features", czm_feature)

    taxon_summary = pd.read_csv(ANALYSIS / "revision_taxonomic_level_summary.csv")
    write_sheet(workbook, "S26a_taxonomic_summary", taxon_summary)
    taxon_feature = pd.read_csv(ANALYSIS / "revision_taxonomic_level_feature_summary.csv")
    write_sheet(workbook, "S26b_taxonomic_features", taxon_feature)

    crop = pd.read_csv(ANALYSIS / "revision_pair_benchmark_crop_balance.csv")
    system = pd.read_csv(ANALYSIS / "revision_pair_benchmark_system_balance.csv")
    numeric = pd.read_csv(ANALYSIS / "revision_pair_benchmark_balance.csv")
    write_sheet(workbook, "S27a_crop_balance", crop)
    write_sheet(workbook, "S27b_system_balance", system)
    write_sheet(workbook, "S27c_numeric_balance", numeric)

    workbook.save(OUT)
    print(OUT)


if __name__ == "__main__":
    main()
