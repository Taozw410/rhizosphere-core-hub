#!/usr/bin/env python
"""Merge Paper 3 section drafts into one working manuscript."""

from __future__ import annotations

from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re") / "论文3-core_hub" / "稿件"
SECTIONS = [
    "01_abstract_draft.md",
    "02_introduction_draft.md",
    "03_results_draft.md",
    "04_discussion_draft.md",
    "05_methods_draft.md",
    "06_figure_captions_draft.md",
]


def main() -> None:
    parts = []
    for filename in SECTIONS:
        parts.append((ROOT / filename).read_text(encoding="utf-8").strip())
    refs = (ROOT / "refs" / "refs_p3.md").read_text(encoding="utf-8").strip()
    refs = refs.replace("# Paper 3 reference base (verified in paper 2)", "# References")
    parts.append(refs)
    output = "\n\n\n".join(parts) + "\n"
    path = ROOT / "00_manuscript_draft.md"
    path.write_text(output, encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
