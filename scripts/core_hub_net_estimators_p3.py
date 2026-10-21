#!/usr/bin/env python
"""Validate the core-hub relationship across SparCC, GLasso, MB and CLR-Spearman."""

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

    proj_est = (
        df.groupby(["project", "estimator", "feature"], as_index=False)["z"].mean()
    )
    feat_est = (
        proj_est.groupby(["estimator", "feature"])["z"]
        .agg(["mean", "count"])
        .reset_index()
        .rename(columns={"mean": "mean_hub_z", "count": "n_projects"})
    )

    records = []
    wide = {}
    for estimator, part in feat_est.groupby("estimator"):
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
        records.append({"estimator": estimator, "n_features": len(sub), "rho": rho, "p": p})
        wide[estimator] = sub["mean_hub_z"]
        print(records[-1], flush=True)

    out = pd.DataFrame(records)
    out.to_csv(OUT / "core_hub_net_estimators.csv", index=False, encoding="utf-8-sig")

    wide_df = pd.DataFrame(wide)
    corr = wide_df.corr(method="pearson").round(3)

    lines = [
        "# core–hub 跨估计器复核",
        "",
        "数据：论文2 已算好的 72 张配对网络 × 4 估计器；先按项目汇总中心性 z，再跨项目平均。",
        "",
        "| estimator | n features | rho | p |",
        "| --- | --- | --- | --- |",
    ]
    for _, row in out.iterrows():
        lines.append(
            f"| {row['estimator']} | {int(row['n_features'])} | {row['rho']:.3f} | {row['p']:.4f} |"
        )
    lines.extend(["", "## 估计器之间中心性的一致性（Pearson）", "", "| estimator | " + " | ".join(corr.columns) + " |"])
    lines.append("| --- | " + " | ".join("---" for _ in corr.columns) + " |")
    for idx, row in corr.iterrows():
        lines.append("| " + str(idx) + " | " + " | ".join(f"{v:.3f}" for v in row.values) + " |")
    (OUT / "core_hub_net_estimators.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out.to_string(index=False))
    print(corr)


if __name__ == "__main__":
    main()
