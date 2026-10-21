#!/usr/bin/env python
"""Build the combined figure and table document for Paper 3."""

from __future__ import annotations

import csv
import re
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

from p3_table_schema import display_headers, table_title


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
DATA = ROOT / "数据"
CAPTIONS = ROOT / "稿件" / "06_figure_captions_draft.md"
DEST = ROOT / "稿件" / "论文3_图表文档_20261021.docx"

FIGURES = [
    ("Fig. 1", "fig_core_prevalence.png"),
    ("Fig. 2", "fig_core_hub_estimator_heatmap.png"),
    ("Fig. 3", "fig_null_lcc_sensitivity.png"),
    ("Fig. 4", "fig_core_noncore_null_means.png"),
    ("Fig. 5", "fig_core_module_metrics.png"),
    ("Fig. 6", "fig_stable_broker_core.png"),
]

SUPP_FIGURE = ("Fig. S1", "fig_core_role_space.png")

CELL_LABELS = {
    "sparcc": "SparCC",
    "spearman_clr": "CLR-Spearman",
    "mb_adj": "MB",
    "glasso_wi": "GLasso",
    "btw_null_z": "Betweenness null z",
    "eig_null_z": "Eigenvector null z",
    "degree": "Degree",
    "eigenvector": "Eigenvector",
}


def format_cell(value: str, column: str = "") -> str:
    text = str(value).strip()
    if text.lower() in {"", "nan", "none"}:
        return "NA" if text.lower() == "nan" else ""
    if text in CELL_LABELS:
        return CELL_LABELS[text]
    try:
        number = float(text)
    except ValueError:
        return text
    if "p-value" in column.lower():
        if number < 0.001:
            return "<0.001"
        return f"{number:.3f}"
    if "threshold" in column.lower():
        return f"{number:.2f}"
    if number.is_integer():
        return str(int(number))
    return f"{number:.3f}"


def parse_captions() -> dict[str, str]:
    text = CAPTIONS.read_text(encoding="utf-8")
    sections: dict[str, list[str]] = {}
    current = None
    for line in text.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = []
        elif current:
            sections[current].append(line)
    out = {}
    for key, lines in sections.items():
        body = " ".join(line.strip() for line in lines if line.strip()).strip()
        out[key] = body
    return out


def caption_for(captions: dict[str, str], prefix: str) -> str:
    for key, value in captions.items():
        if key.startswith(prefix):
            return value
    return ""


def shade(cell, color: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def add_page_number(section) -> None:
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)


AFTER_LNNUMTYPE = (
    "w:pgNumType",
    "w:cols",
    "w:formProt",
    "w:vAlign",
    "w:noEndnote",
    "w:titlePg",
    "w:textDirection",
    "w:bidi",
    "w:rtlGutter",
    "w:docGrid",
    "w:printerSettings",
    "w:sectPrChange",
)


def set_line_numbering(section) -> None:
    sect_pr = section._sectPr
    for old in sect_pr.findall(qn("w:lnNumType")):
        sect_pr.remove(old)
    line_number = OxmlElement("w:lnNumType")
    line_number.set(qn("w:countBy"), "1")
    line_number.set(qn("w:start"), "1")
    line_number.set(qn("w:restart"), "continuous")
    ref = None
    for child in sect_pr:
        if child.tag in tuple(qn(name) for name in AFTER_LNNUMTYPE):
            ref = child
            break
    if ref is None:
        sect_pr.append(line_number)
    else:
        ref.addprevious(line_number)


def landscape_section(doc: Document):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.orientation = WD_ORIENT.LANDSCAPE
    w, h = section.page_width, section.page_height
    if w < h:
        section.page_width, section.page_height = h, w
    return section


def portrait_section(doc: Document):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.orientation = WD_ORIENT.PORTRAIT
    w, h = section.page_width, section.page_height
    if w > h:
        section.page_width, section.page_height = h, w
    return section


def add_table(doc: Document, header: list[str], rows: list[list[str]], font_size: float = 8.0) -> None:
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    hdr = table.rows[0].cells
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    header_flag = OxmlElement("w:tblHeader")
    header_flag.set(qn("w:val"), "true")
    tr_pr.append(header_flag)
    for i, value in enumerate(header):
        hdr[i].text = value
        shade(hdr[i], "1F4E78")
        for p in hdr[i].paragraphs:
            for r in p.runs:
                r.bold = True
                r.font.color.rgb = RGBColor(255, 255, 255)
                r.font.size = Pt(font_size)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = str(value)
            for p in cells[i].paragraphs:
                for r in p.runs:
                    r.font.size = Pt(font_size)
    for row in table.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)


def read_rows(path: Path, max_rows: int | None = None):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))
    header = rows[0]
    body = rows[1:]
    if max_rows is not None:
        body = body[:max_rows]
    return header, body


def add_figure(doc: Document, label: str, path: Path, caption: str) -> None:
    doc.add_heading(label, level=2)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(path), width=Inches(6.2))
    doc.add_paragraph(caption, style="Caption")
    doc.add_page_break()


def main() -> None:
    captions = parse_captions()
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = "Calibri"
    style.font.size = Pt(10)
    style.paragraph_format.space_after = Pt(4)
    doc.styles["Caption"].font.color.rgb = RGBColor(0, 0, 0)
    for name, size in [
        ("Title", 18),
        ("Heading 1", 14),
        ("Heading 2", 12),
        ("Heading 3", 11),
    ]:
        heading = doc.styles[name]
        heading.font.name = "Calibri"
        heading.font.size = Pt(size)
        heading.font.bold = True
        heading.font.color.rgb = RGBColor(0, 0, 0)
        p_pr = heading.element.get_or_add_pPr()
        for border in p_pr.findall(qn("w:pBdr")):
            p_pr.remove(border)
    doc.styles["Caption"].font.size = Pt(8)
    doc.styles["Caption"].font.italic = False

    section = doc.sections[0]
    section.left_margin = Inches(0.7)
    section.right_margin = Inches(0.7)
    section.top_margin = Inches(0.6)
    section.bottom_margin = Inches(0.6)
    add_page_number(section)

    title = doc.add_heading("Paper 3. Figures and tables", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph(
        "Core status and network centrality in rhizosphere microbiomes: an estimator-dependent "
        "association partly explained by prevalence and abundance across 45 studies"
    ).alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_paragraph("Draft, 2026-10-21").alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.add_page_break()

    doc.add_heading("Main figures", level=1)
    for label, filename in FIGURES:
        add_figure(
            doc,
            label,
            OUT / filename,
            caption_for(captions, label.replace("Fig. ", "Fig. ")),
        )

    doc.add_heading("Main tables", level=1)

    doc.add_heading("Table 1. Core-hub Spearman rho across estimators and settings", level=2)
    net = pd.read_csv(OUT / "core_hub_net_settings.csv")
    pivot = net.pivot(index="estimator", columns="setting", values="rho")
    settings = ["g3000", "l010", "main", "norare", "s015", "s040"]
    estimators = ["sparcc", "spearman_clr", "mb_adj", "glasso_wi"]
    pivot = pivot.reindex(index=estimators, columns=[s for s in settings if s in pivot.columns])
    setting_names = {
        "g3000": "Depth >=3,000",
        "l010": "lambda ratio 0.1",
        "main": "Primary",
        "norare": "No rare-taxa filter",
        "s015": "Prevalence 15%",
        "s040": "Prevalence 40%",
    }
    header = ["Estimator"] + [setting_names.get(x, x) for x in pivot.columns]
    estimator_names = {
        "sparcc": "SparCC",
        "spearman_clr": "CLR-Spearman",
        "mb_adj": "MB",
        "glasso_wi": "GLasso",
    }
    rows = [
        [estimator_names.get(idx, idx)]
        + [f"{v:.3f}" if pd.notna(v) else "" for v in pivot.loc[idx].values]
        for idx in pivot.index
    ]
    add_table(doc, header, rows, font_size=8.5)
    doc.add_paragraph(caption_for(captions, "Table 1."), style="Caption")
    doc.add_page_break()

    doc.add_heading("Table 2. Core versus non-core centrality relative to degree-preserving nulls", level=2)
    summary = pd.read_csv(OUT / "core_null_group_summary.csv")
    diff = pd.read_csv(OUT / "core_null_group_diff.csv")
    for metric, label, suffix in [
        ("btw_null_z", "Betweenness", "a"),
        ("eig_null_z", "Eigenvector", "b"),
    ]:
        doc.add_heading(f"Table 2{suffix}. {label} centrality", level=3)
        header = [
            "Estimator",
            "Mean in core features",
            "Mean in non-core features",
            "Mean difference (core minus non-core)",
            "95% CI lower bound",
            "95% CI upper bound",
            "p-value",
        ]
        rows = []
        for (est, met), part in summary.groupby(["estimator", "metric"]):
            if met != metric:
                continue
            core = part[part["group"] == "core"]
            non = part[part["group"] == "noncore"]
            d = diff[(diff["estimator"] == est) & (diff["metric"] == metric)]
            if core.empty or non.empty or d.empty:
                continue
            rows.append(
                [
                    estimator_names.get(est, est),
                    f"{core.iloc[0]['mean']:.2f}",
                    f"{non.iloc[0]['mean']:.2f}",
                    f"{d.iloc[0]['difference']:.2f}",
                    f"{d.iloc[0]['ci_low']:.2f}",
                    f"{d.iloc[0]['ci_high']:.2f}",
                    (
                        "<0.001"
                        if float(d.iloc[0]["p_two_sided"]) < 0.001
                        else f"{d.iloc[0]['p_two_sided']:.3f}"
                    ),
                ]
            )
        add_table(doc, header, rows, font_size=8.5)
    doc.add_paragraph(caption_for(captions, "Table 2."), style="Caption")
    doc.add_page_break()

    doc.add_heading("Table 3. Candidate stable brokers", level=1)
    brokers = pd.read_csv(OUT / "stable_broker_taxa.csv")
    brokers = brokers[brokers["candidate_stable_broker"]].sort_values(
        "stable_broker_score", ascending=False
    ).head(12)
    header = ["feature", "phylum", "broker score", "mean rank", "min rank", "core score", "abundance", "strict"]
    rows = [
        [
            r["feature"],
            r["phylum"],
            f"{r['stable_broker_score']:.3f}",
            f"{r['mean_rank_pct']:.3f}",
            f"{r['min_rank_pct']:.3f}",
            f"{r['min_crop_core_fraction']:.3f}",
            f"{r['mean_relative_abundance']:.5f}",
            "yes" if bool(r["strict_stable_broker"]) else "no",
        ]
        for _, r in brokers.iterrows()
    ]
    add_table(doc, header, rows, font_size=7.5)
    doc.add_paragraph(
        "Top 12 of 18 candidate stable brokers. Full table in Supplementary Tables S8-S10.",
        style="Caption",
    )
    doc.add_page_break()

    doc.add_heading("Supplementary figure", level=1)
    add_figure(
        doc,
        SUPP_FIGURE[0],
        OUT / SUPP_FIGURE[1],
        "Role space of core taxa, betweenness null z versus eigenvector null z, colored by core score.",
    )

    doc.add_heading("Supplementary tables", level=1)
    doc.add_paragraph(
        "Tables S1-S21 are reproduced below where practical. Large tables are represented by a preview "
        "and the complete data are provided in Supplementary_Tables_S1-S7.xlsx, S8-S10.xlsx, "
        "S11-S14.xlsx, S15-S17.xlsx and S18-S21.xlsx."
    )

    supp = [
        ("Table S1. Nine-setting core-hub sensitivity", OUT / "core_hub_sensitivity.csv", 12, ""),
        (
            f"Table S2. {table_title('S2')}",
            OUT / "core_null_threshold_sensitivity.csv",
            20,
            "Null-z values are relative to degree-preserving rewired graphs within the largest connected component.",
        ),
        ("Table S3. Project-level covariate regression", OUT / "core_hub_covariate_regression.csv", 45, ""),
        (f"Table S4a. {table_title('S4')}", OUT / "core_hub_ph_moderator.csv", 12, ""),
        ("Table S4b. pH strata", OUT / "core_hub_ph_strata.csv", 30, ""),
        ("Table S5. Project design covariates", DATA / "45_project_design_covariates.csv", 50, ""),
        ("Table S6a. Core versus non-core null-z summary", OUT / "core_null_group_summary.csv", 20, ""),
        ("Table S6b. Core versus non-core differences", OUT / "core_null_group_diff.csv", 12, ""),
        ("Table S7. Taxon-level core and network profile", OUT / "core_taxon_profile.csv", 35, ""),
        ("Table S8. Stable broker scores", OUT / "stable_broker_taxa.csv", 20, "Preview. Full table in S8-S10 workbook."),
        ("Table S9. Stable broker functional annotation", OUT / "stable_broker_functional_annotation.csv", 20, ""),
        ("Table S10. Stable broker phylum enrichment", OUT / "stable_broker_phylum_enrichment.csv", 10, ""),
        ("Table S11. Network density by estimator", OUT / "network_density_summary.csv", 10, ""),
        ("Table S12. Rank-based core by estimator interaction", OUT / "core_estimator_rank_interaction_results.csv", 12, ""),
        ("Table S13. Project random-effect interaction", OUT / "project_random_interaction_results.csv", 25, ""),
        ("Table S14. Stable broker threshold grid", OUT / "stable_broker_threshold_grid.csv", 65, ""),
        ("Table S15. Within-study split-half validation", OUT / "within_study_split_half.csv", 45, ""),
        ("Table S16. Held-out crop validation", OUT / "heldout_crop_validation.csv", 10, ""),
        ("Table S17. Alternative null models", OUT / "alternative_null_results.csv", 12, ""),
        (
            f"Table S18a. {table_title('S18')}",
            OUT / "joint_prevalence_abundance_permutation.csv",
            12,
            "Joint strata were quintiles of prevalence crossed with quintiles of abundance.",
        ),
        (
            "Table S18b. Partial associations after Freedman-Lane permutation",
            OUT / "partial_core_hub_freedman_lane.csv",
            12,
            "",
        ),
        (
            "Table S18c. Missing-node sensitivity",
            OUT / "missing_node_sensitivity.csv",
            12,
            "Present-only and zero-imputed features were compared on the same analysed feature sets.",
        ),
        (
            f"Table S19. {table_title('S19')}",
            OUT / "project_bootstrap_core_hub_summary.csv",
            12,
            "The resampling unit was the original project within each crop.",
        ),
        (
            f"Table S20. {table_title('S20')}",
            OUT / "leave_one_project_out_summary.csv",
            12,
            "",
        ),
        (
            f"Table S21a. {table_title('S21')}",
            OUT / "core_module_metrics_multistart.csv",
            20,
            "Louvain used 20 seeded starts at resolution 1; maximum-modularity partitions were retained.",
        ),
        (
            "Table S21b. Module-level associations after size adjustment",
            OUT / "module_level_core_multistart_summary.csv",
            12,
            "Correlations were calculated within networks, averaged within projects and bootstrapped over projects.",
        ),
    ]

    in_landscape = False
    first_supp = True
    for title_text, path, max_rows, note in supp:
        if not path.exists():
            continue
        header, rows = read_rows(path, max_rows=max_rows)
        header = display_headers(header)
        rows = [
            [format_cell(value, header[j]) for j, value in enumerate(row)]
            for row in rows
        ]
        wide = len(header) > 10
        if not first_supp:
            if wide and not in_landscape:
                landscape_section(doc)
            elif not wide and in_landscape:
                portrait_section(doc)
            else:
                doc.add_page_break()
        elif wide:
            landscape_section(doc)
        in_landscape = wide
        first_supp = False
        doc.add_heading(title_text, level=2)
        add_table(doc, header, rows, font_size=6.8)
        if note:
            doc.add_paragraph(note, style="Caption")

    for section in doc.sections:
        set_line_numbering(section)
    props = doc.core_properties
    props.author = ""
    props.last_modified_by = ""
    props.title = "Paper 3 figures and tables"
    props.subject = ""
    props.comments = ""
    props.category = ""
    props.keywords = ""
    props.revision = 1
    doc.save(DEST)
    print(DEST)


if __name__ == "__main__":
    main()
