#!/usr/bin/env python
"""Retry SoilGrids points that previously returned null layers."""

from __future__ import annotations

import json
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
CACHE = ROOT / "数据" / "soilgrids_points.json"
API = "https://rest.isric.org/soilgrids/v2.0/properties/query"
PROPS = ["phh2o", "soc", "clay", "sand", "silt", "nitrogen", "cec"]
DEPTHS = ["0-5cm", "5-15cm"]


def query(lat: float, lon: float) -> dict:
    params = [("lon", lon), ("lat", lat)]
    for prop in PROPS:
        params.append(("property", prop))
    for depth in DEPTHS:
        params.append(("depth", depth))
    params.append(("value", "mean"))
    url = API + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "mic-re-core-hub/1.0"})
    with urllib.request.urlopen(req, timeout=240) as resp:
        payload = json.loads(resp.read().decode("utf-8", errors="replace"))
    out = {"lat": lat, "lon": lon}
    lay = payload.get("properties", {}).get("layers", [])
    if not lay:
        raise RuntimeError("no layers")
    for layer in lay:
        name = layer.get("name", "")
        for depth in layer.get("depths", []):
            out[f"{name}_{depth.get('label','')}_raw"] = depth.get("values", {}).get("mean")
    if out.get("phh2o_0-5cm_raw") is None:
        raise RuntimeError("null phh2o")
    return out


def main() -> None:
    cache = json.loads(CACHE.read_text(encoding="utf-8"))
    bad = [k for k, v in cache.items() if v.get("phh2o_0-5cm_raw") is None]
    print(f"bad={len(bad)}", flush=True)
    for idx, key in enumerate(bad, start=1):
        lat_s, lon_s = key.split(",")
        lat, lon = float(lat_s), float(lon_s)
        try:
            cache[key] = query(lat, lon)
            print(f"[{idx}/{len(bad)}] {key}: OK", flush=True)
        except Exception as exc:  # noqa: BLE001
            print(f"[{idx}/{len(bad)}] {key}: {type(exc).__name__}: {exc}", flush=True)
        CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
        time.sleep(2)


if __name__ == "__main__":
    main()
