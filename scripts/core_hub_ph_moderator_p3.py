#!/usr/bin/env python
"""Exploratory pH moderator analysis for the core-hub relationship."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
DATA = ROOT / "数据"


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
    return math.tanh(float(np.average(z, weights=w))), len(sub)


def main() -> None:
    per_project = pd.read_csv(OUT / "core_hub_per_project.csv")
    ph = pd.read_csv(DATA / "45_project_covariates_ph.csv")

    ph_cols = ph[
        [
            "project",
            "ph_analysis",
            "ph_analysis_source",
            "ph_measured",
            "ph_soilgrids_nearest",
        ]
    ]
    df = per_project.merge(ph_cols, on="project", how="left")
    df["ph_analysis"] = pd.to_numeric(df["ph_analysis"], errors="coerce")
    df = df.dropna(subset=["ph_analysis"])
    df["ph_z"] = (df["ph_analysis"] - df["ph_analysis"].mean()) / df["ph_analysis"].std(ddof=0)

    records = []
    for (estimator, metric), part in df.groupby(["estimator", "metric"]):
        sub = part[
            part["system_group"].isin(["field", "controlled"])
            & part["region"].isin(["V4", "V3-V4"])
            & part["depth_z"].notna()
        ].copy()
        if len(sub) < 15:
            continue
        nf = sub["n_features"].astype(float)
        nf_z = (nf - nf.mean()) / nf.std(ddof=0)
        y = sub["fisher_z"].to_numpy()
        w = (sub["n_features"].to_numpy() - 3).astype(float)

        # pH only
        X0 = np.column_stack([np.ones(len(sub)), sub["ph_z"].astype(float)])
        b0, se0, t0, p0, r20 = wls(X0, y, w)

        # pH + design covariates
        X1 = np.column_stack(
            [
                np.ones(len(sub)),
                sub["ph_z"].astype(float),
                (sub["system_group"] == "controlled").astype(float),
                sub["depth_z"].astype(float),
                (sub["region"] == "V3-V4").astype(float),
                nf_z.astype(float),
            ]
        )
        b1, se1, t1, p1, r21 = wls(X1, y, w)
        records.append(
            {
                "estimator": estimator,
                "metric": metric,
                "n_projects": len(sub),
                "ph_only_beta": b0[1],
                "ph_only_p": p0[1],
                "ph_only_r2": r20,
                "ph_adj_beta": b1[1],
                "ph_adj_p": p1[1],
                "ph_adj_r2": r21,
            }
        )

    reg = pd.DataFrame(records)
    reg.to_csv(OUT / "core_hub_ph_moderator.csv", index=False, encoding="utf-8-sig")

    strata = []
    for (estimator, metric), part in df.groupby(["estimator", "metric"]):
        q = part["ph_analysis"].quantile([1 / 3, 2 / 3]).to_list()
        for label, mask in [
            ("pH_low", part["ph_analysis"] <= q[0]),
            ("pH_mid", (part["ph_analysis"] > q[0]) & (part["ph_analysis"] <= q[1])),
            ("pH_high", part["ph_analysis"] > q[1]),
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
    strata.to_csv(OUT / "core_hub_ph_strata.csv", index=False, encoding="utf-8-sig")

    print(reg.to_string(index=False))
    print(strata.to_string(index=False))


if __name__ == "__main__":
    main()
