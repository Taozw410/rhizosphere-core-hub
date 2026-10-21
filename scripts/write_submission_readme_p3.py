#!/usr/bin/env python
"""Update Paper 3 submission-folder documentation."""

from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re") / "论文3-core_hub" / "投稿"

README = r'''# 论文3 投稿骨架

本目录已同步至 2026-10-21 的第二轮审稿修订版。当前主稿不包含作者身份信息；作者信息和仓库 DOI 仍需在投稿前补齐。

## 已放入

- 01_Manuscript/论文3_主稿_20261021.docx：修订主稿，含连续行号和页码。
- 05_Supporting_information/论文3_图表文档_20261021.docx：合并后的主图、主表与补充表审阅文档。
- 04_Figures/Fig1-Fig6.tif、FigS1.tif：300 dpi、LZW 压缩图件。
- 05_Supporting_information/Supplementary_Tables_S1-S7.xlsx。
- 05_Supporting_information/Supplementary_Tables_S8-S10.xlsx。
- 05_Supporting_information/Supplementary_Tables_S11-S14.xlsx。
- 05_Supporting_information/Supplementary_Tables_S15-S17.xlsx。
- 05_Supporting_information/Supplementary_Tables_S18-S21.xlsx。

## 投稿前仍需完成

- 目标期刊及当前版指南（读取后留档）。
- 独立的题名页、Cover letter 与最终匿名检查。
- 仓库 URL 或 DOI，替换正文中的 AUTHOR_INPUT_NEEDED。
- 作者确认声明、基金信息和 CRediT。
- 真正的外部独立 cohort 与功能验证；当前 held-out crop 只属于 45 项目内部验证。
'''

FIGURES = r'''# 论文3 图件清单

| 文件 | 内容 | 源文件 | 状态 |
| --- | --- | --- | --- |
| Fig1.tif | 三作物 core fraction | fig_core_prevalence.png | 300 dpi |
| Fig2.tif | 原始 core-degree 关联与控制 prevalence/abundance 后的偏相关 | fig_core_hub_estimator_heatmap.png | 300 dpi |
| Fig3.tif | 六个设置下的 zero-model 标准化 betweenness/eigenvector 关联 | fig_null_lcc_sensitivity.png | 300 dpi |
| Fig4.tif | core vs non-core null-z 均值及 95% bootstrap CI | fig_core_noncore_null_means.png | 300 dpi |
| Fig5.tif | core score 与连续模块指标的 raw/调整关联 | fig_core_module_metrics.png | 300 dpi |
| Fig6.tif | stable-broker score 与 core score | fig_stable_broker_core.png | 300 dpi |
| FigS1.tif | core role space | fig_core_role_space.png | 300 dpi |

所有 TIFF 均为 300 dpi、LZW 压缩。正式投稿时仍需按目标期刊的字体、字号、线宽及色盲友好要求做最终生产。
'''


def main() -> None:
    (ROOT / "README.md").write_text(README, encoding="utf-8")
    (ROOT / "图件清单.md").write_text(FIGURES, encoding="utf-8")
    print(ROOT / "README.md")
    print(ROOT / "图件清单.md")


if __name__ == "__main__":
    main()
