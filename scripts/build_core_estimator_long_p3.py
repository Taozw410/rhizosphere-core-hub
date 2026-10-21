#!/usr/bin/env python
"""Build the feature x estimator long table for the interaction model."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def main() -> None:
    net = pd.read_csv(OUT / "net_centrality_all.csv")
    net = net[net["setting"] == "main"]
    agg = (
        net.groupby(["estimator", "feature"])
        .agg(
            degree_z=("z", "mean"),
            eigen_z=("eigen_z", "mean"),
            n_projects=("project", "nunique"),
        )
        .reset_index()
    )
    core = pd.read_csv(OUT / "core_prevalence.csv")[
        ["feature", "min_crop_core_fraction", "prevalence_all", "mean_relative_abundance"]
    ]
    df = agg.merge(core, on="feature", how="inner")
    df = df[df["n_projects"] >= 10]
    df = df[df["prevalence_all"] >= 0.50].copy()
    df["abundance_z"] = (
        df["mean_relative_abundance"] - df["mean_relative_abundance"].mean()
    ) / df["mean_relative_abundance"].std(ddof=0)
    df["n_projects_z"] = (df["n_projects"] - df["n_projects"].mean()) / df["n_projects"].std(ddof=0)
    df.to_csv(OUT / "core_estimator_interaction_long.csv", index=False, encoding="utf-8-sig")
    print(df.shape)
    print(df.groupby("estimator")["feature"].nunique())


if __name__ == "__main__":
    main()
