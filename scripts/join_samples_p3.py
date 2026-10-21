#!/usr/bin/env python
"""Attach ENA coordinates to the 1,219 analysis samples."""

from __future__ import annotations

import csv
import re
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"
SAMPLE_META = Path(r"D:\CodexWork\mic-re\out_analysis\sample_meta.csv")


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def main() -> None:
    analysis = read_csv(SAMPLE_META)
    ena = read_csv(DATA / "ena_sample_metadata.csv")
    project_rows = {row["project"]: row for row in read_csv(DATA / "45_project_covariates.csv")}

    by_run: dict[str, dict[str, str]] = {}
    for row in ena:
        run = row.get("run_accession", "").strip()
        if run:
            by_run[run] = row

    out = []
    counts = {"exact": 0, "suffix": 0, "none": 0}
    for row in analysis:
        sample = row["sample"].strip()
        match = by_run.get(sample)
        match_type = "exact"
        if match is None:
            base = re.sub(r"_[12]$", "", sample)
            match = by_run.get(base)
            match_type = "suffix"
        if match is None:
            counts["none"] += 1
            proj = project_rows.get(row["project"], {})
            out.append(
                {
                    "project": row["project"],
                    "crop": row["crop"],
                    "sample": sample,
                    "run_accession": "",
                    "country": "",
                    "location": "",
                    "lat": "",
                    "lon": "",
                    "coord_level": "none",
                    "collection_date": "",
                    "isolation_source": "",
                    "host": "",
                    "sample_title": "",
                    "match_type": "none",
                    "ph_project": proj.get("ph_measured") or proj.get("ph_soilgrids_0_5", ""),
                    "ph_source": "measured" if proj.get("ph_measured") else ("soilgrids" if proj.get("ph_soilgrids_0_5") else ""),
                    "soc_project": proj.get("soc_measured_g_kg") or proj.get("soc_soilgrids_0_5_g_kg", ""),
                    "texture_project": proj.get("texture_measured") or proj.get("texture_soilgrids", ""),
                }
            )
            continue
        counts[match_type] += 1
        proj = project_rows.get(row["project"], {})
        lat = match.get("lat", "")
        lon = match.get("lon", "")
        coord_level = "sample" if lat and lon else "project"
        if not (lat and lon):
            lat = proj.get("lat", "")
            lon = proj.get("lon", "")
        out.append(
            {
                "project": row["project"],
                "crop": row["crop"],
                "sample": sample,
                "run_accession": match.get("run_accession", ""),
                "country": match.get("country", ""),
                "location": match.get("location", ""),
                "lat": lat,
                "lon": lon,
                "coord_level": coord_level,
                "collection_date": match.get("collection_date", ""),
                "isolation_source": match.get("isolation_source", ""),
                "host": match.get("host", ""),
                "sample_title": match.get("sample_title", ""),
                "match_type": match_type,
                "ph_project": proj.get("ph_measured") or proj.get("ph_soilgrids_0_5", ""),
                "ph_source": "measured" if proj.get("ph_measured") else ("soilgrids" if proj.get("ph_soilgrids_0_5") else ""),
                "soc_project": proj.get("soc_measured_g_kg") or proj.get("soc_soilgrids_0_5_g_kg", ""),
                "texture_project": proj.get("texture_measured") or proj.get("texture_soilgrids", ""),
            }
        )

    fields = list(out[0].keys())
    with (DATA / "sample_coordinates.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(out)

    with_coords = sum(1 for row in out if row["lat"] and row["lon"])
    print(f"samples={len(out)} matched={counts} with_coords={with_coords}")


if __name__ == "__main__":
    main()
