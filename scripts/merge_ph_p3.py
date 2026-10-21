#!/usr/bin/env python
"""Merge nearest-pixel SoilGrids values and build the analysis pH column."""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    master = read_csv(DATA / "45_project_covariates.csv")
    fill = {r["project"]: r for r in read_csv(DATA / "soilgrids_nearest_fill.csv")}

    rows = []
    for row in master:
        project = row["project"]
        f = fill.get(project, {})
        sg_ph = f.get("ph_soilgrids", "")
        measured = row.get("ph_measured", "")
        ph_analysis = measured or sg_ph
        source = "measured" if measured else ("SoilGrids_nearest" if sg_ph else "")

        diff = ""
        if measured and sg_ph:
            try:
                diff = round(float(measured) - float(sg_ph), 2)
            except ValueError:
                diff = ""

        rows.append(
            {
                "project": project,
                "crop": row["crop"],
                "system_group": row["system_group"],
                "ph_measured": measured,
                "ph_soilgrids_nearest": sg_ph,
                "ph_analysis": ph_analysis,
                "ph_analysis_source": source,
                "ph_measured_minus_sg": diff,
                "sg_offset_deg": f.get("offset_deg", ""),
                "sg_fill_status": f.get("fill_status", ""),
                "soc_soilgrids_nearest_g_kg": f.get("soc_soilgrids_g_kg", ""),
                "clay_soilgrids_nearest_pct": f.get("clay_soilgrids_pct", ""),
                "silt_soilgrids_nearest_pct": f.get("silt_soilgrids_pct", ""),
                "sand_soilgrids_nearest_pct": f.get("sand_soilgrids_pct", ""),
                "n_soilgrids_nearest_pct": f.get("n_soilgrids_pct", ""),
                "cec_soilgrids_nearest_cmol_kg": f.get("cec_soilgrids_cmol_kg", ""),
            }
        )

    fields = list(rows[0].keys())
    with (DATA / "45_project_covariates_ph.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    paired = [r for r in rows if r["ph_measured"] and r["ph_soilgrids_nearest"]]
    diffs = [float(r["ph_measured_minus_sg"]) for r in paired]
    lines = [
        "# pH 补全与实测–模型一致性",
        "",
        f"- 实测 pH：{sum(1 for r in rows if r['ph_measured'])}/45",
        f"- 最近像元 SoilGrids pH：{sum(1 for r in rows if r['ph_soilgrids_nearest'])}/45",
        f"- `ph_analysis`（实测优先、模型兜底）：{sum(1 for r in rows if r['ph_analysis'])}/45",
        f"- 两者都有：{len(paired)} 项",
        "",
        "## 实测 − SoilGrids（同项目）",
        "",
        "| 统计量 | 值 |",
        "| --- | --- |",
    ]
    if diffs:
        mean = sum(diffs) / len(diffs)
        sd = (sum((x - mean) ** 2 for x in diffs) / len(diffs)) ** 0.5
        xs = [float(r["ph_measured"]) for r in paired]
        ys = [float(r["ph_soilgrids_nearest"]) for r in paired]
        mx = sum(xs) / len(xs)
        my = sum(ys) / len(ys)
        cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        sx = (sum((x - mx) ** 2 for x in xs)) ** 0.5
        sy = (sum((y - my) ** 2 for y in ys)) ** 0.5
        corr = cov / (sx * sy) if sx > 0 and sy > 0 else float("nan")
        lines += [
            f"| n | {len(diffs)} |",
            f"| mean | {mean:.2f} |",
            f"| SD | {sd:.2f} |",
            f"| Pearson r | {corr:.2f} |",
            f"| min | {min(diffs):.2f} |",
            f"| max | {max(diffs):.2f} |",
            f"| \\|diff\\| > 1 pH unit | {sum(1 for x in diffs if abs(x) > 1)} |",
        ]
    lines += [
        "",
        "## 补全项目（实测缺失，使用最近像元）",
        "",
        "| project | crop | SoilGrids pH | offset (deg) |",
        "| --- | --- | --- | --- |",
    ]
    for r in rows:
        if not r["ph_measured"] and r["ph_soilgrids_nearest"]:
            lines.append(
                f"| {r['project']} | {r['crop']} | {r['ph_soilgrids_nearest']} | {r['sg_offset_deg']} |"
            )
    (DATA / "ph_validation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
