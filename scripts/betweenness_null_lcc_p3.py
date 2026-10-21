#!/usr/bin/env python
"""Analyze LCC-based betweenness/eigenvector against degree-preserving nulls."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
LONG = OUT / "betweenness_null_lcc_long.csv"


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

    proj = (
        df.groupby(["project", "estimator", "feature"], as_index=False)[
            ["btw_null_z", "eig_null_z"]
        ]
        .mean()
    )
    feat = (
        proj.groupby(["estimator", "feature"])
        .agg(
            btw_null_z=("btw_null_z", "mean"),
            eig_null_z=("eig_null_z", "mean"),
            n_projects=("btw_null_z", "count"),
        )
        .reset_index()
    )
    lcc = df.groupby("estimator").agg(
        mean_lcc_frac=("lcc_frac", "mean"),
        mean_lcc_n=("lcc_n", "mean"),
        mean_n_null=("n_null", "mean"),
    )

    records = []
    for estimator, part in feat.groupby("estimator"):
        merged = core.join(part.set_index("feature"), how="left")
        merged["abundance_decile"] = pd.qcut(
            merged["mean_relative_abundance"].rank(method="first"), 10, labels=False
        )
        sub = merged.dropna(subset=["btw_null_z", "min_crop_core_fraction"])
        sub = sub[(sub["n_projects"] >= 10) & (sub["prevalence_all"] >= 0.50)]
        if len(sub) < 20:
            continue
        rho_b, p_b = permutation_p(
            sub["min_crop_core_fraction"].to_numpy(),
            sub["btw_null_z"].to_numpy(),
            sub["abundance_decile"].to_numpy(),
        )
        clean_e = sub.dropna(subset=["eig_null_z"])
        rho_e, p_e = permutation_p(
            clean_e["min_crop_core_fraction"].to_numpy(),
            clean_e["eig_null_z"].to_numpy(),
            clean_e["abundance_decile"].to_numpy(),
        )
        records.append(
            {
                "estimator": estimator,
                "n_features": len(sub),
                "mean_lcc_frac": lcc.loc[estimator, "mean_lcc_frac"],
                "mean_lcc_n": lcc.loc[estimator, "mean_lcc_n"],
                "mean_n_null": lcc.loc[estimator, "mean_n_null"],
                "rho_core_btw_null": rho_b,
                "p_core_btw_null": p_b,
                "rho_core_eig_null": rho_e,
                "p_core_eig_null": p_e,
            }
        )
        print(records[-1], flush=True)

    out = pd.DataFrame(records)
    out.to_csv(OUT / "core_hub_null_lcc_results.csv", index=False, encoding="utf-8-sig")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
