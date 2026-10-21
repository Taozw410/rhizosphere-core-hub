#!/usr/bin/env python
"""Held-out crop validation of training core score against validation broker rank."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
MATRIX = Path(r"D:\CodexWork\mic-re\out_analysis\feature_matrix.csv")

META = [
    "project", "base", "crop", "sample", "all_reads", "bacteria_reads",
    "organelle_reads", "genus_reads", "family_reads", "unassigned_reads", "n_asv",
]


def spearman(a, b) -> float:
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def permutation_p(core_values, broker_values, bins, n_perm=1000, seed=20261020):
    rng = np.random.default_rng(seed)
    obs = spearman(core_values, broker_values)
    perm = []
    for _ in range(n_perm):
        shuffled = core_values.copy()
        for b in np.unique(bins):
            idx = np.where(bins == b)[0]
            shuffled[idx] = rng.permutation(shuffled[idx])
        perm.append(spearman(shuffled, broker_values))
    return obs, float((np.abs(perm) >= abs(obs)).mean())


def main() -> None:
    df = pd.read_csv(MATRIX)
    features = [c for c in df.columns if c not in META]
    project_crop = df.groupby("project")["crop"].first()

    # project-level within-project prevalence and core status
    prev = (df[features].fillna(0) > 0).groupby(df["project"]).mean()
    core_project = prev >= 0.70

    # validation broker score from betweenness null z, main setting
    null = pd.read_csv(OUT / "betweenness_null_lcc_all.csv")
    null = null[
        (null["setting"] == "main")
        & (null["crop"].isin(["maize", "rice", "wheat"]))
    ]
    broker = (
        null.groupby(["crop", "estimator", "feature"])["btw_null_z"]
        .mean()
        .reset_index()
    )
    broker["rank_pct"] = broker.groupby(["crop", "estimator"])["btw_null_z"].rank(pct=True)
    broker = broker.groupby(["crop", "feature"])["rank_pct"].mean().reset_index()

    prevalence = pd.read_csv(OUT / "core_prevalence.csv")[["feature", "prevalence_all", "mean_relative_abundance"]]

    rows = []
    for heldout in ["maize", "rice", "wheat"]:
        train_crops = [c for c in ["maize", "rice", "wheat"] if c != heldout]
        train_projects = project_crop[project_crop.isin(train_crops)].index
        crop_core = {}
        for crop in train_crops:
            projects = project_crop[project_crop == crop].index
            crop_core[crop] = core_project.loc[projects].mean(axis=0)
        train_core = pd.concat(crop_core, axis=1).min(axis=1).rename("train_core_score")
        val = broker[broker["crop"] == heldout][["feature", "rank_pct"]].rename(columns={"rank_pct": "validation_broker"})
        merged = pd.concat([train_core, prevalence.set_index("feature")], axis=1, join="inner")
        merged.index.name = "feature"
        merged = merged.reset_index()
        merged = merged.merge(val, on="feature", how="inner").dropna()
        merged = merged[merged["prevalence_all"] >= 0.50]
        merged["abundance_decile"] = pd.qcut(
            merged["mean_relative_abundance"].rank(method="first"), 10, labels=False
        )
        rho, p = permutation_p(
            merged["train_core_score"].to_numpy(),
            merged["validation_broker"].to_numpy(),
            merged["abundance_decile"].to_numpy(),
        )
        rows.append(
            {
                "heldout_crop": heldout,
                "training_crops": "+".join(train_crops),
                "n_features": len(merged),
                "rho": rho,
                "p": p,
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "heldout_crop_validation.csv", index=False, encoding="utf-8-sig")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
