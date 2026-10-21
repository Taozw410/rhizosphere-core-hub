#!/usr/bin/env python
"""Query SoilGrids for project coordinates and aggregate edaphic covariates."""

from __future__ import annotations

import csv
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"

API = "https://rest.isric.org/soilgrids/v2.0/properties/query"
PROPS = ["phh2o", "soc", "clay", "sand", "silt", "nitrogen", "cec"]
DEPTHS = ["0-5cm", "5-15cm"]

MANUAL = {
    "PRJNA554261": (28.20, 113.00, "Hunan Academy of Agricultural Sciences, Changsha (location text)", "medium"),
    "PRJNA715843": (26.08, 119.30, "Fuzhou, Fujian (location text)", "low"),
    "PRJNA665860": (44.10, 125.77, "centroid of Changchun/Gongzhuling/Wuchang (location text)", "low"),
    "PRJNA596848": (44.10, 125.77, "centroid of Changchun/Gongzhuling/Wuchang (location text)", "low"),
    "PRJNA607209": (32.39, 119.42, "Yangzhou University wheat field (centre + field description)", "medium"),
    "PRJNA1301106": (34.75, 113.62, "Zhengzhou, Henan (centre + province)", "medium"),
    "PRJNA548437": (49.69, 14.01, "Pribram, Czech Republic (description)", "medium"),
    "PRJNA661129": (32.39, 119.42, "Yangzhou University wheat field (centre)", "medium"),
    "PRJNA593708": (52.27, 10.53, "Julius-Kuehn Institut, Braunschweig (centre; pot experiment)", "low"),
    "PRJNA967263": (25.15, 102.75, "Songhuaba watershed, Kunming, Yunnan (description)", "medium"),
}


def get_json(url: str, timeout: int = 120) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "mic-re-core-hub/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def parse_coords(text: str) -> list[tuple[float, float]]:
    out = []
    for match in re.finditer(r"(-?\d+(?:\.\d+)?),\s*(-?\d+(?:\.\d+)?)", text or ""):
        lat = float(match.group(1))
        lon = float(match.group(2))
        if -90 <= lat <= 90 and -180 <= lon <= 180 and not (abs(lat) < 1e-9 and abs(lon) < 1e-9):
            out.append((round(lat, 4), round(lon, 4)))
    return sorted(set(out))


def cap_points(points: list[tuple[float, float]], limit: int = 6) -> list[tuple[float, float]]:
    """Keep a representative subset so a transect does not trigger 50 API calls."""
    if len(points) <= limit:
        return points
    idx = sorted({round(i * (len(points) - 1) / (limit - 1)) for i in range(limit)})
    return [points[i] for i in idx]


def query_point(lat: float, lon: float) -> dict:
    params = [("lon", lon), ("lat", lat)]
    for prop in PROPS:
        params.append(("property", prop))
    for depth in DEPTHS:
        params.append(("depth", depth))
    params.append(("value", "mean"))
    url = API + "?" + urllib.parse.urlencode(params)
    payload = get_json(url)
    out: dict[str, float | str] = {"lat": lat, "lon": lon}
    for layer in payload.get("properties", {}).get("layers", []):
        name = layer.get("name", "")
        for depth in layer.get("depths", []):
            label = depth.get("label", "")
            mean = depth.get("values", {}).get("mean")
            out[f"{name}_{label}_raw"] = mean
    return out


def convert(name: str, raw):
    if raw is None:
        return None
    if name == "phh2o":
        return round(raw / 10, 2)
    if name in {"soc", "clay", "sand", "silt", "cec"}:
        return round(raw / 10, 2)
    if name == "nitrogen":
        return round(raw / 100, 3)
    return raw


def main() -> None:
    with (DATA / "ena_project_metadata.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        projects = list(csv.DictReader(handle))

    project_points: dict[str, list[tuple[float, float]]] = {}
    project_source: dict[str, tuple[str, str]] = {}
    all_points: set[tuple[float, float]] = set()

    for row in projects:
        project = row["project"]
        points = cap_points(parse_coords(row.get("coords_all", "")))
        if points:
            project_points[project] = points
            project_source[project] = ("ENA lat/lon", "high" if row.get("n_with_coords") else "medium")
        elif project in MANUAL:
            lat, lon, source, confidence = MANUAL[project]
            project_points[project] = [(lat, lon)]
            project_source[project] = (source, confidence)
        else:
            project_points[project] = []
            project_source[project] = ("missing", "none")
        all_points.update(project_points[project])

    cache_path = DATA / "soilgrids_points.json"
    cache: dict[str, dict] = {}
    if cache_path.exists():
        cache = json.loads(cache_path.read_text(encoding="utf-8"))

    points = sorted(all_points)
    print(f"projects={len(projects)} unique_points={len(points)} cached={len(cache)}")

    no_fetch = os.environ.get("SOILGRIDS_NO_FETCH") == "1"
    for idx, (lat, lon) in enumerate(points, start=1):
        key = f"{lat:.4f},{lon:.4f}"
        if key in cache:
            continue
        if no_fetch:
            continue
        last_err = ""
        for attempt in range(2):
            try:
                cache[key] = query_point(lat, lon)
                last_err = ""
                break
            except urllib.error.HTTPError as exc:
                last_err = f"HTTP {exc.code}"
            except Exception as exc:  # noqa: BLE001
                last_err = f"{type(exc).__name__}: {exc}"
            time.sleep(3 * (attempt + 1))
        if last_err:
            print(f"[{idx}/{len(points)}] {key}: ERROR {last_err}")
        else:
            print(f"[{idx}/{len(points)}] {key}: ok")
        if idx % 5 == 0:
            cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(0.6)

    cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")

    point_rows = []
    for key, values in sorted(cache.items()):
        row = {"lat": values.get("lat"), "lon": values.get("lon")}
        for prop in PROPS:
            for depth in DEPTHS:
                raw = values.get(f"{prop}_{depth}_raw")
                row[f"{prop}_{depth}_raw"] = raw
                row[f"{prop}_{depth}"] = convert(prop, raw)
        point_rows.append(row)

    point_fields = list(point_rows[0].keys()) if point_rows else ["lat", "lon"]
    with (DATA / "soilgrids_points.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=point_fields)
        writer.writeheader()
        writer.writerows(point_rows)

    project_rows = []
    for row in projects:
        project = row["project"]
        points = project_points.get(project, [])
        values = [cache.get(f"{lat:.4f},{lon:.4f}") for lat, lon in points]
        values = [v for v in values if v]
        source, confidence = project_source.get(project, ("missing", "none"))
        out = {
            "project": project,
            "crop": row["crop"],
            "n_points": len(points),
            "n_points_ok": len(values),
            "lat_mean": round(sum(p[0] for p in points) / len(points), 4) if points else None,
            "lon_mean": round(sum(p[1] for p in points) / len(points), 4) if points else None,
            "lat_min": min(p[0] for p in points) if points else None,
            "lat_max": max(p[0] for p in points) if points else None,
            "lon_min": min(p[1] for p in points) if points else None,
            "lon_max": max(p[1] for p in points) if points else None,
            "coord_source": source,
            "coord_confidence": confidence,
        }
        for prop in PROPS:
            for depth in DEPTHS:
                vals = [convert(prop, v.get(f"{prop}_{depth}_raw")) for v in values]
                vals = [v for v in vals if v is not None]
                out[f"{prop}_{depth}_mean"] = round(sum(vals) / len(vals), 3) if vals else None
                out[f"{prop}_{depth}_min"] = min(vals) if vals else None
                out[f"{prop}_{depth}_max"] = max(vals) if vals else None
        project_rows.append(out)

    fields = list(project_rows[0].keys()) if project_rows else ["project"]
    with (DATA / "soilgrids_project.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(project_rows)

    print(f"done projects={len(project_rows)} points={len(point_rows)}")


if __name__ == "__main__":
    main()
