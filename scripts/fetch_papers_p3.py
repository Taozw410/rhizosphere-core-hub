#!/usr/bin/env python
"""Link the 45 projects to publications and extract soil-property sentences."""

from __future__ import annotations

import csv
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
DATA = ROOT / "数据"
LIT = ROOT / "文献"
LOG = ROOT / "日志"

SEARCH = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
FULLTEXT = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"

SOIL_TERMS = [
    "ph",
    "soil ph",
    "organic carbon",
    "soil organic",
    "soc",
    "total nitrogen",
    "total n",
    "available phosphorus",
    "available p",
    "olsen",
    "bray",
    "mehlich",
    "clay",
    "silt",
    "sand",
    "texture",
    "soil properties",
    "soil chemical",
    "soil physicochemical",
    "cation exchange",
    "cec",
]


def get(url: str, timeout: int = 90) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "mic-re-core-hub/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def search(query: str, page_size: int = 5) -> list[dict]:
    params = {
        "query": query,
        "format": "json",
        "pageSize": str(page_size),
        "resultType": "core",
    }
    url = SEARCH + "?" + urllib.parse.urlencode(params)
    try:
        payload = json.loads(get(url).decode("utf-8", errors="replace"))
    except Exception as exc:  # noqa: BLE001
        return [{"_error": f"{type(exc).__name__}: {exc}"}]
    return payload.get("resultList", {}).get("result", [])


def split_sentences(text: str) -> list[str]:
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return re.split(r"(?<=[.!?])\s+", text)


def relevant_sentences(text: str) -> list[str]:
    out = []
    for sentence in split_sentences(text):
        low = sentence.lower()
        if any(term in low for term in SOIL_TERMS):
            if len(sentence) <= 600:
                out.append(sentence.strip())
    return out


def main() -> None:
    LIT.mkdir(parents=True, exist_ok=True)
    LOG.mkdir(parents=True, exist_ok=True)

    with (DATA / "projects_seed.csv").open("r", encoding="utf-8-sig", newline="") as handle:
        projects = list(csv.DictReader(handle))

    records: list[dict] = []
    snippet_lines: list[str] = []
    errors: list[str] = []

    for idx, project_row in enumerate(projects, start=1):
        project = project_row["project"]
        hits = search(project, 5)
        if not hits or "_error" in hits[0]:
            title_query = " ".join(project_row["title"].split()[:14])
            hits = search(f'TITLE:"{title_query}"', 5)

        if not hits or "_error" in hits[0]:
            errors.append(f"{project}\tno hit")
            records.append({"project": project, "crop": project_row["crop"], "status": "NO_HIT"})
            print(f"[{idx}/{len(projects)}] {project}: NO_HIT")
            time.sleep(0.3)
            continue

        top = hits[0]
        record = {
            "project": project,
            "crop": project_row["crop"],
            "status": "OK",
            "pmid": top.get("pmid", ""),
            "pmcid": top.get("pmcid", ""),
            "doi": top.get("doi", ""),
            "title": top.get("title", ""),
            "authors": top.get("authorString", ""),
            "journal": top.get("journalTitle", ""),
            "year": top.get("pubYear", ""),
            "is_open_access": top.get("isOpenAccess", ""),
            "abstract": top.get("abstractText", ""),
            "n_hits": len(hits),
            "alt_titles": " | ".join(h.get("title", "") for h in hits[1:4]),
        }
        records.append(record)

        snippets = relevant_sentences(record["abstract"])
        pmcid = record["pmcid"]
        if pmcid:
            try:
                xml = get(FULLTEXT.format(pmcid=pmcid)).decode("utf-8", errors="replace")
                (LIT / f"{project}.xml").write_text(xml, encoding="utf-8")
                snippets.extend(relevant_sentences(xml))
            except Exception as exc:  # noqa: BLE001
                errors.append(f"{project}\tfulltext {type(exc).__name__}: {exc}")

        deduped = list(dict.fromkeys(s for s in snippets if s))
        (LIT / f"{project}_soil_snippets.txt").write_text(
            "\n".join(deduped), encoding="utf-8"
        )
        snippet_lines.append(f"\n## {project} ({record['crop']}) {record['year']} {record['journal']}")
        snippet_lines.append(f"TITLE: {record['title']}")
        snippet_lines.append(f"DOI: {record['doi']}  PMCID: {record['pmcid']}")
        snippet_lines.extend(f"- {s}" for s in deduped[:80])

        print(
            f"[{idx}/{len(projects)}] {project}: pmid={record['pmid']} "
            f"pmcid={record['pmcid']} snippets={len(deduped)}"
        )
        time.sleep(0.3)

    out_csv = DATA / "project_publications.csv"
    fields = [
        "project",
        "crop",
        "status",
        "pmid",
        "pmcid",
        "doi",
        "title",
        "authors",
        "journal",
        "year",
        "is_open_access",
        "n_hits",
        "alt_titles",
        "abstract",
    ]
    with out_csv.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(records)

    (DATA / "project_publications.json").write_text(
        json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    (DATA / "soil_snippets_all.md").write_text("\n".join(snippet_lines), encoding="utf-8")
    if errors:
        (LOG / "paper_errors.txt").write_text("\n".join(errors), encoding="utf-8")

    print(f"projects={len(records)} errors={len(errors)}")


if __name__ == "__main__":
    main()
