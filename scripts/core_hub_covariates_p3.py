#!/usr/bin/env python
"""Test whether system type, depth and primer region modify the core-hub relationship."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
DATA = ROOT / "数据"


def spearman(a, b) -> float:
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def fisher_z(rho: float) -> float:
    rho = max(-0.999, min(0.999, rho))
    return math.atanh(rho)


def normal_p(t: float) -> float:
    return 2 * (1 - 0.5 * (1 + math.erf(abs(t) / math.sqrt(2))))


def wls(X: np.ndarray, y: np.ndarray, w: np.ndarray):
    W = np.diag(w)
    xtwx = X.T @ W @ X
    beta = np.linalg.solve(xtwx, X.T @ W @ y)
    resid = y - X @ beta
    dof = len(y) - X.shape[1]
    sigma2 = float((w * resid**2).sum() / dof)
    cov = sigma2 * np.linalg.inv(xtwx)
    se = np.sqrt(np.diag(cov))
    t = beta / se
    p = np.array([normal_p(v) for v in t])
    ybar = np.average(y, weights=w)
    r2 = 1 - float((w * resid**2).sum() / (w * (y - ybar) ** 2).sum())
    return beta, se, t, p, r2


def pooled_rho(sub: pd.DataFrame) -> tuple[float, int]:
    if sub.empty:
        return float("nan"), 0
    w = sub["n_features"].to_numpy() - 3
    z = sub["fisher_z"].to_numpy()
    pooled = float(np.average(z, weights=w))
    return math.tanh(pooled), len(sub)


def main() -> None:
    design = pd.read_csv(DATA / "45_project_design_covariates.csv")
    core = pd.read_csv(OUT / "core_prevalence.csv").set_index("feature")
    net = pd.read_csv(OUT / "net_centrality_all.csv")
    net = net[net["setting"] == "main"]

    per_project = []
    for (project, estimator), part in net.groupby(["project", "estimator"]):
        proj_part = part.groupby("feature", as_index=False)[["z", "eigen_z"]].mean()
        merged = proj_part.merge(
            core[["min_crop_core_fraction"]].reset_index(), on="feature", how="inner"
        )
        merged = merged.dropna(subset=["min_crop_core_fraction"])
        if len(merged) < 20:
            continue
        for metric in ["z", "eigen_z"]:
            clean = merged.dropna(subset=[metric])
            if len(clean) < 20:
                continue
            rho = spearman(clean["min_crop_core_fraction"], clean[metric])
            per_project.append(
                {
                    "project": project,
                    "estimator": estimator,
                    "metric": "degree" if metric == "z" else "eigenvector",
                    "n_features": len(clean),
                    "rho": rho,
                    "fisher_z": fisher_z(rho),
                }
            )
    per_project = pd.DataFrame(per_project)
    per_project = per_project.merge(design, on="project", how="left")
    per_project.to_csv(OUT / "core_hub_per_project.csv", index=False, encoding="utf-8-sig")

    regression_rows = []
    for (estimator, metric), part in per_project.groupby(["estimator", "metric"]):
        sub = part[
            part["system_group"].isin(["field", "controlled"])
            & part["region"].isin(["V4", "V3-V4"])
            & part["depth_z"].notna()
        ].copy()
        if len(sub) < 15:
            continue
        nf = sub["n_features"].astype(float)
        nf_z = (nf - nf.mean()) / nf.std(ddof=0)
        X = np.column_stack(
            [
                np.ones(len(sub)),
                (sub["system_group"] == "controlled").astype(float),
                sub["depth_z"].astype(float),
                (sub["region"] == "V3-V4").astype(float),
                nf_z.astype(float),
            ]
        )
        y = sub["fisher_z"].to_numpy()
        w = (sub["n_features"].to_numpy() - 3).astype(float)
        beta, se, t, p, r2 = wls(X, y, w)
        for term, b, s, tv, pv in zip(
            ["intercept", "system_controlled", "depth_z", "region_V3V4", "n_features_z"],
            beta,
            se,
            t,
            p,
        ):
            regression_rows.append(
                {
                    "estimator": estimator,
                    "metric": metric,
                    "term": term,
                    "beta": b,
                    "se": s,
                    "t": tv,
                    "p": pv,
                    "n_projects": len(sub),
                    "r2": r2,
                }
            )

    reg = pd.DataFrame(regression_rows)
    reg.to_csv(OUT / "core_hub_covariate_regression.csv", index=False, encoding="utf-8-sig")

    strata = []
    for (estimator, metric), part in per_project.groupby(["estimator", "metric"]):
        for label, mask in [
            ("field", part["system_group"] == "field"),
            ("controlled", part["system_group"] == "controlled"),
            ("V4", part["region"] == "V4"),
            ("V3-V4", part["region"] == "V3-V4"),
        ]:
            rho, n = pooled_rho(part[mask])
            strata.append(
                {
                    "estimator": estimator,
                    "metric": metric,
                    "stratum": label,
                    "n_projects": n,
                    "pooled_rho": rho,
                }
            )
        median_depth = part["depth_z"].median()
        for label, mask in [
            ("depth_high", part["depth_z"] >= median_depth),
            ("depth_low", part["depth_z"] < median_depth),
        ]:
            rho, n = pooled_rho(part[mask])
            strata.append(
                {
                    "estimator": estimator,
                    "metric": metric,
                    "stratum": label,
                    "n_projects": n,
                    "pooled_rho": rho,
                }
            )
    strata = pd.DataFrame(strata)
    strata.to_csv(OUT / "core_hub_covariate_strata.csv", index=False, encoding="utf-8-sig")

    print(reg.to_string(index=False))
    print(strata.to_string(index=False))


if __name__ == "__main__":
    main()
