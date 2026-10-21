#!/usr/bin/env python
"""Fetch ENA sample metadata for the 45 core-hub projects.

The ENA portal API is used because its read_run result exposes both run-level
identifiers and sample attributes (lat, lon, ph, country, isolation_source).
All values are written verbatim; no imputation is done here.
"""

from __future__ import annotations

import csv
import json
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import Counter
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
SEED = ROOT / "数据" / "projects_seed.csv"
OUT_DIR = ROOT / "数据"
LOG_DIR = ROOT / "日志"

FIELDS = [
    "run_accession",
    "sample_accession",
    "scientific_name",
    "country",
    "location",
    "lat",
    "lon",
    "collection_date",
    "ph",
    "isolation_source",
    "environment_material",
    "host",
    "sample_title",
    "study_title",
]

BASE = "https://www.ebi.ac.uk/ena/portal/api/filereport"


def fetch_project(project: str) -> tuple[list[dict[str, str]], str]:
    params = {
        "accession": project,
        "result": "read_run",
        "fields": ",".join(FIELDS),
        "format": "tsv",
        "limit": "0",
    }
    url = BASE + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "mic-re-core-hub/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            text = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")[:500]
        return [], f"HTTP {exc.code}: {body}"
    except Exception as exc:  # noqa: BLE001
        return [], f"{type(exc).__name__}: {exc}"

    if not text.strip():
        return [], "empty response"
    reader = csv.DictReader(text.splitlines(), delimiter="\t")
    rows = [dict(row) for row in reader]
    return rows, ""


def as_float(value: str) -> float | None:
    if value is None:
        return None
    value = value.strip()
    if not value or value.lower() in {"na", "nan", "not applicable", "none"}:
        return None
    try:
        out = float(value)
    except ValueError:
        return None
    if math.isnan(out) or math.isinf(out):
        return None
    return out


def clean_coord(lat: float | None, lon: float | None) -> tuple[float, float] | None:
    if lat is None or lon is None:
        return None
    if not (-90 <= lat <= 90 and -180 <= lon <= 180):
        return None
    if abs(lat) < 1e-9 and abs(lon) < 1e-9:
        return None
    return round(lat, 4), round(lon, 4)


def top(counter: Counter, n: int = 5) -> str:
    return "; ".join(f"{k} ({v})" for k, v in counter.most_common(n) if k)


def aggregate(project: str, rows: list[dict[str, str]]) -> dict[str, object]:
    countries: Counter = Counter()
    locations: Counter = Counter()
    coords: Counter = Counter()
    ph_values: list[float] = []
    sources: Counter = Counter()
    hosts: Counter = Counter()
    sample_titles: list[str] = []
    study_titles: Counter = Counter()
    system_hits: Counter = Counter()

    keywords = {
        "pot": ["pot", "potted", "potting"],
        "greenhouse": ["greenhouse", "glasshouse", "growth chamber", "growth room"],
        "field": ["field", "plot", "paddy", "upland", "orchard"],
        "hydroponic": ["hydropon", "nutrient solution"],
    }

    for row in rows:
        countries[row.get("country", "").strip()] += 1
        locations[row.get("location", "").strip()] += 1
        lat = as_float(row.get("lat", ""))
        lon = as_float(row.get("lon", ""))
        coord = clean_coord(lat, lon)
        if coord:
            coords[coord] += 1
        ph = as_float(row.get("ph", ""))
        if ph is not None and 0 < ph < 14:
            ph_values.append(ph)
        sources[row.get("isolation_source", "").strip()] += 1
        hosts[row.get("host", "").strip()] += 1
        title = row.get("sample_title", "").strip()
        if title and len(sample_titles) < 8:
            sample_titles.append(title)
        study_titles[row.get("study_title", "").strip()] += 1

        blob = " ".join(
            [
                row.get("sample_title", ""),
                row.get("isolation_source", ""),
                row.get("study_title", ""),
                row.get("environment_material", ""),
            ]
        ).lower()
        for label, words in keywords.items():
            if any(word in blob for word in words):
                system_hits[label] += 1

    coord_mode = coords.most_common(1)[0][0] if coords else (None, None)
    n_coord = sum(coords.values())
    ph_sorted = sorted(ph_values)
    ph_median = None
    if ph_sorted:
        mid = len(ph_sorted) // 2
        ph_median = (
            ph_sorted[mid]
            if len(ph_sorted) % 2
            else round((ph_sorted[mid - 1] + ph_sorted[mid]) / 2, 4)
        )

    return {
        "project": project,
        "n_runs": len(rows),
        "n_unique_samples": len({r.get("sample_accession", "") for r in rows}),
        "country_top": top(countries, 5),
        "country_all": top(countries, 20),
        "location_top": top(locations, 5),
        "location_all": top(locations, 20),
        "lat_modal": coord_mode[0],
        "lon_modal": coord_mode[1],
        "n_with_coords": n_coord,
        "coords_all": "; ".join(f"{lat},{lon} ({n})" for (lat, lon), n in coords.most_common(20)),
        "ph_n": len(ph_values),
        "ph_median": ph_median,
        "ph_min": min(ph_values) if ph_values else None,
        "ph_max": max(ph_values) if ph_values else None,
        "ph_values": "; ".join(f"{v:g}" for v in ph_sorted[:50]),
        "isolation_source_top": top(sources, 5),
        "host_top": top(hosts, 5),
        "study_title_ena": top(study_titles, 2),
        "sample_title_examples": " | ".join(sample_titles),
        "system_pot_hits": system_hits.get("pot", 0),
        "system_greenhouse_hits": system_hits.get("greenhouse", 0),
        "system_field_hits": system_hits.get("field", 0),
        "system_hydroponic_hits": system_hits.get("hydroponic", 0),
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    LOG_DIR.mkdir(parents=True, exist_ok=True)

    with SEED.open("r", encoding="utf-8-sig", newline="") as handle:
        seed_rows = list(csv.DictReader(handle))

    project_rows: list[dict[str, object]] = []
    sample_rows: list[dict[str, str]] = []
    errors: list[str] = []

    for idx, seed in enumerate(seed_rows, start=1):
        project = seed["project"].strip()
        rows, err = fetch_project(project)
        if err:
            errors.append(f"{project}\t{err}")
            project_rows.append(
                {
                    "project": project,
                    "crop": seed["crop"],
                    "centre": seed["centre"],
                    "title": seed["title"],
                    "ena_status": "ERROR",
                    "ena_error": err,
                }
            )
            print(f"[{idx}/{len(seed_rows)}] {project}: ERROR {err[:120]}")
            time.sleep(0.4)
            continue

        agg = aggregate(project, rows)
        agg.update(
            {
                "crop": seed["crop"],
                "centre": seed["centre"],
                "title": seed["title"],
                "ena_status": "OK" if rows else "EMPTY",
                "ena_error": "",
            }
        )
        project_rows.append(agg)

        for row in rows:
            sample_rows.append(
                {
                    "project": project,
                    "crop": seed["crop"],
                    "run_accession": row.get("run_accession", ""),
                    "sample_accession": row.get("sample_accession", ""),
                    "country": row.get("country", ""),
                    "location": row.get("location", ""),
                    "lat": row.get("lat", ""),
                    "lon": row.get("lon", ""),
                    "collection_date": row.get("collection_date", ""),
                    "ph": row.get("ph", ""),
                    "isolation_source": row.get("isolation_source", ""),
                    "environment_material": row.get("environment_material", ""),
                    "host": row.get("host", ""),
                    "sample_title": row.get("sample_title", ""),
                }
            )

        print(
            f"[{idx}/{len(seed_rows)}] {project}: runs={len(rows)} "
            f"coords={agg['n_with_coords']} ph={agg['ph_n']} "
            f"country={agg['country_top'][:60]}"
        )
        time.sleep(0.4)

    project_csv = OUT_DIR / "ena_project_metadata.csv"
    with project_csv.open("w", encoding="utf-8-sig", newline="") as handle:
        fieldnames = [
            "project",
            "crop",
            "centre",
            "title",
            "ena_status",
            "ena_error",
            "n_runs",
            "n_unique_samples",
            "country_top",
            "country_all",
            "location_top",
            "location_all",
            "lat_modal",
            "lon_modal",
            "n_with_coords",
            "coords_all",
            "ph_n",
            "ph_median",
            "ph_min",
            "ph_max",
            "ph_values",
            "isolation_source_top",
            "host_top",
            "study_title_ena",
            "sample_title_examples",
            "system_pot_hits",
            "system_greenhouse_hits",
            "system_field_hits",
            "system_hydroponic_hits",
        ]
        writer = csv.DictWriter(handle, fieldnames=fieldnames, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(project_rows)

    sample_csv = OUT_DIR / "ena_sample_metadata.csv"
    with sample_csv.open("w", encoding="utf-8-sig", newline="") as handle:
        fieldnames = list(sample_rows[0].keys()) if sample_rows else ["project"]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(sample_rows)

    (OUT_DIR / "ena_project_metadata.json").write_text(
        json.dumps(project_rows, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    if errors:
        (LOG_DIR / "ena_errors.txt").write_text("\n".join(errors), encoding="utf-8")

    print(f"projects={len(project_rows)} sample_rows={len(sample_rows)} errors={len(errors)}")


if __name__ == "__main__":
    main()
