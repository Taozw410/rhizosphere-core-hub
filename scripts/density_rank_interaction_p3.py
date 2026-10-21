#!/usr/bin/env python
"""Network density summary and rank-based core x estimator interaction input."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def main() -> None:
    net = pd.read_csv(OUT / "net_centrality_all.csv")
    net = net[net["setting"] == "main"].copy()

    # density per network = mean degree / (n_nodes - 1)
    network = (
        net.groupby(["setting", "estimator", "project", "cluster", "rep", "side"])
        .agg(n_nodes=("n_nodes", "first"), mean_degree=("degree", "mean"))
        .reset_index()
    )
    network["density"] = network["mean_degree"] / (network["n_nodes"] - 1)
    density_summary = (
        network.groupby(["setting", "estimator"])["density"]
        .agg(["mean", "std", "min", "max", "count"])
        .reset_index()
    )
    density_summary.to_csv(OUT / "network_density_summary.csv", index=False, encoding="utf-8-sig")

    # feature x estimator table, rank-based outcome
    feat = (
        net.groupby(["setting", "estimator", "feature"])
        .agg(
            z=("z", "mean"),
            eigen_z=("eigen_z", "mean"),
            n_projects=("project", "nunique"),
        )
        .reset_index()
    )
    feat["rank_z"] = feat.groupby(["setting", "estimator"])["z"].rank(pct=True)
    feat["rank_eigen"] = feat.groupby(["setting", "estimator"])["eigen_z"].rank(pct=True)

    core = pd.read_csv(OUT / "core_prevalence.csv")[
        ["feature", "min_crop_core_fraction", "prevalence_all", "mean_relative_abundance"]
    ]
    df = feat.merge(core, on="feature", how="inner")
    df = df[df["prevalence_all"] >= 0.50].copy()
    df["abundance_z"] = (
        df["mean_relative_abundance"] - df["mean_relative_abundance"].mean()
    ) / df["mean_relative_abundance"].std(ddof=0)
    df["n_projects_z"] = (df["n_projects"] - df["n_projects"].mean()) / df["n_projects"].std(ddof=0)
    df.to_csv(OUT / "core_estimator_rank_long.csv", index=False, encoding="utf-8-sig")
    print(density_summary.to_string(index=False))
    print(df.shape, df.groupby("estimator")["feature"].nunique())


if __name__ == "__main__":
    main()
