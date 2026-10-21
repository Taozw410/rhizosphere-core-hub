#!/usr/bin/env python
"""Compare null-z values for core vs non-core taxa against zero."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def boot_ci(x, n_boot=5000, seed=20261020):
    rng = np.random.default_rng(seed)
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    if len(x) < 5:
        return (np.nan, np.nan)
    means = [rng.choice(x, size=len(x), replace=True).mean() for _ in range(n_boot)]
    return tuple(np.percentile(means, [2.5, 97.5]))


def main() -> None:
    core = pd.read_csv(OUT / "core_prevalence.csv")[["feature", "min_crop_core_fraction", "prevalence_all"]]
    null = pd.read_csv(OUT / "betweenness_null_lcc_all.csv")
    null = null[null["setting"] == "main"]
    agg = (
        null.groupby(["estimator", "feature"])[["btw_null_z", "eig_null_z"]]
        .mean()
        .reset_index()
    )
    merged = agg.merge(core, on="feature", how="inner")
    merged = merged[merged["prevalence_all"] >= 0.50]
    merged["group"] = np.where(merged["min_crop_core_fraction"] >= 0.40, "core", "noncore")

    rows = []
    for estimator, part in merged.groupby("estimator"):
        for metric in ["btw_null_z", "eig_null_z"]:
            for group, sub in part.groupby("group"):
                vals = sub[metric].dropna()
                if len(vals) == 0:
                    continue
                ci = boot_ci(vals)
                rows.append(
                    {
                        "estimator": estimator,
                        "metric": metric,
                        "group": group,
                        "n": len(vals),
                        "mean": vals.mean(),
                        "median": vals.median(),
                        "ci_low": ci[0],
                        "ci_high": ci[1],
                        "frac_positive": (vals > 0).mean(),
                    }
                )
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "core_null_group_summary.csv", index=False, encoding="utf-8-sig")
    print(out.to_string(index=False))

    diff_rows = []
    rng = np.random.default_rng(20261020)
    for estimator, part in merged.groupby("estimator"):
        for metric in ["btw_null_z", "eig_null_z"]:
            core_vals = part.loc[part["group"] == "core", metric].dropna().to_numpy()
            non_vals = part.loc[part["group"] == "noncore", metric].dropna().to_numpy()
            if len(core_vals) < 5 or len(non_vals) < 5:
                continue
            diffs = [
                rng.choice(core_vals, len(core_vals), replace=True).mean()
                - rng.choice(non_vals, len(non_vals), replace=True).mean()
                for _ in range(5000)
            ]
            diff_rows.append(
                {
                    "estimator": estimator,
                    "metric": metric,
                    "core_mean": core_vals.mean(),
                    "noncore_mean": non_vals.mean(),
                    "difference": core_vals.mean() - non_vals.mean(),
                    "ci_low": np.percentile(diffs, 2.5),
                    "ci_high": np.percentile(diffs, 97.5),
                    "p_two_sided": 2 * min((np.array(diffs) <= 0).mean(), (np.array(diffs) >= 0).mean()),
                }
            )
    diff = pd.DataFrame(diff_rows)
    diff.to_csv(OUT / "core_null_group_diff.csv", index=False, encoding="utf-8-sig")
    print(diff.to_string(index=False))


if __name__ == "__main__":
    main()
