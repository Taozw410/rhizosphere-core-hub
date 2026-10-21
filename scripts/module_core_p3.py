#!/usr/bin/env python
"""Test whether core taxa are module hubs / live in more cohesive modules."""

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

    # degree z within each project/estimator/network
    df["degree_z"] = df.groupby(["project", "estimator", "cluster", "rep", "side"])["degree"].transform(
        lambda s: (s - s.mean()) / s.std(ddof=0) if s.std(ddof=0) > 0 else 0
    )

    proj = (
        df.groupby(["project", "estimator", "feature"], as_index=False)[
            ["degree_z", "zi", "pi", "module_size", "module_density", "module_mean_absr"]
        ]
        .mean()
    )
    feat = (
        proj.groupby(["estimator", "feature"])
        .agg(
            mean_degree_z=("degree_z", "mean"),
            mean_zi=("zi", "mean"),
            mean_pi=("pi", "mean"),
            mean_module_size=("module_size", "mean"),
            mean_module_density=("module_density", "mean"),
            mean_module_absr=("module_mean_absr", "mean"),
            n_projects=("degree_z", "count"),
        )
        .reset_index()
    )

    records = []
    for estimator, part in feat.groupby("estimator"):
        merged = core.join(part.set_index("feature"), how="left")
        merged["abundance_decile"] = pd.qcut(
            merged["mean_relative_abundance"].rank(method="first"), 10, labels=False
        )
        sub = merged.dropna(subset=["mean_zi", "min_crop_core_fraction"])
        sub = sub[(sub["n_projects"] >= 10) & (sub["prevalence_all"] >= 0.50)]
        if len(sub) < 20:
            continue

        def test(column: str, subset: pd.DataFrame):
            clean = subset.dropna(subset=[column, "min_crop_core_fraction"])
            if len(clean) < 20:
                return np.nan, np.nan, 0
            rho, p = permutation_p(
                clean["min_crop_core_fraction"].to_numpy(),
                clean[column].to_numpy(),
                clean["abundance_decile"].to_numpy(),
            )
            return rho, p, len(clean)

        rho_zi, p_zi, n_zi = test("mean_zi", sub)
        rho_pi, p_pi, n_pi = test("mean_pi", sub)
        rho_den, p_den, n_den = test("mean_module_density", sub)
        rho_absr, p_absr, n_absr = test("mean_module_absr", sub)

        nonhub = sub[sub["mean_degree_z"] < 0]
        rho_zi_nh, p_zi_nh, n_zi_nh = test("mean_zi", nonhub)
        rho_den_nh, p_den_nh, n_den_nh = test("mean_module_density", nonhub)

        records.append(
            {
                "estimator": estimator,
                "n_features": len(sub),
                "rho_core_zi": rho_zi,
                "p_core_zi": p_zi,
                "rho_core_pi": rho_pi,
                "p_core_pi": p_pi,
                "rho_core_module_density": rho_den,
                "p_core_module_density": p_den,
                "rho_core_module_absr": rho_absr,
                "p_core_module_absr": p_absr,
                "n_nonhub": len(nonhub),
                "rho_core_zi_nonhub": rho_zi_nh,
                "p_core_zi_nonhub": p_zi_nh,
                "rho_core_density_nonhub": rho_den_nh,
                "p_core_density_nonhub": p_den_nh,
            }
        )
        print(records[-1], flush=True)

    out = pd.DataFrame(records)
    out.to_csv(OUT / "core_module_metrics.csv", index=False, encoding="utf-8-sig")

    lines = [
        "# core 与模组结构",
        "",
        "指标：Zi = 模组内度 z；Pi = 参与系数；module_density = 模组内部边密度；module_absr = 模组内平均绝对相关（仅相关型网络）。",
        "",
        "| estimator | n | rho core-Zi | p | rho core-Pi | p | rho core-density | p | rho core-|r| | p |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for _, r in out.iterrows():
        lines.append(
            f"| {r['estimator']} | {int(r['n_features'])} | {r['rho_core_zi']:.3f} | {r['p_core_zi']:.3f} | "
            f"{r['rho_core_pi']:.3f} | {r['p_core_pi']:.3f} | {r['rho_core_module_density']:.3f} | "
            f"{r['p_core_module_density']:.3f} | {r['rho_core_module_absr']:.3f} | {r['p_core_module_absr']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## 非全局 hub 子集（mean degree z < 0）",
            "",
            "| estimator | n | rho core-Zi | p | rho core-density | p |",
            "| --- | --- | --- | --- | --- | --- |",
        ]
    )
    for _, r in out.iterrows():
        lines.append(
            f"| {r['estimator']} | {int(r['n_nonhub'])} | {r['rho_core_zi_nonhub']:.3f} | "
            f"{r['p_core_zi_nonhub']:.3f} | {r['rho_core_density_nonhub']:.3f} | "
            f"{r['p_core_density_nonhub']:.3f} |"
        )
    (OUT / "core_module_metrics.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
