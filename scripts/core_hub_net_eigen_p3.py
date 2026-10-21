#!/usr/bin/env python
"""Core-hub relationship using eigenvector centrality across estimators/settings."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
LONG = OUT / "net_centrality_all.csv"


def spearman(a, b) -> float:
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def permutation_p(core_values, hub_values, bins, n_perm=1000, seed=20261019):
    rng = np.random.default_rng(seed)
    obs = spearman(core_values, hub_values)
    perm = []
    for _ in range(n_perm):
        shuffled = core_values.copy()
        for b in np.unique(bins):
            idx = np.where(bins == b)[0]
            shuffled[idx] = rng.permutation(shuffled[idx])
        perm.append(spearman(shuffled, hub_values))
    return obs, float((np.abs(perm) >= abs(obs)).mean())


def main() -> None:
    df = pd.read_csv(LONG)
    core = pd.read_csv(OUT / "core_prevalence.csv").set_index("feature")
    df = df.dropna(subset=["eigen_z"])

    proj = (
        df.groupby(["setting", "estimator", "project", "feature"], as_index=False)["eigen_z"].mean()
    )
    feat = (
        proj.groupby(["setting", "estimator", "feature"])["eigen_z"]
        .agg(["mean", "count"])
        .reset_index()
        .rename(columns={"mean": "mean_hub_z", "count": "n_projects"})
    )

    records = []
    for (setting, estimator), part in feat.groupby(["setting", "estimator"]):
        merged = core.join(part.set_index("feature")[["mean_hub_z", "n_projects"]], how="left")
        merged["abundance_decile"] = pd.qcut(
            merged["mean_relative_abundance"].rank(method="first"), 10, labels=False
        )
        sub = merged.dropna(subset=["mean_hub_z", "min_crop_core_fraction"])
        sub = sub[(sub["n_projects"] >= 10) & (sub["prevalence_all"] >= 0.50)]
        if len(sub) < 20:
            continue
        rho, p = permutation_p(
            sub["min_crop_core_fraction"].to_numpy(),
            sub["mean_hub_z"].to_numpy(),
            sub["abundance_decile"].to_numpy(),
        )
        records.append(
            {
                "setting": setting,
                "estimator": estimator,
                "n_features": len(sub),
                "rho": rho,
                "p": p,
                "centrality": "eigenvector",
            }
        )

    out = pd.DataFrame(records)
    out.to_csv(OUT / "core_hub_net_eigen.csv", index=False, encoding="utf-8-sig")
    pivot = out.pivot(index="estimator", columns="setting", values="rho").round(3)
    pivot.to_csv(OUT / "core_hub_net_eigen_pivot.csv", encoding="utf-8-sig")
    print(pivot.to_string())


if __name__ == "__main__":
    main()
