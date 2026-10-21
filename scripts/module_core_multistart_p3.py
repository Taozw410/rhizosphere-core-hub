#!/usr/bin/env python
"""Module-position analyses using multi-start Louvain partitions.

The script avoids interpreting Zi/Pi thresholds as ecological roles. It reports
continuous associations only and adds module-size-adjusted sensitivity tests.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re")
PAPER = ROOT / "论文3-core_hub"
OUT = PAPER / "分析输出"
LONG = OUT / "module_metrics_multistart_p3.csv"
SEED = 20261021


def rank(a) -> np.ndarray:
    return pd.Series(np.asarray(a, dtype=float)).rank(method="average").to_numpy()


def spearman(a, b) -> float:
    aa = np.asarray(a, dtype=float)
    bb = np.asarray(b, dtype=float)
    ok = np.isfinite(aa) & np.isfinite(bb)
    if ok.sum() < 3:
        return float("nan")
    return float(np.corrcoef(rank(aa[ok]), rank(bb[ok]))[0, 1])


def residualize(y: np.ndarray, x: np.ndarray) -> np.ndarray:
    design = np.column_stack([np.ones(len(y)), x])
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    return y - design @ beta


def partial_rank_rho(x, y, covariates) -> float:
    rx = rank(x)
    ry = rank(y)
    cov = np.column_stack([rank(c) for c in covariates])
    return float(np.corrcoef(residualize(rx, cov), residualize(ry, cov))[0, 1])


def perm_p(x, y, covariates, observed, rng, n_perm=4999) -> float:
    rx = rank(x)
    ry = rank(y)
    cov = np.column_stack([rank(c) for c in covariates])
    ex = residualize(rx, cov)
    ey = residualize(ry, cov)
    count = 0
    for _ in range(n_perm):
        rho = float(np.corrcoef(rng.permutation(ex), ey)[0, 1])
        count += abs(rho) >= abs(observed)
    return (count + 1) / (n_perm + 1)


def bootstrap_ci(values, rng: np.random.Generator, n_boot=5000):
    arr = np.asarray(values, dtype=float)
    arr = arr[np.isfinite(arr)]
    if len(arr) < 3:
        return float("nan"), float("nan")
    means = np.array(
        [np.mean(rng.choice(arr, size=len(arr), replace=True)) for _ in range(n_boot)]
    )
    return float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))


def main() -> None:
    rng = np.random.default_rng(SEED)
    df = pd.read_csv(LONG)
    core = pd.read_csv(OUT / "core_prevalence.csv").set_index("feature")

    df["degree_z"] = df.groupby(
        ["project", "estimator", "cluster", "rep", "side"]
    )["degree"].transform(
        lambda s: (s - s.mean()) / s.std(ddof=0) if s.std(ddof=0) > 0 else 0
    )

    feature_level = (
        df.groupby(["project", "estimator", "feature"], as_index=False)[
            [
                "degree_z",
                "zi",
                "pi",
                "module_size",
                "module_density",
                "module_mean_absr",
            ]
        ]
        .mean()
        .groupby(["estimator", "feature"], as_index=False)
        .agg(
            mean_degree_z=("degree_z", "mean"),
            mean_zi=("zi", "mean"),
            mean_pi=("pi", "mean"),
            mean_module_size=("module_size", "mean"),
            mean_module_density=("module_density", "mean"),
            mean_module_absr=("module_mean_absr", "mean"),
            n_projects=("degree_z", "count"),
        )
    )

    metric_rows = []
    metric_specs = [
        ("within-module degree z-score", "mean_zi"),
        ("participation coefficient", "mean_pi"),
        ("within-module edge density", "mean_module_density"),
        ("mean absolute within-module correlation", "mean_module_absr"),
    ]
    for estimator, part in feature_level.groupby("estimator"):
        merged = core.join(part.set_index("feature"), how="left")
        merged = merged[(merged["n_projects"] >= 10) & (merged["prevalence_all"] >= 0.50)]
        for label, col in metric_specs:
            clean = merged.dropna(
                subset=[
                    col,
                    "min_crop_core_fraction",
                    "prevalence_all",
                    "mean_relative_abundance",
                    "mean_module_size",
                ]
            ).copy()
            if len(clean) < 20:
                continue
            raw = spearman(clean["min_crop_core_fraction"], clean[col])
            covars = [
                clean["prevalence_all"].to_numpy(),
                clean["mean_relative_abundance"].to_numpy(),
                np.log1p(clean["mean_module_size"].to_numpy()),
            ]
            adjusted = partial_rank_rho(
                clean["min_crop_core_fraction"], clean[col], covars
            )
            metric_rows.append(
                {
                    "estimator": estimator,
                    "metric": label,
                    "n_features": len(clean),
                    "rho_raw": raw,
                    "rho_module_size_adjusted": adjusted,
                    "p_module_size_adjusted": perm_p(
                        clean["min_crop_core_fraction"],
                        clean[col],
                        covars,
                        adjusted,
                        rng,
                    ),
                    "median_module_size": float(clean["mean_module_size"].median()),
                }
            )
    metrics = pd.DataFrame(metric_rows)
    metrics.to_csv(
        OUT / "core_module_metrics_multistart.csv", index=False, encoding="utf-8-sig"
    )

    # Module-level associations, estimated within each network and then
    # aggregated at the project level. This avoids treating modules from the
    # same network as independent observations.
    df["core_score"] = df["feature"].map(core["min_crop_core_fraction"])
    modules = (
        df.groupby(
            ["project", "estimator", "cluster", "rep", "side", "module"],
            as_index=False,
        )
        .agg(
            mean_core=("core_score", "mean"),
            n_members=("feature", "size"),
            mean_absr=("module_mean_absr", "mean"),
            density=("module_density", "mean"),
        )
    )
    modules = modules[modules["n_members"] >= 3].copy()
    modules.to_csv(OUT / "module_level_core_multistart.csv", index=False, encoding="utf-8-sig")

    network_rows = []
    for keys, part in modules.groupby(["project", "estimator", "cluster", "rep", "side"]):
        if len(part) < 4:
            continue
        for outcome in ["density", "mean_absr"]:
            clean = part.dropna(subset=["mean_core", outcome, "n_members"])
            if len(clean) < 4:
                continue
            raw = spearman(clean["mean_core"], clean[outcome])
            adjusted = partial_rank_rho(
                clean["mean_core"],
                clean[outcome],
                [np.log1p(clean["n_members"].to_numpy())],
            )
            network_rows.append(
                {
                    "project": keys[0],
                    "estimator": keys[1],
                    "cluster": keys[2],
                    "rep": keys[3],
                    "side": keys[4],
                    "outcome": outcome,
                    "n_modules": len(clean),
                    "rho_raw": raw,
                    "rho_size_adjusted": adjusted,
                }
            )
    network = pd.DataFrame(network_rows)
    network.to_csv(
        OUT / "module_level_core_network_correlations.csv",
        index=False,
        encoding="utf-8-sig",
    )

    module_summary_rows = []
    for (estimator, outcome), part in network.groupby(["estimator", "outcome"]):
        project_means = part.groupby("project")[["rho_raw", "rho_size_adjusted"]].mean()
        ci_raw = bootstrap_ci(project_means["rho_raw"], rng)
        ci_adj = bootstrap_ci(project_means["rho_size_adjusted"], rng)
        module_summary_rows.append(
            {
                "estimator": estimator,
                "outcome": outcome,
                "n_networks": len(part),
                "n_projects": len(project_means),
                "mean_rho_raw": float(project_means["rho_raw"].mean()),
                "raw_95ci_low": ci_raw[0],
                "raw_95ci_high": ci_raw[1],
                "mean_rho_size_adjusted": float(project_means["rho_size_adjusted"].mean()),
                "adjusted_95ci_low": ci_adj[0],
                "adjusted_95ci_high": ci_adj[1],
            }
        )
    module_summary = pd.DataFrame(module_summary_rows)
    module_summary.to_csv(
        OUT / "module_level_core_multistart_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )

    stability = (
        df.groupby(["project", "estimator"])
        .agg(
            mean_best_modularity=("best_modularity", "mean"),
            mean_unique_partitions=("n_unique_partitions", "mean"),
            n_network_instances=(
                "cluster",
                lambda x: df.loc[x.index, ["cluster", "rep", "side"]]
                .drop_duplicates()
                .shape[0],
            ),
        )
        .reset_index()
    )
    stability.to_csv(
        OUT / "module_partition_stability.csv", index=False, encoding="utf-8-sig"
    )

    lines = [
        "# Multi-start Louvain module-position sensitivity",
        "",
        "Louvain was run from 20 fixed seeds at resolution 1; the maximum-modularity",
        "partition was retained for each network. Zi and Pi used unweighted degree.",
        "Negative associations were converted to absolute weights for module detection,",
        "so the modules are unsigned association modules.",
        "",
        "## Feature-level associations",
        "",
        "Adjusted associations controlled prevalence, mean relative abundance and log(module size).",
        "",
        "| Estimator | Metric | Features | Raw rho | Size-adjusted rho | p |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for _, row in metrics.iterrows():
        lines.append(
            f"| {row.estimator} | {row.metric} | {int(row.n_features)} | "
            f"{row.rho_raw:.3f} | {row.rho_module_size_adjusted:.3f} | "
            f"{row.p_module_size_adjusted:.4f} |"
        )
    lines += [
        "",
        "## Module-level associations",
        "",
        "Correlations were computed within networks, averaged within projects, and",
        "bootstrapped over projects.",
        "",
        "| Estimator | Outcome | Networks | Projects | Raw mean rho (95% CI) | Size-adjusted mean rho (95% CI) |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for _, row in module_summary.iterrows():
        lines.append(
            f"| {row.estimator} | {row.outcome} | {int(row.n_networks)} | "
            f"{int(row.n_projects)} | {row.mean_rho_raw:.3f} "
            f"({row.raw_95ci_low:.3f}, {row.raw_95ci_high:.3f}) | "
            f"{row.mean_rho_size_adjusted:.3f} "
            f"({row.adjusted_95ci_low:.3f}, {row.adjusted_95ci_high:.3f}) |"
        )
    (OUT / "module_multistart_summary.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )
    print(metrics.to_string(index=False))
    print(module_summary.to_string(index=False))


if __name__ == "__main__":
    main()
