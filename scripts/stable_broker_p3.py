#!/usr/bin/env python
"""Define stable broker taxa across settings and estimators."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def main() -> None:
    null = pd.read_csv(OUT / "betweenness_null_lcc_all.csv")
    # Average across networks within each setting x estimator x feature
    combo = (
        null.groupby(["setting", "estimator", "feature"])["btw_null_z"]
        .agg(["mean", "count"])
        .reset_index()
        .rename(columns={"mean": "btw_null_z", "count": "n_networks"})
    )
    combo = combo[combo["n_networks"] >= 5].copy()
    combo["rank_pct"] = combo.groupby(["setting", "estimator"])["btw_null_z"].rank(pct=True)
    combo["top20"] = (combo["rank_pct"] >= 0.80).astype(int)

    agg = (
        combo.groupby("feature")
        .agg(
            n_combos=("rank_pct", "count"),
            mean_rank_pct=("rank_pct", "mean"),
            sd_rank_pct=("rank_pct", "std"),
            min_rank_pct=("rank_pct", "min"),
            frac_top20=("top20", "mean"),
            mean_btw_null_z=("btw_null_z", "mean"),
            sd_btw_null_z=("btw_null_z", "std"),
        )
        .reset_index()
    )
    agg["stable_broker_score"] = agg["mean_rank_pct"] * (1 - agg["sd_rank_pct"].fillna(0))
    agg["strict_stable_broker"] = (
        (agg["n_combos"] >= 16)
        & (agg["mean_rank_pct"] >= 0.80)
        & (agg["min_rank_pct"] >= 0.50)
        & (agg["frac_top20"] >= 0.50)
    )
    agg["candidate_stable_broker"] = (
        (agg["n_combos"] >= 12)
        & (agg["mean_rank_pct"] >= 0.75)
        & (agg["frac_top20"] >= 0.50)
    )

    core = pd.read_csv(OUT / "core_prevalence.csv")[
        ["feature", "min_crop_core_fraction", "prevalence_all", "mean_relative_abundance"]
    ]
    fmap = pd.read_csv(Path(r"D:\CodexWork\mic-re\out_analysis\feature_map.csv"))[["feature", "level"]]
    phy = pd.read_csv(Path(r"D:\CodexWork\mic-re\out_analysis\feature_phylum.csv"))[["feature", "phylum"]].drop_duplicates("feature")
    out = agg.merge(core, on="feature", how="left").merge(fmap, on="feature", how="left").merge(phy, on="feature", how="left")
    out = out.sort_values("stable_broker_score", ascending=False)
    out.to_csv(OUT / "stable_broker_taxa.csv", index=False, encoding="utf-8-sig")

    cols = [
        "feature", "level", "phylum", "strict_stable_broker", "candidate_stable_broker", "stable_broker_score",
        "mean_rank_pct", "min_rank_pct", "frac_top20", "n_combos",
        "mean_btw_null_z", "min_crop_core_fraction", "mean_relative_abundance",
    ]
    print(out[cols].head(30).to_string(index=False))
    print("strict stable brokers:", int(out["strict_stable_broker"].sum()))
    print("candidate stable brokers:", int(out["candidate_stable_broker"].sum()))


if __name__ == "__main__":
    main()
