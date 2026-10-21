#!/usr/bin/env python
"""Build the reviewer-revised Paper 3 manuscript DOCX."""

from __future__ import annotations

import os
import sys

ROOT = r"D:\CodexWork\mic-re"
P1_SCRIPTS = os.path.join(ROOT, "论文1-45项目分析", "脚本")
sys.path.insert(0, P1_SCRIPTS)

import docx  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402

import build_manuscript_docx as B  # noqa: E402


MS = os.path.join(ROOT, "论文3-core_hub", "稿件")
SRC = os.path.join(MS, "00_manuscript_clean.md")
DST = os.path.join(MS, "论文3_主稿_20261021.docx")


def main() -> int:
    markdown = open(SRC, encoding="utf-8").read()
    B.FIGMAP = []
    B.figure_for = lambda text, figures_dir: None

    document = docx.Document()
    B.configure_styles(document, 1.5)
    B.render(document, markdown, "", 6.2)
    for table in document.tables:
        tr_pr = table.rows[0]._tr.get_or_add_trPr()
        header = OxmlElement("w:tblHeader")
        header.set(qn("w:val"), "true")
        tr_pr.append(header)

    for section in document.sections:
        B.set_line_numbering(section._sectPr)
        footer = section.footer
        footer.is_linked_to_previous = False
        paragraph = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.text = ""
        B.add_page_field(paragraph)

    props = document.core_properties
    props.author = ""
    props.last_modified_by = ""
    props.title = (
        "Core status and network centrality in rhizosphere microbiomes: "
        "an estimator-dependent association partly explained by prevalence "
        "and abundance across 45 studies"
    )
    props.subject = ""
    props.comments = ""
    props.category = ""
    props.keywords = ""
    props.revision = 1

    document.save(DST)
    print(DST)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
