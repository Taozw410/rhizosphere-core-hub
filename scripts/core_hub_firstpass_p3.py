#!/usr/bin/env python
"""First-pass core-hub test: does cross-study core status predict within-study centrality?"""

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

WITHIN_PREVALENCE = 0.50
EDGE_FRACTION = 0.10


def spearman_matrix(x: np.ndarray) -> np.ndarray:
    ranks = pd.DataFrame(x).rank(axis=0).to_numpy()
    return np.corrcoef(ranks, rowvar=False)


def spearman(a, b) -> float:
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(MATRIX)
    features = [c for c in df.columns if c not in META]
    core = pd.read_csv(OUT / "core_prevalence.csv").set_index("feature")

    z_by_project: dict[str, pd.Series] = {}
    degree_by_project: dict[str, pd.Series] = {}
    for project, sub in df.groupby("project"):
        counts = sub[features].fillna(0)
        keep = (counts > 0).mean(axis=0) >= WITHIN_PREVALENCE
        x = counts.loc[:, keep].to_numpy(dtype=float)
        if x.shape[1] < 10 or x.shape[0] < 10:
            continue
        clr = np.log(x + 0.5)
        clr = clr - clr.mean(axis=1, keepdims=True)
        corr = spearman_matrix(clr)
        np.fill_diagonal(corr, np.nan)
        abs_corr = np.abs(corr)
        finite = abs_corr[np.isfinite(abs_corr)]
        if finite.size == 0:
            continue
        threshold = np.quantile(finite, 1 - EDGE_FRACTION)
        edges = abs_corr >= threshold
        degree = edges.sum(axis=0).astype(float)
        sd = degree.std(ddof=0)
        if sd == 0:
            continue
        z = (degree - degree.mean()) / sd
        names = counts.columns[keep]
        z_by_project[project] = pd.Series(z, index=names)
        degree_by_project[project] = pd.Series(degree, index=names)

    z_df = pd.DataFrame(z_by_project).T
    mean_z = z_df.mean(axis=0)
    n_net = z_df.notna().sum(axis=0)

    hub = pd.DataFrame(
        {
            "feature": mean_z.index,
            "mean_hub_z": mean_z.values,
            "n_projects_network": n_net.reindex(mean_z.index).values,
        }
    ).set_index("feature")

    merged = core.join(hub, how="left")
    merged["abundance_decile"] = pd.qcut(
        merged["mean_relative_abundance"].rank(method="first"), 10, labels=False
    )
    merged = merged.sort_values("mean_hub_z", ascending=False)
    merged.to_csv(OUT / "core_hub_firstpass.csv", encoding="utf-8-sig")

    sub_all = merged.dropna(subset=["mean_hub_z", "min_crop_core_fraction"])
    sub = sub_all[
        (sub_all["n_projects_network"] >= 20)
        & (sub_all["prevalence_all"] >= 0.50)
    ].copy()
    obs = spearman(sub["min_crop_core_fraction"], sub["mean_hub_z"])
    obs_mean = spearman(sub["mean_within_project_prevalence"], sub["mean_hub_z"])

    rng = np.random.default_rng(20261019)
    perm = []
    core_values = sub["min_crop_core_fraction"].to_numpy()
    core_mean_values = sub["mean_within_project_prevalence"].to_numpy()
    hub_values = sub["mean_hub_z"].to_numpy()
    bins = sub["abundance_decile"].to_numpy()
    for _ in range(10000):
        shuffled = core_values.copy()
        for b in np.unique(bins):
            idx = np.where(bins == b)[0]
            shuffled[idx] = rng.permutation(shuffled[idx])
        perm.append(spearman(shuffled, hub_values))
    perm = np.array(perm, dtype=float)
    p = float((np.abs(perm) >= abs(obs)).mean())
    perm_mean = []
    for _ in range(10000):
        shuffled = core_mean_values.copy()
        for b in np.unique(bins):
            idx = np.where(bins == b)[0]
            shuffled[idx] = rng.permutation(shuffled[idx])
        perm_mean.append(spearman(shuffled, hub_values))
    perm_mean = np.array(perm_mean, dtype=float)
    p_mean = float((np.abs(perm_mean) >= abs(obs_mean)).mean())

    summary = [
        "# core–hub 第一版结果",
        "",
        f"- 网络：{len(z_by_project)} 个项目，CLR-Spearman，项目内流行率 ≥{WITHIN_PREVALENCE:.0%}，固定取前 {EDGE_FRACTION:.0%} 绝对相关边。",
        f"- 全部有中心性的特征：{len(sub_all)} 个；稳定子集（≥20 个项目、跨项目流行率 ≥50%）：{len(sub)} 个。",
        f"- 稳定子集：core 最低作物比例 vs 平均 hub z 的 Spearman rho = {obs:.3f}，分层置换 p = {p:.4f}。",
        f"- 稳定子集：平均项目内流行率 vs 平均 hub z 的 Spearman rho = {obs_mean:.3f}，分层置换 p = {p_mean:.4f}。",
        "",
        "## 中心性最高的 20 个特征",
        "",
        "| feature | core 最低作物比例 | 平均 hub z | 网络数 | 平均相对丰度 |",
        "| --- | --- | --- | --- | --- |",
    ]
    stable_sorted = sub.sort_values("mean_hub_z", ascending=False)
    for feature, row in stable_sorted.head(20).iterrows():
        summary.append(
            f"| {feature} | {row['min_crop_core_fraction']:.3f} | {row['mean_hub_z']:.3f} | "
            f"{int(row['n_projects_network'])} | {row['mean_relative_abundance']:.4f} |"
        )
    (OUT / "core_hub_firstpass.md").write_text("\n".join(summary) + "\n", encoding="utf-8")

    print("\n".join(summary))


if __name__ == "__main__":
    main()
