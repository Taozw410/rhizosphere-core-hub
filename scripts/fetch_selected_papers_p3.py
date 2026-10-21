#!/usr/bin/env python
"""Fetch full text for selected candidate papers that may report soil pH."""

from __future__ import annotations

import json
import re
import time
import urllib.parse
import urllib.request
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
LIT = ROOT / "文献"
DATA = ROOT / "数据"

SEARCH = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
FULLTEXT = "https://www.ebi.ac.uk/europepmc/webservices/rest/{pmcid}/fullTextXML"

CANDIDATES = {
    "PRJNA607209": "10.7717/peerj.10302",
    "PRJNA1261944": "10.1016/j.jenvman.2019.109326",
    "PRJNA1189047": "10.1093/ismeco/ycag028",
    "PRJNA874674": "10.1007/s11104-024-06968-1",
    "PRJNA1146338": "10.1016/j.scitotenv.2025.178413",
    "PRJNA715843": "10.1016/j.chemosphere.2021.133257",
    "PRJNA1136486": "10.1007/s42773-025-00434-6",
    "PRJNA1334676": "10.1016/j.rhisph.2026.101349",
    "PRJNA506457": "10.1038/s41597-025-04651-3",
}


def get(url: str, timeout: int = 90) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "mic-re-core-hub/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def search(doi: str) -> dict:
    params = {"query": f'DOI:"{doi}"', "format": "json", "pageSize": "3", "resultType": "core"}
    payload = json.loads(get(SEARCH + "?" + urllib.parse.urlencode(params)).decode("utf-8"))
    hits = payload.get("resultList", {}).get("result", [])
    return hits[0] if hits else {}


def sentences(text: str) -> list[str]:
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return re.split(r"(?<=[.!?])\s+", text)


def main() -> None:
    out = []
    for project, doi in CANDIDATES.items():
        hit = {}
        try:
            hit = search(doi)
        except Exception as exc:  # noqa: BLE001
            print(f"{project}: search error {exc}", flush=True)
            continue
        record = {
            "project": project,
            "doi": doi,
            "title": hit.get("title", ""),
            "journal": hit.get("journalTitle", ""),
            "year": hit.get("pubYear", ""),
            "pmid": hit.get("pmid", ""),
            "pmcid": hit.get("pmcid", ""),
            "is_open_access": hit.get("isOpenAccess", ""),
            "abstract": hit.get("abstractText", ""),
        }
        out.append(record)
        snippets = []
        pmcid = record["pmcid"]
        if pmcid:
            try:
                xml = get(FULLTEXT.format(pmcid=pmcid)).decode("utf-8", errors="replace")
                (LIT / f"{project}_alt.xml").write_text(xml, encoding="utf-8")
                for s in sentences(xml):
                    low = s.lower()
                    if any(k in low for k in ["soil ph", "ph was", "ph of", "organic carbon", "soc", "clay", "silt", "sand", "soil properties"]):
                        if re.search(r"\d", s) and len(s) < 600:
                            snippets.append(s.strip())
            except Exception as exc:  # noqa: BLE001
                print(f"{project}: fulltext error {exc}", flush=True)
        (LIT / f"{project}_alt_snippets.txt").write_text("\n".join(snippets), encoding="utf-8")
        print(
            f"{project}: {record['year']} {record['journal']} pmcid={pmcid} snippets={len(snippets)}",
            flush=True,
        )
        time.sleep(0.4)

    (DATA / "selected_papers.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"done {len(out)}")


if __name__ == "__main__":
    main()
