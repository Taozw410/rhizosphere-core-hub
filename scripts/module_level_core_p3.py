#!/usr/bin/env python
"""Module-level test: are modules with more core taxa more cohesive?"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"
LONG = Path(r"D:\CodexWork\mic-re\module_metrics_long.csv")


def spearman(a, b) -> float:
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def main() -> None:
    df = pd.read_csv(LONG)
    core = pd.read_csv(OUT / "core_prevalence.csv").set_index("feature")
    df["core_score"] = df["feature"].map(core["min_crop_core_fraction"])

    modules = (
        df.groupby(["project", "estimator", "cluster", "rep", "side", "module"], as_index=False)
        .agg(
            mean_core=("core_score", "mean"),
            n_members=("feature", "size"),
            mean_absr=("module_mean_absr", "mean"),
            density=("module_density", "mean"),
            mean_degree=("degree", "mean"),
        )
    )
    modules = modules[modules["n_members"] >= 3]
    modules.to_csv(OUT / "module_level_core.csv", index=False, encoding="utf-8-sig")

    records = []
    for estimator, part in modules.groupby("estimator"):
        part = part.dropna(subset=["mean_core", "density"])
        if len(part) < 20:
            continue
        rho_d, p_d = spearman(part["mean_core"], part["density"]), np.nan
        sub = part.dropna(subset=["mean_absr"])
        rho_r = spearman(sub["mean_core"], sub["mean_absr"]) if len(sub) >= 20 else np.nan
        records.append(
            {
                "estimator": estimator,
                "n_modules": len(part),
                "rho_core_density": rho_d,
                "n_modules_absr": len(sub),
                "rho_core_absr": rho_r,
            }
        )
        print(records[-1], flush=True)

    out = pd.DataFrame(records)
    out.to_csv(OUT / "module_level_core_summary.csv", index=False, encoding="utf-8-sig")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
