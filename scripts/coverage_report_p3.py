#!/usr/bin/env python
"""Write the coverage and provenance report for the core-hub covariate assembly."""

from __future__ import annotations

import csv
from collections import Counter
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    rows = read_csv(DATA / "45_project_covariates.csv")
    samples = read_csv(DATA / "sample_coordinates.csv")

    def has(row: dict[str, str], *keys: str) -> bool:
        return any(row.get(key, "").strip() for key in keys)

    ph_measured = [r for r in rows if has(r, "ph_measured")]
    ph_sg = [r for r in rows if has(r, "ph_soilgrids_0_5")]
    ph_any = [r for r in rows if has(r, "ph_measured", "ph_soilgrids_0_5")]
    soc_measured = [r for r in rows if has(r, "soc_measured_g_kg")]
    soc_sg = [r for r in rows if has(r, "soc_soilgrids_0_5_g_kg")]
    soc_any = [r for r in rows if has(r, "soc_measured_g_kg", "soc_soilgrids_0_5_g_kg")]
    tex_measured = [r for r in rows if has(r, "texture_measured")]
    tex_sg = [r for r in rows if has(r, "texture_soilgrids")]
    tex_any = [r for r in rows if has(r, "texture_measured", "texture_soilgrids")]

    missing_ph = [r for r in rows if not has(r, "ph_measured", "ph_soilgrids_0_5")]
    missing_soc = [r for r in rows if not has(r, "soc_measured_g_kg", "soc_soilgrids_0_5_g_kg")]
    missing_tex = [r for r in rows if not has(r, "texture_measured", "texture_soilgrids")]

    lines = [
        "# 论文3-core_hub 数据覆盖报告",
        "",
        "生成日期：2026-10-19。所有值均保留来源列；未做插补。",
        "",
        "## 一、总览",
        "",
        "| 变量 | 有值项目数 | 实测 | SoilGrids 预测 | 备注 |",
        "| --- | --- | --- | --- | --- |",
        f"| 经纬度 | {sum(1 for r in rows if has(r, 'lat'))}/45 | — | — | 35 项来自 ENA 样本 lat/lon，10 项按描述/机构补 |",
        f"| 田间/盆栽 | {sum(1 for r in rows if r['system_type'] != 'unknown')}/45 | — | — | 编码见 system_type/system_evidence |",
        f"| pH | {len(ph_any)}/45 | {len(ph_measured)} | {len(ph_sg)} | 实测与预测有重叠 |",
        f"| SOC | {len(soc_any)}/45 | {len(soc_measured)} | {len(soc_sg)} | 实测含 OM×0.58 换算 |",
        f"| 质地 | {len(tex_any)}/45 | {len(tex_measured)} | {len(tex_sg)} | 质地类由砂/粉/黏粒比例判定 |",
        "",
        "## 二、系统类型",
        "",
        "| 类型 | 项目数 |",
        "| --- | --- |",
    ]
    for key, value in Counter(r["system_type"] for r in rows).most_common():
        lines.append(f"| {key} | {value} |")

    lines.extend(
        [
            "",
            "## 三、样本级坐标",
            "",
            f"- 分析样本数：{len(samples)}",
            f"- 有样本级经纬度：{sum(1 for r in samples if r.get('coord_level') == 'sample')}",
            f"- 仅有项目级经纬度：{sum(1 for r in samples if r.get('coord_level') == 'project')}",
            "- 说明：项目级坐标用于补全，但没有项目内空间变异，不能用于 within-project 土壤梯度分析。",
            "",
            "## 四、缺失清单",
            "",
            f"### pH 缺失（{len(missing_ph)} 项）",
            "",
            "| project | crop | system | coord_source |",
            "| --- | --- | --- | --- |",
        ]
    )
    for r in missing_ph:
        lines.append(
            f"| {r['project']} | {r['crop']} | {r['system_type']} | {r['coord_source']} |"
        )

    lines.extend(
        [
            "",
            "### SOC 缺失",
            "",
            ", ".join(r["project"] for r in missing_soc) or "无",
            "",
            "### 质地缺失",
            "",
            ", ".join(r["project"] for r in missing_tex) or "无",
            "",
            "## 五、来源与口径",
            "",
            "1. **经纬度**：优先取 ENA `read_run` 的 `lat`/`lon`；同一项目多站点时保留全部坐标并计算均值与范围。缺失时按 BioProject 描述、机构所在地或行政区中心补，`coord_confidence` 标为 medium/low。",
            "2. **田间/盆栽**：优先用 BioProject `project_description` 的原文；没有明确说明的按试验设计推断，`system_confidence` 标为 medium/low。",
            "3. **pH/SOC/质地（SoilGrids）**：ISRIC SoilGrids 250 m 预测值，0–5 cm 与 5–15 cm；pH 为 pH(H2O)，SOC 单位 g/kg，黏粒/粉粒/砂粒单位 %。这是**模型预测**，不是各论文实测值。",
            "4. **pH/SOC/质地（实测）**：只收录开放全文中能定位到具体数值的项目；有机质换算 SOC 用 0.58，已在 notes 标明。",
            "5. **ENA pH 字段**：5,033 条 run 的 `ph` 字段全部为空，因此没有一条样本级实测 pH 直接来自 ENA。",
            "",
            "## 六、使用建议",
            "",
            "- 主分析建议分成两层：**田间子集（19 项）**做土壤理化关系；**全 45 项**只做 core–hub 概念检验与可重复性，不把盆栽与田间混在一起解释土壤梯度。",
            "- 主表的 `ph_best`、`soc_best_g_kg`、`texture_best` 已按“实测优先、SoilGrids 兜底”生成，来源列同时给出；`gap_flags` 标出仍缺的变量。",
            "- 土壤 pH 是站点级变量，不能把 1,219 个样本当独立重复；有效 n 是项目数（45）或平台集群数（39）。",
            "- 有样本级坐标的 935 个样本可用于 within-project 空间/土壤梯度分析；其余样本只有项目级坐标。",
            "- 14 个缺 pH 的项目应在正文或补充材料中明确列为缺失，或用敏感性分析排除；不要用同一作物的均值硬填。",
            "",
        ]
    )

    (DATA / "数据覆盖报告.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"ph_any={len(ph_any)} soc_any={len(soc_any)} tex_any={len(tex_any)}")


if __name__ == "__main__":
    main()
