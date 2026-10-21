#!/usr/bin/env python
"""Extract candidate measured soil-property sentences from open full texts."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
LIT = ROOT / "文献"
OUT = ROOT / "数据" / "measured_soil_candidates.md"

PATTERNS = {
    "pH": re.compile(r"(?:soil\s+)?pH[^.]{0,160}?\d+(?:\.\d+)?", re.I),
    "SOC": re.compile(
        r"(?:soil\s+organic\s+carbon|organic\s+carbon|\bSOC\b|organic\s+matter)[^.]{0,160}?\d+(?:\.\d+)?",
        re.I,
    ),
    "texture": re.compile(r"(?:clay|silt|sand)[^.]{0,120}?\d+(?:\.\d+)?\s*%", re.I),
}


def sentences(xml: str) -> list[str]:
    text = re.sub(r"<(?:ref-list|back|table-wrap|fig)[^>]*>.*?</(?:ref-list|back|table-wrap|fig)>", " ", xml, flags=re.S)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return re.split(r"(?<=[.!?])\s+", text)


def main() -> None:
    lines = ["# 论文实测土壤性质候选句", ""]
    for path in sorted(LIT.glob("*.xml")):
        project = path.stem
        xml = path.read_text(encoding="utf-8", errors="replace")
        found: dict[str, list[str]] = {key: [] for key in PATTERNS}
        for sentence in sentences(xml):
            low = sentence.lower()
            if len(sentence) > 700:
                continue
            for key, pattern in PATTERNS.items():
                if pattern.search(sentence) and sentence not in found[key]:
                    found[key].append(sentence.strip())
        if not any(found.values()):
            continue
        lines.append(f"## {project}")
        for key, values in found.items():
            if values:
                lines.append(f"### {key}")
                lines.extend(f"- {value}" for value in values[:12])
        lines.append("")
    OUT.write_text("\n".join(lines), encoding="utf-8")
    print(f"written {OUT}")


if __name__ == "__main__":
    main()
