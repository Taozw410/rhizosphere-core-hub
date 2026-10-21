#!/usr/bin/env python
"""Fetch NCBI BioProject descriptions for the 45 projects."""

from __future__ import annotations

import csv
import json
import time
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"

ESEARCH = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "mic-re-core-hub/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def main() -> None:
    with (DATA / "projects_seed.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        projects = list(csv.DictReader(handle))

    out: list[dict] = []
    for idx, row in enumerate(projects, start=1):
        acc = row["project"]
        uid = ""
        try:
            payload = get_json(
                ESEARCH + "?" + urllib.parse.urlencode(
                    {"db": "bioproject", "term": acc, "retmode": "json"}
                )
            )
            ids = payload.get("esearchresult", {}).get("idlist", [])
            uid = ids[0] if ids else ""
        except Exception as exc:  # noqa: BLE001
            out.append({"project": acc, "crop": row["crop"], "status": f"ESEARCH_ERR:{exc}"})
            continue

        if not uid:
            out.append({"project": acc, "crop": row["crop"], "status": "NO_UID"})
            print(f"[{idx}/{len(projects)}] {acc}: NO_UID")
            continue

        try:
            payload = get_json(
                ESUMMARY + "?" + urllib.parse.urlencode(
                    {"db": "bioproject", "id": uid, "retmode": "json"}
                )
            )
            item = payload.get("result", {}).get(uid, {})
        except Exception as exc:  # noqa: BLE001
            out.append({"project": acc, "crop": row["crop"], "status": f"ESUMMARY_ERR:{exc}"})
            continue

        out.append(
            {
                "project": acc,
                "crop": row["crop"],
                "status": "OK",
                "uid": uid,
                "project_title": item.get("project_title", ""),
                "project_description": item.get("project_description", ""),
                "submitter_organization": item.get("submitter_organization", ""),
                "registration_date": item.get("registration_date", ""),
                "project_data_type": item.get("project_data_type", ""),
            }
        )
        print(
            f"[{idx}/{len(projects)}] {acc}: "
            f"{item.get('project_title','')[:80]}"
        )
        time.sleep(0.35)

    fields = [
        "project",
        "crop",
        "status",
        "uid",
        "project_title",
        "project_description",
        "submitter_organization",
        "registration_date",
        "project_data_type",
    ]
    with (DATA / "bioproject_descriptions.csv").open(
        "w", encoding="utf-8-sig", newline=""
    ) as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(out)

    (DATA / "bioproject_descriptions.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"done {len(out)}")


if __name__ == "__main__":
    main()
