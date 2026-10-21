#!/usr/bin/env python
"""Search Europe PMC and Crossref for the 14 projects still missing pH."""

from __future__ import annotations

import csv
import json
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
CROSSREF = "https://api.crossref.org/works"


def get_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "mic-re-core-hub/1.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def epmc(query: str, n: int = 3) -> list[dict]:
    params = {"query": query, "format": "json", "pageSize": str(n), "resultType": "core"}
    try:
        payload = get_json(EPMC + "?" + urllib.parse.urlencode(params))
    except Exception:
        return []
    return payload.get("resultList", {}).get("result", [])


def crossref(query: str, n: int = 3) -> list[dict]:
    params = {
        "query.bibliographic": query,
        "rows": str(n),
        "select": "DOI,title,author,container-title,issued",
    }
    try:
        payload = get_json(CROSSREF + "?" + urllib.parse.urlencode(params))
    except Exception:
        return []
    return payload.get("message", {}).get("items", [])


def main() -> None:
    rows = list(csv.DictReader((DATA / "45_project_covariates.csv").open(encoding="utf-8-sig")))
    ena = {r["project"]: r for r in csv.DictReader((DATA / "ena_project_metadata.csv").open(encoding="utf-8-sig"))}

    out = []
    for row in rows:
        if row["ph_best"]:
            continue
        project = row["project"]
        title = ena.get(project, {}).get("study_title_ena", "").strip()
        title = title.rsplit(" (", 1)[0]
        query = f'TITLE:"{title}"' if title else project
        hits = epmc(query, 5)
        if not hits:
            hits = epmc(project, 5)
        for hit in hits:
            out.append(
                {
                    "project": project,
                    "crop": row["crop"],
                    "source": "EuropePMC",
                    "query": query,
                    "title": hit.get("title", ""),
                    "authors": hit.get("authorString", ""),
                    "journal": hit.get("journalTitle", ""),
                    "year": hit.get("pubYear", ""),
                    "doi": hit.get("doi", ""),
                    "pmid": hit.get("pmid", ""),
                    "pmcid": hit.get("pmcid", ""),
                    "abstract": (hit.get("abstractText", "") or "")[:500],
                }
            )
        for hit in crossref(title or project, 3):
            out.append(
                {
                    "project": project,
                    "crop": row["crop"],
                    "source": "Crossref",
                    "query": title,
                    "title": " ".join(hit.get("title", [])),
                    "authors": "; ".join(
                        f"{a.get('given','')} {a.get('family','')}" for a in hit.get("author", [])[:6]
                    ),
                    "journal": " ".join(hit.get("container-title", [])),
                    "year": (hit.get("issued", {}).get("date-parts", [[None]])[0][0] or ""),
                    "doi": hit.get("DOI", ""),
                    "pmid": "",
                    "pmcid": "",
                    "abstract": "",
                }
            )

    fields = [
        "project",
        "crop",
        "source",
        "query",
        "title",
        "authors",
        "journal",
        "year",
        "doi",
        "pmid",
        "pmcid",
        "abstract",
    ]
    with (DATA / "missing_paper_search.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(out)

    for item in out:
        print(f"{item['project']}\t{item['source']}\t{item['year']}\t{item['title'][:110]}\t{item['doi']}")
    print(f"rows={len(out)}")


if __name__ == "__main__":
    main()
