#!/usr/bin/env python
"""Build project-level design covariates: system type, depth, primer region."""

from __future__ import annotations

import csv
import glob
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"
META = Path(r"D:\CodexWork\mic-re\meta")
STUDY = Path(r"D:\CodexWork\mic-re\out_analysis\study_covariates.csv")

PAIR_REGION = {
    ("GTGYCAGCMGCCGCGGTAA", "GGACTACNVGGGTWTCTAAT"): ("515F/806R", "V4"),
    ("ACTCCTACGGGAGGCAGCAG", "GGACTACNVGGGTWTCTAAT"): ("338F/806R", "V3-V4"),
    ("CCTACGGGNGGCWGCAG", "GACTACHVGGGTATCTAATCC"): ("341F/806R", "V3-V4"),
    ("AGAGTTTGATCMTGGCTCAG", "ATTACCGCGGCTGCTGG"): ("27F/534R", "V1-V3"),
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def cramers_v(table: list[list[int]]) -> float:
    arr = np.array(table, dtype=float)
    total = arr.sum()
    if total == 0:
        return float("nan")
    row = arr.sum(axis=1, keepdims=True)
    col = arr.sum(axis=0, keepdims=True)
    expected = row @ col / total
    chi2 = np.nansum((arr - expected) ** 2 / np.where(expected == 0, np.nan, expected))
    return math.sqrt(chi2 / (total * (min(arr.shape) - 1)))


def main() -> None:
    master = {r["project"]: r for r in read_csv(DATA / "45_project_covariates.csv")}
    study = {r["project"]: r for r in read_csv(STUDY)}

    primer_counts: dict[str, Counter] = defaultdict(Counter)
    for path in glob.glob(str(META / "primer_table*.csv")):
        for row in read_csv(Path(path)):
            project = (row.get("project") or "").strip()
            pf = (row.get("primer_f") or "").strip()
            pr = (row.get("primer_r") or "").strip()
            if project and pf and pr:
                primer_counts[project][(pf, pr)] += 1

    rows = []
    for project, m in master.items():
        s = study.get(project, {})
        depth = s.get("depth_median", "")
        asv_len = s.get("asv_len_mode", "")
        pair = primer_counts[project].most_common(1)[0][0] if primer_counts.get(project) else None
        if pair and pair in PAIR_REGION:
            pair_label, region = PAIR_REGION[pair]
            region_conf = "high"
            region_source = "primer sequence"
        else:
            pair_label, region = "", "unknown"
            region_conf = "none"
            region_source = "missing"
            try:
                length = float(asv_len)
            except (TypeError, ValueError):
                length = None
            if length is not None:
                if length <= 320:
                    region, region_conf, region_source = "V4", "medium", "asv_len_mode <=320 bp"
                else:
                    region, region_conf, region_source = "V3-V4", "medium", "asv_len_mode >320 bp"

        rows.append(
            {
                "project": project,
                "crop": m["crop"],
                "system_group": m["system_group"],
                "system_type": m["system_type"],
                "system_confidence": m["system_confidence"],
                "depth_median": depth,
                "log10_depth": round(math.log10(float(depth)), 4) if depth else "",
                "asv_len_mode": asv_len,
                "primer_pair": pair_label,
                "region": region,
                "region_confidence": region_conf,
                "region_source": region_source,
                "coord_confidence": m["coord_confidence"],
                "ph_best": m["ph_best"],
                "ph_best_source": m["ph_best_source"],
                "gap_flags": m["gap_flags"],
            }
        )

    log_depths = [r["log10_depth"] for r in rows if r["log10_depth"] != ""]
    mean_depth = float(np.mean(log_depths))
    sd_depth = float(np.std(log_depths, ddof=0))
    for row in rows:
        row["depth_z"] = round((row["log10_depth"] - mean_depth) / sd_depth, 4) if row["log10_depth"] != "" else ""

    fields = list(rows[0].keys())
    with (DATA / "45_project_design_covariates.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    systems = ["field", "controlled", "mixed"]
    regions = ["V4", "V3-V4", "V1-V3", "unknown"]
    table = [[sum(1 for r in rows if r["system_group"] == s and r["region"] == g) for g in regions] for s in systems]

    lines = [
        "# 设计协变量平衡",
        "",
        "| system_group | " + " | ".join(regions) + " |",
        "| --- | " + " | ".join("---" for _ in regions) + " |",
    ]
    for i, s in enumerate(systems):
        lines.append("| " + s + " | " + " | ".join(str(v) for v in table[i]) + " |")
    lines.extend(
        [
            "",
            f"Cramér's V (system_group × region) = {cramers_v(table):.3f}",
            "",
            "## 深度",
            "",
            "| system_group | n | median depth | min | max |",
            "| --- | --- | --- | --- | --- |",
        ]
    )
    for s in systems:
        vals = [float(r["depth_median"]) for r in rows if r["system_group"] == s and r["depth_median"]]
        if vals:
            lines.append(
                f"| {s} | {len(vals)} | {np.median(vals):.0f} | {min(vals):.0f} | {max(vals):.0f} |"
            )
    lines.extend(
        [
            "",
            "## 引物区来源",
            "",
            "| 来源 | 项目数 |",
            "| --- | --- |",
        ]
    )
    for key, value in Counter(r["region_source"] for r in rows).most_common():
        lines.append(f"| {key} | {value} |")
    (DATA / "design_covariate_balance.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"rows={len(rows)}")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
