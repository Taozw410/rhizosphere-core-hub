#!/usr/bin/env python
"""Threshold sensitivity and Jaccard overlap for stable brokers."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def jaccard(a: set[str], b: set[str]) -> float:
    return len(a & b) / len(a | b) if (a | b) else float("nan")


def main() -> None:
    df = pd.read_csv(OUT / "stable_broker_taxa.csv")
    main_set = set(
        df[
            (df["n_combos"] >= 12)
            & (df["mean_rank_pct"] >= 0.75)
            & (df["frac_top20"] >= 0.50)
        ]["feature"]
    )

    rows = []
    for n_combos in [8, 10, 12, 16, 20]:
        for mean_rank in [0.65, 0.70, 0.75, 0.80]:
            for frac_top20 in [0.40, 0.50, 0.60]:
                subset = df[
                    (df["n_combos"] >= n_combos)
                    & (df["mean_rank_pct"] >= mean_rank)
                    & (df["frac_top20"] >= frac_top20)
                ]
                features = set(subset["feature"])
                rows.append(
                    {
                        "n_combos_min": n_combos,
                        "mean_rank_min": mean_rank,
                        "frac_top20_min": frac_top20,
                        "n_candidates": len(features),
                        "overlap_with_main": len(features & main_set),
                        "jaccard_with_main": jaccard(features, main_set),
                    }
                )
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "stable_broker_threshold_grid.csv", index=False, encoding="utf-8-sig")
    print(out.sort_values("jaccard_with_main", ascending=False).head(20).to_string(index=False))


if __name__ == "__main__":
    main()
