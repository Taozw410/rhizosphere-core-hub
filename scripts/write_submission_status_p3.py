#!/usr/bin/env python
"""Write the current Paper 3 submission-readiness status."""

from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re") / "论文3-core_hub" / "稿件"

TEXT = r'''# 论文3 投稿就绪度检查（2026-10-21）

## 已完成

| 项目 | 状态 | 文件 |
| --- | --- | --- |
| 第二轮审稿修订 | 已完成 | 00_manuscript_clean.md |
| 主稿 DOCX | 已完成，含连续行号与页码 | 论文3_主稿_20261021.docx |
| 图表合并文档 | 已完成 | 论文3_图表文档_20261021.docx |
| Abstract | 302 words | 01_abstract_draft.md |
| 统计层级与混杂控制 | 已完成 partial、joint strata、project bootstrap、leave-one-project-out | Results 3.2；Methods 5.7；Tables S18-S20 |
| 多起始 Louvain 与模块大小控制 | 已完成 | Results 3.4；Methods 5.5；Table S21 |
| 补充表 S1-S21 | 已完成 | Supplementary_Tables_S1-S7.xlsx、S8-S10.xlsx、S11-S14.xlsx、S15-S17.xlsx、S18-S21.xlsx |
| 图件 TIFF | 300 dpi、LZW | 投稿/04_Figures/Fig1-Fig6、FigS1 |
| 图表文档卫生审核 | 0 unexpected hits | _audit/hygiene_figure_table_20261021.md |
| 主稿 OOXML 审核 | 行号、页码、属性、修订检查通过 | _audit/hygiene_manuscript_20261021.md |
| 渲染 QA | 主稿 25 页、图表文档 39 页，已逐页检查 | _qa_manuscript_v5、_qa_figs_v5 |

## 投稿前仍需完成

| 项目 | 状态 | 说明 |
| --- | --- | --- |
| 仓库 URL/DOI | AUTHOR_INPUT_NEEDED | 主稿仍保留 1 个明确占位符 |
| 目标期刊与当前指南 | 未定 | 需按目标刊调整摘要、参考文献和图表格式 |
| 题名页与 Cover letter | 未完成 | 需作者最终确认单位、邮箱、ORCID、贡献和声明 |
| 外部独立 cohort | 未完成 | 当前仅有 45 项目内部的 held-out-crop 验证 |
| 功能或扰动验证 | 未完成 | 因此只能报告 candidate stable brokers，不能报告 functional keystone |

## 当前判断

修订稿已经消除了主要统计层级、混杂控制、零模型解释、图注不一致和表头格式问题。距离 Microbiome 或 ISME Journal 的主要缺口不再是写作，而是真正的外部验证与功能闭环。
'''


def main() -> None:
    path = ROOT / "投稿就绪度检查.md"
    path.write_text(TEXT, encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
