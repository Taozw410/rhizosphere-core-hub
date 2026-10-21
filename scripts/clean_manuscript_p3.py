#!/usr/bin/env python
"""Create a clean manuscript draft and a pre-submission hygiene report."""

from __future__ import annotations

import re
from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
SRC = ROOT / "稿件" / "00_manuscript_draft.md"
DST = ROOT / "稿件" / "00_manuscript_clean.md"
AUDIT = ROOT / "稿件" / "_audit" / "hygiene_precheck.md"


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    lines = text.splitlines()
    lines = [
        line
        for line in lines
        if "All numbers are taken from" not in line
    ]
    text = "\n".join(lines)
    text = text.replace("`", "")

    DST.write_text(text, encoding="utf-8")
    AUDIT.parent.mkdir(parents=True, exist_ok=True)

    checks = {
        "Chinese characters": len(re.findall(r"[\u4e00-\u9fff]", text)),
        "Backticks": text.count("`"),
        "Internal paths": len(re.findall(r"分析输出/|稿件/|scripts/|AGENTS|进度记录", text)),
        "Placeholders": len(re.findall(r"TODO|TBD|XXX|AUTHOR_INPUT_NEEDED|to be completed", text, re.I)),
        "Lines": len(text.splitlines()),
        "Words": len(text.split()),
    }
    lines = ["# Manuscript hygiene precheck", ""]
    for key, value in checks.items():
        lines.append(f"- {key}: {value}")
    lines.extend(
        [
            "",
            "The clean draft removes the internal number-source note and Markdown backticks. ",
            "It is not a submission file yet: author information, journal formatting, figures ",
            "and Data/code availability still need to be added.",
        ]
    )
    AUDIT.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
