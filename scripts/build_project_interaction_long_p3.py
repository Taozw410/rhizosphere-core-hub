#!/usr/bin/env python
"""Build project-level long table for hierarchical interaction model."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def main() -> None:
    net = pd.read_csv(OUT / "net_centrality_all.csv")
    net = net[net["setting"] == "main"]
    df = (
        net.groupby(["project", "estimator", "feature"])
        .agg(z=("z", "mean"), eigen_z=("eigen_z", "mean"))
        .reset_index()
    )
    core = pd.read_csv(OUT / "core_prevalence.csv")[
        ["feature", "min_crop_core_fraction", "prevalence_all", "mean_relative_abundance"]
    ]
    df = df.merge(core, on="feature", how="inner")
    df = df[df["prevalence_all"] >= 0.50].copy()
    # only features observed in at least 10 projects for that estimator
    counts = df.groupby(["estimator", "feature"])["project"].nunique()
    keep = counts[counts >= 10].reset_index()[["estimator", "feature"]]
    df = df.merge(keep, on=["estimator", "feature"], how="inner")
    df["core_score"] = df["min_crop_core_fraction"]
    df["abundance_z"] = (
        df["mean_relative_abundance"] - df["mean_relative_abundance"].mean()
    ) / df["mean_relative_abundance"].std(ddof=0)
    df.to_csv(OUT / "project_level_interaction_long.csv", index=False, encoding="utf-8-sig")
    print(df.shape, df.groupby("estimator")["feature"].nunique())


if __name__ == "__main__":
    main()
