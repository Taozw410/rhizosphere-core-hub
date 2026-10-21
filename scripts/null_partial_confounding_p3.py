#!/usr/bin/env python
"""Partial associations for betweenness and eigenvector null-z outcomes."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re")
PAPER = ROOT / "论文3-core_hub"
OUT = PAPER / "分析输出"
SEED = 20261021
N_PERM = 4999


def rank(a) -> np.ndarray:
    return pd.Series(np.asarray(a, dtype=float)).rank(method="average").to_numpy()


def residualize(y: np.ndarray, x: np.ndarray) -> np.ndarray:
    design = np.column_stack([np.ones(len(y)), x])
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    return y - design @ beta


def partial_rho(x, y, covariates):
    rx = rank(x)
    ry = rank(y)
    cov = np.column_stack([rank(c) for c in covariates])
    ex = residualize(rx, cov)
    ey = residualize(ry, cov)
    return float(np.corrcoef(ex, ey)[0, 1]), ex, ey


def main() -> None:
    rng = np.random.default_rng(SEED)
    null = pd.read_csv(OUT / "betweenness_null_lcc_all.csv")
    core = pd.read_csv(OUT / "core_prevalence.csv").set_index("feature")

    project_feature = (
        null.groupby(["setting", "estimator", "project", "feature"], as_index=False)[
            ["btw_null_z", "eig_null_z"]
        ]
        .mean()
    )
    feature = (
        project_feature.groupby(["setting", "estimator", "feature"])
        .agg(
            btw_null_z=("btw_null_z", "mean"),
            eig_null_z=("eig_null_z", "mean"),
            n_projects=("btw_null_z", "count"),
        )
        .reset_index()
    )

    rows = []
    for (setting, estimator), part in feature.groupby(["setting", "estimator"]):
        merged = part.merge(
            core[
                [
                    "min_crop_core_fraction",
                    "prevalence_all",
                    "mean_relative_abundance",
                ]
            ].reset_index(),
            on="feature",
            how="inner",
        )
        merged = merged[
            (merged["n_projects"] >= 10) & (merged["prevalence_all"] >= 0.50)
        ]
        for metric, col in [
            ("betweenness", "btw_null_z"),
            ("eigenvector", "eig_null_z"),
        ]:
            clean = merged.dropna(
                subset=[
                    col,
                    "min_crop_core_fraction",
                    "prevalence_all",
                    "mean_relative_abundance",
                ]
            )
            if len(clean) < 20:
                continue
            rho, ex, ey = partial_rho(
                clean["min_crop_core_fraction"],
                clean[col],
                [
                    clean["prevalence_all"].to_numpy(),
                    clean["mean_relative_abundance"].to_numpy(),
                ],
            )
            count = 0
            for _ in range(N_PERM):
                null_rho = float(np.corrcoef(rng.permutation(ex), ey)[0, 1])
                count += abs(null_rho) >= abs(rho)
            rows.append(
                {
                    "setting": setting,
                    "estimator": estimator,
                    "metric": metric,
                    "n_features": len(clean),
                    "partial_rho": rho,
                    "p_freedman_lane": (count + 1) / (N_PERM + 1),
                }
            )

    out = pd.DataFrame(rows)
    out.to_csv(
        OUT / "null_partial_confounding.csv", index=False, encoding="utf-8-sig"
    )

    main = out[out["setting"] == "main"].copy()
    lines = [
        "# Null-z associations after controlling prevalence and abundance",
        "",
        "Rank-residual partial Spearman associations with Freedman-Lane permutation p values.",
        "",
        "| Setting | Estimator | Metric | Features | Partial rho | p |",
        "| --- | --- | --- | ---: | ---: | ---: |",
    ]
    for _, row in out.iterrows():
        lines.append(
            f"| {row.setting} | {row.estimator} | {row.metric} | "
            f"{int(row.n_features)} | {row.partial_rho:.3f} | {row.p_freedman_lane:.4f} |"
        )
    (OUT / "null_partial_confounding.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
