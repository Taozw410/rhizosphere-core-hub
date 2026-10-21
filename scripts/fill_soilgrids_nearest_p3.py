#!/usr/bin/env python
"""Fill missing SoilGrids values by searching the nearest valid pixel."""

from __future__ import annotations

import csv
import json
import math
import time
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"

API = "https://rest.isric.org/soilgrids/v2.0/properties/query"
PROPS = ["phh2o", "soc", "clay", "sand", "silt", "nitrogen", "cec"]
RADII = [0.02, 0.05, 0.10, 0.20, 0.30]
DIRECTIONS = [
    ("N", 0, 1), ("NE", 1, 1), ("E", 1, 0), ("SE", 1, -1),
    ("S", 0, -1), ("SW", -1, -1), ("W", -1, 0), ("NW", -1, 1),
]


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "mic-re-core-hub/1.0"})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def query(lat: float, lon: float) -> dict:
    params = [("lon", lon), ("lat", lat)]
    for prop in PROPS:
        params.append(("property", prop))
    params.append(("depth", "0-5cm"))
    params.append(("value", "mean"))
    url = API + "?" + urllib.parse.urlencode(params)
    payload = get_json(url)
    out = {"lat": lat, "lon": lon}
    for layer in payload.get("properties", {}).get("layers", []):
        name = layer.get("name", "")
        depth = layer.get("depths", [{}])[0]
        out[f"{name}_raw"] = depth.get("values", {}).get("mean")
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
    with (DATA / "45_project_covariates.csv").open(encoding="utf-8-sig", newline="") as handle:
        projects = list(csv.DictReader(handle))

    out = []
    for row in projects:
        project = row["project"]
        if row["ph_soilgrids_0_5"]:
            out.append(
                {
                    "project": project,
                    "crop": row["crop"],
                    "lat_used": row["lat"],
                    "lon_used": row["lon"],
                    "offset_deg": 0,
                    "direction": "original",
                    "ph_soilgrids": row["ph_soilgrids_0_5"],
                    "soc_soilgrids_g_kg": row["soc_soilgrids_0_5_g_kg"],
                    "clay_soilgrids_pct": row["clay_soilgrids_0_5_pct"],
                    "silt_soilgrids_pct": row["silt_soilgrids_0_5_pct"],
                    "sand_soilgrids_pct": row["sand_soilgrids_0_5_pct"],
                    "n_soilgrids_pct": row["n_soilgrids_0_5_pct"],
                    "cec_soilgrids_cmol_kg": row["cec_soilgrids_0_5_cmol_kg"],
                    "fill_status": "original",
                }
            )
            continue
        lat = float(row["lat"]) if row["lat"] else None
        lon = float(row["lon"]) if row["lon"] else None
        if lat is None or lon is None:
            out.append({"project": project, "crop": row["crop"], "fill_status": "no_coords"})
            continue

        found = None
        for radius in RADII:
            for label, dx, dy in DIRECTIONS:
                plat = lat + dy * radius
                plon = lon + dx * radius
                try:
                    values = query(plat, plon)
                except Exception:
                    continue
                if values.get("phh2o_raw") is not None:
                    found = (radius, label, plat, plon, values)
                    break
            if found:
                break
            time.sleep(0.1)

        if found:
            radius, label, plat, plon, values = found
            out.append(
                {
                    "project": project,
                    "crop": row["crop"],
                    "lat_used": round(plat, 4),
                    "lon_used": round(plon, 4),
                    "offset_deg": radius,
                    "direction": label,
                    "ph_soilgrids": convert("phh2o", values.get("phh2o_raw")),
                    "soc_soilgrids_g_kg": convert("soc", values.get("soc_raw")),
                    "clay_soilgrids_pct": convert("clay", values.get("clay_raw")),
                    "silt_soilgrids_pct": convert("silt", values.get("silt_raw")),
                    "sand_soilgrids_pct": convert("sand", values.get("sand_raw")),
                    "n_soilgrids_pct": convert("nitrogen", values.get("nitrogen_raw")),
                    "cec_soilgrids_cmol_kg": convert("cec", values.get("cec_raw")),
                    "fill_status": "nearest_valid_pixel",
                }
            )
        else:
            out.append(
                {
                    "project": project,
                    "crop": row["crop"],
                    "lat_used": lat,
                    "lon_used": lon,
                    "offset_deg": "",
                    "direction": "",
                    "fill_status": "not_found",
                }
            )
        print(project, out[-1].get("fill_status"), out[-1].get("offset_deg"), flush=True)
        time.sleep(0.2)

    fields = [
        "project", "crop", "lat_used", "lon_used", "offset_deg", "direction",
        "ph_soilgrids", "soc_soilgrids_g_kg", "clay_soilgrids_pct",
        "silt_soilgrids_pct", "sand_soilgrids_pct", "n_soilgrids_pct",
        "cec_soilgrids_cmol_kg", "fill_status",
    ]
    with (DATA / "soilgrids_nearest_fill.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(out)
    print(f"rows={len(out)}")


if __name__ == "__main__":
    main()
