#!/usr/bin/env python
"""Analyze alternative null models for core-hub and core vs non-core comparisons."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
LONG = OUT / "alternative_null_long.csv"


def spearman(a, b) -> float:
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def permutation_p(core_values, hub_values, bins, n_perm=1000, seed=20261020):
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
    core = pd.read_csv(OUT / "core_prevalence.csv")[
        ["feature", "min_crop_core_fraction", "prevalence_all", "mean_relative_abundance"]
    ]
    agg = (
        df.groupby(["null_type", "estimator", "feature"])
        .agg(
            btw_null_z=("btw_null_z", "mean"),
            eig_null_z=("eig_null_z", "mean"),
            n_projects=("project", "nunique"),
        )
        .reset_index()
        .merge(core, on="feature", how="inner")
    )
    agg = agg[agg["prevalence_all"] >= 0.50]
    agg["abundance_decile"] = pd.qcut(
        agg["mean_relative_abundance"].rank(method="first"), 10, labels=False
    )

    rows = []
    for (nt, est), part in agg.groupby(["null_type", "estimator"]):
        part = part[part["n_projects"] >= 10]
        if len(part) < 20:
            continue
        rho_b, p_b = permutation_p(
            part["min_crop_core_fraction"].to_numpy(),
            part["btw_null_z"].to_numpy(),
            part["abundance_decile"].to_numpy(),
        )
        rho_e, p_e = permutation_p(
            part["min_crop_core_fraction"].to_numpy(),
            part["eig_null_z"].to_numpy(),
            part["abundance_decile"].to_numpy(),
        )
        c = part[part["min_crop_core_fraction"] >= 0.40]
        n = part[part["min_crop_core_fraction"] < 0.40]
        rows.append(
            {
                "null_type": nt,
                "estimator": est,
                "n_features": len(part),
                "rho_core_btw": rho_b,
                "p_core_btw": p_b,
                "rho_core_eig": rho_e,
                "p_core_eig": p_e,
                "core_btw_mean": c["btw_null_z"].mean(),
                "noncore_btw_mean": n["btw_null_z"].mean(),
                "core_eig_mean": c["eig_null_z"].mean(),
                "noncore_eig_mean": n["eig_null_z"].mean(),
            }
        )
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "alternative_null_results.csv", index=False, encoding="utf-8-sig")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
