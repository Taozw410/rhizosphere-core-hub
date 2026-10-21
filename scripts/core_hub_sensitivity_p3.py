#!/usr/bin/env python
"""Sensitivity grid for the first-pass core-hub relationship."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
MATRIX = Path(r"D:\CodexWork\mic-re\out_analysis\feature_matrix.csv")

META = [
    "project",
    "base",
    "crop",
    "sample",
    "all_reads",
    "bacteria_reads",
    "organelle_reads",
    "genus_reads",
    "family_reads",
    "unassigned_reads",
    "n_asv",
]


def spearman(a, b) -> float:
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def build_hub(df: pd.DataFrame, features: list[str], within_prev: float, edge_fraction: float):
    z_by_project = {}
    for project, sub in df.groupby("project"):
        counts = sub[features].fillna(0)
        keep = (counts > 0).mean(axis=0) >= within_prev
        x = counts.loc[:, keep].to_numpy(dtype=float)
        if x.shape[1] < 10 or x.shape[0] < 10:
            continue
        clr = np.log(x + 0.5)
        clr = clr - clr.mean(axis=1, keepdims=True)
        ranks = pd.DataFrame(clr).rank(axis=0).to_numpy()
        corr = np.corrcoef(ranks, rowvar=False)
        np.fill_diagonal(corr, np.nan)
        abs_corr = np.abs(corr)
        finite = abs_corr[np.isfinite(abs_corr)]
        if finite.size == 0:
            continue
        threshold = np.quantile(finite, 1 - edge_fraction)
        degree = (abs_corr >= threshold).sum(axis=0).astype(float)
        sd = degree.std(ddof=0)
        if sd == 0:
            continue
        z_by_project[project] = pd.Series((degree - degree.mean()) / sd, index=counts.columns[keep])
    z_df = pd.DataFrame(z_by_project).T
    return z_df.mean(axis=0), z_df.notna().sum(axis=0)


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
    df = pd.read_csv(MATRIX)
    features = [c for c in df.columns if c not in META]
    core = pd.read_csv(OUT / "core_prevalence.csv").set_index("feature")

    records = []
    for within_prev in [0.30, 0.50, 0.70]:
        for edge_fraction in [0.05, 0.10, 0.20]:
            mean_z, n_net = build_hub(df, features, within_prev, edge_fraction)
            merged = core.join(
                pd.DataFrame({"mean_hub_z": mean_z, "n_projects_network": n_net}),
                how="left",
            )
            merged["abundance_decile"] = pd.qcut(
                merged["mean_relative_abundance"].rank(method="first"), 10, labels=False
            )
            sub = merged.dropna(subset=["mean_hub_z", "min_crop_core_fraction"])
            sub = sub[(sub["n_projects_network"] >= 20) & (sub["prevalence_all"] >= 0.50)]
            if len(sub) < 20:
                continue
            rho, p = permutation_p(
                sub["min_crop_core_fraction"].to_numpy(),
                sub["mean_hub_z"].to_numpy(),
                sub["abundance_decile"].to_numpy(),
            )
            records.append(
                {
                    "within_prevalence": within_prev,
                    "edge_fraction": edge_fraction,
                    "n_features": len(sub),
                    "rho": rho,
                    "p": p,
                    "n_networks": int((n_net > 0).sum()),
                }
            )
            print(records[-1], flush=True)

    out = pd.DataFrame(records)
    out.to_csv(OUT / "core_hub_sensitivity.csv", index=False, encoding="utf-8-sig")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
