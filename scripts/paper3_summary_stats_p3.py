#!/usr/bin/env python
"""Compact audit statistics used in the revised manuscript."""

from pathlib import Path

import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re")
OUT = ROOT / "论文3-core_hub" / "分析输出"


def spearman(a, b) -> float:
    return float(a.rank().corr(b.rank(), method="pearson"))


def main() -> None:
    core = pd.read_csv(OUT / "core_prevalence.csv")
    net = pd.read_csv(OUT / "net_centrality_all.csv")
    main_net = net[net["setting"] == "main"]
    long = pd.read_csv(OUT / "core_estimator_interaction_long.csv")
    stable_features = long["feature"].drop_duplicates()
    stable_core = core[core["feature"].isin(stable_features)]

    scope = pd.DataFrame(
        [
            {
                "n_projects_centrality": main_net["project"].nunique(),
                "n_pair_networks": main_net[["cluster", "rep"]].drop_duplicates().shape[0],
                "n_single_networks": main_net[["cluster", "rep", "side"]]
                .drop_duplicates()
                .shape[0],
                "n_pair_clusters": main_net["cluster"].nunique(),
                "n_estimators": main_net["estimator"].nunique(),
            }
        ]
    )
    scope.to_csv(OUT / "analysis_scope_counts.csv", index=False, encoding="utf-8-sig")

    participation = (
        long.groupby("estimator")["n_projects"]
        .agg(
            n_features="size",
            median_projects="median",
            min_projects="min",
            max_projects="max",
        )
        .reset_index()
    )
    participation.to_csv(
        OUT / "feature_network_participation.csv", index=False, encoding="utf-8-sig"
    )

    correlations = pd.DataFrame(
        [
            {
                "comparison": "all features: core score vs prevalence_all",
                "rho": spearman(core["min_crop_core_fraction"], core["prevalence_all"]),
            },
            {
                "comparison": "all features: core score vs mean relative abundance",
                "rho": spearman(
                    core["min_crop_core_fraction"], core["mean_relative_abundance"]
                ),
            },
            {
                "comparison": "all features: prevalence_all vs mean relative abundance",
                "rho": spearman(core["prevalence_all"], core["mean_relative_abundance"]),
            },
            {
                "comparison": "analyzed features: core score vs prevalence_all",
                "rho": spearman(
                    stable_core["min_crop_core_fraction"], stable_core["prevalence_all"]
                ),
            },
            {
                "comparison": "analyzed features: core score vs mean relative abundance",
                "rho": spearman(
                    stable_core["min_crop_core_fraction"],
                    stable_core["mean_relative_abundance"],
                ),
            },
            {
                "comparison": "analyzed features: prevalence_all vs mean relative abundance",
                "rho": spearman(
                    stable_core["prevalence_all"], stable_core["mean_relative_abundance"]
                ),
            },
        ]
    )
    correlations.to_csv(
        OUT / "core_confounding_correlations.csv", index=False, encoding="utf-8-sig"
    )

    print(scope.to_string(index=False))
    print(participation.to_string(index=False))
    print(correlations.to_string(index=False))


if __name__ == "__main__":
    main()
