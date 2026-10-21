#!/usr/bin/env python
"""Annotate stable broker taxa with FAPROTAX and phylum, and test enrichment."""

from __future__ import annotations

import csv
import math
from collections import Counter, defaultdict
from pathlib import Path

import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
FAP = Path(r"D:\CodexWork\mic-re\论文1-45项目分析\分析输出\faprotax_group_members.tsv")


def read_faprotax() -> dict[str, list[str]]:
    lines = FAP.read_text(encoding="utf-8", errors="replace").splitlines()
    header_idx = next(i for i, line in enumerate(lines) if line.startswith("record\t"))
    reader = csv.DictReader(lines[header_idx:], delimiter="\t")
    out: dict[str, list[str]] = {}
    for row in reader:
        record = (row.get("record") or "").strip()
        if not record:
            continue
        funcs = [k for k, v in row.items() if k != "record" and str(v).strip() == "1"]
        out[record] = funcs
    return out


def normalize(name: str) -> str:
    name = name.replace("g__", "").replace("f__", "").strip()
    name = name.replace("Candidatus ", "")
    if " sp." in name:
        name = name.split(" sp.")[0]
    if " DSM " in name:
        name = name.split(" DSM ")[0]
    return name


def find_record(feature: str, fap: dict[str, list[str]]) -> str:
    norm = normalize(feature)
    if norm in fap:
        return norm
    starts = [k for k in fap if k.startswith(norm) or norm.startswith(k)]
    if starts:
        return sorted(starts, key=len, reverse=True)[0]
    contains = [k for k in fap if norm in k or k in norm]
    return sorted(contains, key=len, reverse=True)[0] if contains else ""


def fisher_p(a: int, b: int, c: int, d: int) -> float:
    row1 = a + b
    row2 = c + d
    col1 = a + c
    n = row1 + row2
    if n == 0:
        return float("nan")
    lo = max(0, col1 - row2)
    hi = min(row1, col1)
    probs = []
    for x in range(lo, hi + 1):
        probs.append(math.comb(row1, x) * math.comb(row2, col1 - x) / math.comb(n, col1))
    obs = math.comb(row1, a) * math.comb(row2, col1 - a) / math.comb(n, col1)
    return sum(p for p in probs if p <= obs + 1e-15)


def main() -> None:
    brokers = pd.read_csv(OUT / "stable_broker_taxa.csv")
    cand = brokers[brokers["candidate_stable_broker"]].copy()
    fap = read_faprotax()

    rows = []
    for _, r in cand.iterrows():
        record = find_record(r["feature"], fap)
        funcs = fap.get(record, [])
        rows.append(
            {
                "feature": r["feature"],
                "phylum": r["phylum"],
                "stable_broker_score": r["stable_broker_score"],
                "strict_stable_broker": r["strict_stable_broker"],
                "min_crop_core_fraction": r["min_crop_core_fraction"],
                "mean_relative_abundance": r["mean_relative_abundance"],
                "faprotax_record": record,
                "n_functions": len(funcs),
                "functions": "; ".join(funcs),
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "stable_broker_functional_annotation.csv", index=False, encoding="utf-8-sig")

    all_taxa = brokers[brokers["prevalence_all"] >= 0.50].copy()
    phyla = sorted(set(all_taxa["phylum"].dropna()))
    enrich = []
    cand_set = set(cand["feature"])
    for phylum in phyla:
        a = sum(1 for _, r in cand.iterrows() if r["phylum"] == phylum)
        b = len(cand) - a
        c = sum(1 for _, r in all_taxa.iterrows() if r["phylum"] == phylum and r["feature"] not in cand_set)
        d = len(all_taxa) - len(cand) - c
        if a >= 3:
            enrich.append({"phylum": phylum, "n_broker": a, "n_other": len(cand) - a, "n_background": c, "p": fisher_p(a, b, c, d)})
    enrich = pd.DataFrame(enrich).sort_values("p") if enrich else pd.DataFrame()
    if not enrich.empty:
        enrich.to_csv(OUT / "stable_broker_phylum_enrichment.csv", index=False, encoding="utf-8-sig")

    func_counts = Counter()
    for funcs in out["functions"]:
        for f in [x for x in funcs.split("; ") if x]:
            func_counts[f] += 1

    lines = [
        "# Stable broker taxa: functional annotation",
        "",
        f"- Candidate stable brokers: {len(out)}",
        f"- Strict stable brokers: {int(out['strict_stable_broker'].sum())}",
        f"- FAPROTAX-assigned candidates: {int((out['n_functions'] > 0).sum())}/{len(out)}",
        "",
        "## Candidate taxa",
        "",
        "| feature | phylum | core score | abundance | FAPROTAX record | functions |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for _, r in out.iterrows():
        lines.append(
            f"| {r['feature']} | {r['phylum']} | {r['min_crop_core_fraction']:.2f} | "
            f"{r['mean_relative_abundance']:.4f} | {r['faprotax_record'] or '—'} | {r['functions'] or '—'} |"
        )
    lines.extend(["", "## Function counts", "", "| function | n candidates |", "| --- | --- |"])
    for func, n in func_counts.most_common():
        lines.append(f"| {func} | {n} |")
    if not enrich.empty:
        lines.extend(["", "## Phylum enrichment", "", "| phylum | n broker | n background | p |", "| --- | --- | --- | --- |"])
        for _, r in enrich.iterrows():
            lines.append(f"| {r['phylum']} | {r['n_broker']} | {r['n_background']} | {r['p']:.4f} |")
    lines.extend(
        [
            "",
            "## Caveats",
            "",
            "FAPROTAX assigned functions to only a minority of features (271 of 2,024 records). ",
            "Absence of a function is not evidence of absence; many candidate brokers are rare and unassigned. ",
            "These annotations are hypothesis-generating and require metagenomic, culture or experimental validation.",
        ]
    )
    (OUT / "stable_broker_functional_annotation.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out.to_string(index=False))
    print("function counts:", func_counts.most_common())
    if not enrich.empty:
        print(enrich.to_string(index=False))


if __name__ == "__main__":
    main()
