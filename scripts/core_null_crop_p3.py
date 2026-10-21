#!/usr/bin/env python
"""Crop-specific core vs non-core null-z differences."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def boot_diff(core_vals, non_vals, n_boot=5000, seed=20261020):
    rng = np.random.default_rng(seed)
    diffs = np.array(
        [
            rng.choice(core_vals, len(core_vals), replace=True).mean()
            - rng.choice(non_vals, len(non_vals), replace=True).mean()
            for _ in range(n_boot)
        ]
    )
    return (
        core_vals.mean() - non_vals.mean(),
        np.percentile(diffs, 2.5),
        np.percentile(diffs, 97.5),
        2 * min((diffs <= 0).mean(), (diffs >= 0).mean()),
    )


def main() -> None:
    core = pd.read_csv(OUT / "core_prevalence.csv")[
        ["feature", "min_crop_core_fraction", "prevalence_all"]
    ]
    null = pd.read_csv(OUT / "betweenness_null_lcc_all.csv")
    null = null[null["setting"] == "main"]
    null = null[null["crop"].isin(["maize", "rice", "wheat"])]
    agg = (
        null.groupby(["crop", "estimator", "feature"])[["btw_null_z", "eig_null_z"]]
        .mean()
        .reset_index()
    )
    merged = agg.merge(core, on="feature", how="inner")
    merged = merged[merged["prevalence_all"] >= 0.50]
    merged["group"] = np.where(merged["min_crop_core_fraction"] >= 0.40, "core", "noncore")

    rows = []
    for (crop, estimator), part in merged.groupby(["crop", "estimator"]):
        for metric in ["btw_null_z", "eig_null_z"]:
            c = part.loc[part["group"] == "core", metric].dropna().to_numpy()
            n = part.loc[part["group"] == "noncore", metric].dropna().to_numpy()
            if len(c) < 5 or len(n) < 5:
                continue
            diff, lo, hi, p = boot_diff(c, n)
            rows.append(
                {
                    "crop": crop,
                    "estimator": estimator,
                    "metric": metric,
                    "n_core": len(c),
                    "n_noncore": len(n),
                    "core_mean": c.mean(),
                    "noncore_mean": n.mean(),
                    "difference": diff,
                    "ci_low": lo,
                    "ci_high": hi,
                    "p": p,
                }
            )
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "core_null_crop_diff.csv", index=False, encoding="utf-8-sig")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
