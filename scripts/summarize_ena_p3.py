#!/usr/bin/env python
"""Summarize ENA coverage and join it to the analysis sample table."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"
SAMPLE_META = Path(r"D:\CodexWork\mic-re\out_analysis\sample_meta.csv")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    projects = read_csv(DATA / "ena_project_metadata.csv")
    samples = read_csv(DATA / "ena_sample_metadata.csv")
    analysis = read_csv(SAMPLE_META)

    by_project: dict[str, list[dict[str, str]]] = defaultdict(list)
    for row in samples:
        by_project[row["project"]].append(row)

    lines: list[str] = []
    lines.append("# ENA 元数据覆盖与坐标核对")
    lines.append("")
    lines.append("| project | crop | runs | unique samples | coords | unique coords | lat range | lon range | country |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")

    total_with_coords = 0
    for row in projects:
        project = row["project"]
        rows = by_project.get(project, [])
        coords = []
        for sample in rows:
            try:
                lat = float(sample["lat"])
                lon = float(sample["lon"])
            except (TypeError, ValueError):
                continue
            if -90 <= lat <= 90 and -180 <= lon <= 180 and not (abs(lat) < 1e-9 and abs(lon) < 1e-9):
                coords.append((round(lat, 4), round(lon, 4)))
        if coords:
            total_with_coords += 1
        uniq = sorted(set(coords))
        lat_range = f"{min(c[0] for c in coords):.3f}..{max(c[0] for c in coords):.3f}" if coords else ""
        lon_range = f"{min(c[1] for c in coords):.3f}..{max(c[1] for c in coords):.3f}" if coords else ""
        lines.append(
            f"| {project} | {row['crop']} | {row['n_runs']} | {row['n_unique_samples']} | "
            f"{len(coords)} | {len(uniq)} | {lat_range} | {lon_range} | {row['country_top']} |"
        )

    lines.append("")
    lines.append(f"有坐标的项目：{total_with_coords}/{len(projects)}")

    ena_runs = {row["run_accession"] for row in samples}
    analysis_samples = {row["sample"] for row in analysis}
    matched = analysis_samples & ena_runs
    lines.append("")
    lines.append("## 与现有分析样本的对接")
    lines.append("")
    lines.append(f"- 分析样本数：{len(analysis_samples)}")
    lines.append(f"- ENA run 数：{len(ena_runs)}")
    lines.append(f"- 直接匹配：{len(matched)} ({len(matched)/len(analysis_samples):.1%})")

    missing = sorted(analysis_samples - ena_runs)
    lines.append(f"- 未匹配：{len(missing)}")
    if missing:
        lines.append(f"- 未匹配示例：{', '.join(missing[:20])}")

    out = DATA / "ena_coverage_summary.md"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
