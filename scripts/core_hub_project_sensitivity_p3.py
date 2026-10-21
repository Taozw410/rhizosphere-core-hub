#!/usr/bin/env python
"""Project-level robustness and joint-confounding checks for paper 3.

This script adds the analyses requested in the round-2 review:
1. rank-residual partial Spearman associations controlling prevalence and abundance;
2. a within-crop project bootstrap that recomputes the cross-study core score;
3. leave-one-project-out influence diagnostics; and
4. joint prevalence-by-abundance stratified permutation as a sensitivity check.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re")
PAPER = ROOT / "论文3-core_hub"
OUT = PAPER / "分析输出"
MATRIX = ROOT / "out_analysis" / "feature_matrix.csv"
SEED = 20261021
N_BOOT = 2000
N_PERM = 9999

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
ESTIMATORS = ["sparcc", "spearman_clr", "mb_adj", "glasso_wi"]
ESTIMATOR_LABEL = {
    "sparcc": "SparCC",
    "spearman_clr": "CLR-Spearman",
    "mb_adj": "MB",
    "glasso_wi": "GLasso",
}
METRICS = {
    "degree": "degree_z",
    "eigenvector": "eigen_z",
}


def rank(a) -> np.ndarray:
    arr = np.asarray(a, dtype=float)
    order = np.argsort(arr, kind="mergesort")
    sorted_arr = arr[order]
    ranks_sorted = np.empty(len(arr), dtype=float)
    start = 0
    while start < len(arr):
        end = start + 1
        while end < len(arr) and sorted_arr[end] == sorted_arr[start]:
            end += 1
        ranks_sorted[start:end] = 0.5 * (start + end - 1) + 1.0
        start = end
    ranks = np.empty(len(arr), dtype=float)
    ranks[order] = ranks_sorted
    return ranks


def spearman(a, b) -> float:
    aa = np.asarray(a, dtype=float)
    bb = np.asarray(b, dtype=float)
    ok = np.isfinite(aa) & np.isfinite(bb)
    if ok.sum() < 3:
        return float("nan")
    ra = rank(aa[ok])
    rb = rank(bb[ok])
    return float(np.corrcoef(ra, rb)[0, 1])


def residualize(y: np.ndarray, x: np.ndarray) -> np.ndarray:
    design = np.column_stack([np.ones(len(y)), x])
    beta = np.linalg.lstsq(design, y, rcond=None)[0]
    return y - design @ beta


def residual_partial(x, y, covariates) -> tuple[float, np.ndarray, np.ndarray]:
    """Rank-residual partial correlation and residual vectors."""
    rx = rank(x)
    ry = rank(y)
    cov = np.column_stack([rank(c) for c in covariates])
    ex = residualize(rx, cov)
    ey = residualize(ry, cov)
    return float(np.corrcoef(ex, ey)[0, 1]), ex, ey


def p_perm(observed: float, null: np.ndarray) -> float:
    """Two-sided Monte Carlo p-value with the +1 correction."""
    return float((1 + np.sum(np.abs(null) >= abs(observed))) / (len(null) + 1))


def joint_cells(
    prevalence: np.ndarray,
    abundance: np.ndarray,
    n_bins: int = 5,
) -> np.ndarray:
    """Joint equal-frequency bins; sparse cells are retained and permuted within cell."""
    prev_bin = pd.qcut(
        pd.Series(prevalence).rank(method="first"),
        q=n_bins,
        labels=False,
        duplicates="drop",
    ).to_numpy()
    abun_bin = pd.qcut(
        pd.Series(abundance).rank(method="first"),
        q=n_bins,
        labels=False,
        duplicates="drop",
    ).to_numpy()
    return prev_bin * 100 + abun_bin


def stratified_permutation(
    x: np.ndarray,
    y: np.ndarray,
    cells: np.ndarray,
    rng: np.random.Generator,
    n_perm: int,
) -> tuple[float, float]:
    observed = spearman(x, y)
    null = np.empty(n_perm)
    for i in range(n_perm):
        shuffled = x.copy()
        for cell in np.unique(cells):
            idx = np.flatnonzero(cells == cell)
            if len(idx) > 1:
                shuffled[idx] = rng.permutation(shuffled[idx])
        null[i] = spearman(shuffled, y)
    return observed, p_perm(observed, null)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)

    # Feature table used by the formal interaction models.
    feature_table = pd.read_csv(OUT / "core_estimator_interaction_long.csv")

    # 1. Partial associations and Freedman-Lane permutation p values.
    partial_rows = []
    joint_rows = []
    for estimator, part in feature_table.groupby("estimator"):
        for metric, ycol in METRICS.items():
            clean = part.dropna(
                subset=[ycol, "min_crop_core_fraction", "prevalence_all", "mean_relative_abundance"]
            ).copy()
            rho, ex, ey = residual_partial(
                clean["min_crop_core_fraction"].to_numpy(),
                clean[ycol].to_numpy(),
                [
                    clean["prevalence_all"].to_numpy(),
                    clean["mean_relative_abundance"].to_numpy(),
                ],
            )
            null = np.empty(N_PERM)
            for i in range(N_PERM):
                null[i] = float(np.corrcoef(rng.permutation(ex), ey)[0, 1])
            partial_rows.append(
                {
                    "estimator": ESTIMATOR_LABEL[estimator],
                    "metric": metric,
                    "n_features": len(clean),
                    "partial_rho": rho,
                    "p_freedman_lane": p_perm(rho, null),
                }
            )

            cells = joint_cells(
                clean["prevalence_all"].to_numpy(),
                clean["mean_relative_abundance"].to_numpy(),
            )
            joint_rho, joint_p = stratified_permutation(
                clean["min_crop_core_fraction"].to_numpy(),
                clean[ycol].to_numpy(),
                cells,
                rng,
                999,
            )
            joint_rows.append(
                {
                    "estimator": ESTIMATOR_LABEL[estimator],
                    "metric": metric,
                    "n_features": len(clean),
                    "rho": joint_rho,
                    "p_joint_strata": joint_p,
                    "n_joint_cells": len(np.unique(cells)),
                }
            )

    partial = pd.DataFrame(partial_rows)
    partial.to_csv(OUT / "partial_core_hub_freedman_lane.csv", index=False, encoding="utf-8-sig")
    joint = pd.DataFrame(joint_rows)
    joint.to_csv(OUT / "joint_prevalence_abundance_permutation.csv", index=False, encoding="utf-8-sig")

    # Recompute project-level core flags directly from the feature matrix.
    fm = pd.read_csv(MATRIX)
    features = [c for c in fm.columns if c not in META]
    counts = fm[features].fillna(0)
    project_crop = fm.groupby("project")["crop"].first()
    within_prevalence = (counts > 0).groupby(fm["project"]).mean()
    core_flags = within_prevalence >= 0.70
    crops = ["maize", "rice", "wheat"]
    project_order = project_crop.index.to_numpy(copy=True)
    project_to_row = {p: i for i, p in enumerate(project_order)}
    core_flags_np = core_flags.loc[project_order, features].to_numpy(dtype=bool)
    projects_by_crop = {
        crop: project_crop[project_crop == crop].index.to_numpy(copy=True) for crop in crops
    }
    project_sets_by_crop = {
        crop: set(projects_by_crop[crop]) for crop in crops
    }

    # Centrality values on the main setting, averaged over repeated network instances.
    net = pd.read_csv(OUT / "net_centrality_all.csv")
    net = net[net["setting"] == "main"].copy()
    net_agg = (
        net.groupby(["project", "estimator", "feature"], as_index=False)
        .agg(degree_z=("z", "mean"), eigen_z=("eigen_z", "mean"))
        .reset_index(drop=True)
    )

    # Fix the feature set to the formal interaction-model features. This avoids
    # changing the inferential target across bootstrap samples.
    fixed_features = {
        est: sorted(part["feature"].unique())
        for est, part in feature_table.groupby("estimator")
    }

    def core_scores_for_projects(project_ids: np.ndarray) -> np.ndarray:
        crop_means = []
        for crop in crops:
            crop_projects = project_sets_by_crop[crop]
            selected = [project_to_row[p] for p in project_ids if p in crop_projects]
            if not selected:
                raise ValueError(f"No projects retained for crop {crop}")
            crop_means.append(core_flags_np[np.asarray(selected, dtype=int)].mean(axis=0))
        return np.minimum.reduce(crop_means)

    hub_matrices: dict[tuple[str, str], tuple[np.ndarray, np.ndarray, dict[str, int]]] = {}
    for estimator in ESTIMATORS:
        for metric, metric_col in METRICS.items():
            sub = net_agg[
                (net_agg["estimator"] == estimator)
                & net_agg["feature"].isin(fixed_features[estimator])
            ]
            pivot = sub.pivot_table(
                index="project",
                columns="feature",
                values=metric_col,
                aggfunc="mean",
            ).reindex(columns=fixed_features[estimator])
            hub_matrices[(estimator, metric)] = (
                pivot.index.to_numpy(dtype=object),
                pivot.to_numpy(dtype=float),
                {p: i for i, p in enumerate(pivot.index)},
            )

    def hub_values(
        estimator: str, metric: str, project_ids: np.ndarray
    ) -> np.ndarray:
        _, mat, row_map = hub_matrices[(estimator, metric)]
        present = [row_map[p] for p in project_ids if p in row_map]
        if not present:
            return np.full(mat.shape[1], np.nan)
        values = mat[np.asarray(present, dtype=int)]
        with np.errstate(invalid="ignore"):
            return np.nanmean(values, axis=0)

    def association_from_scores(
        scores: np.ndarray,
        project_ids: np.ndarray,
        estimator: str,
        metric: str,
    ) -> tuple[float, int]:
        hub = hub_values(estimator, metric, project_ids)
        score_idx = feature_indices[estimator]
        score = scores[score_idx]
        ok = np.isfinite(score) & np.isfinite(hub)
        if ok.sum() < 20:
            return float("nan"), int(ok.sum())
        return spearman(score[ok], hub[ok]), int(ok.sum())

    all_projects = np.concatenate([projects_by_crop[c] for c in crops])
    feature_indices = {
        est: np.asarray([features.index(f) for f in fs], dtype=int)
        for est, fs in fixed_features.items()
    }
    observed_scores = core_scores_for_projects(all_projects)
    observed = []
    for estimator in ESTIMATORS:
        for metric in METRICS:
            rho, n_features = association_from_scores(
                observed_scores, all_projects, estimator, metric
            )
            observed.append(
                {
                    "estimator": ESTIMATOR_LABEL[estimator],
                    "metric": metric,
                    "rho_observed": rho,
                    "n_features": n_features,
                }
            )
    observed_df = pd.DataFrame(observed)

    # 2. Within-crop project bootstrap. Resampling is performed within crop so
    # that the minimum crop-level core fraction remains defined.
    bootstrap_rows = []
    for b in range(N_BOOT):
        sampled = np.concatenate(
            [
                rng.choice(projects_by_crop[c], size=len(projects_by_crop[c]), replace=True)
                for c in crops
            ]
        )
        scores = core_scores_for_projects(sampled)
        for estimator in ESTIMATORS:
            for metric in METRICS:
                rho, n_features = association_from_scores(
                    scores, sampled, estimator, metric
                )
                bootstrap_rows.append(
                    {
                        "bootstrap": b + 1,
                        "estimator": ESTIMATOR_LABEL[estimator],
                        "metric": metric,
                        "rho": rho,
                        "n_features": n_features,
                    }
                )
        if (b + 1) % 250 == 0:
            print(f"bootstrap {b + 1}/{N_BOOT}", flush=True)
    boot = pd.DataFrame(bootstrap_rows)
    boot.to_csv(OUT / "project_bootstrap_core_hub_all.csv", index=False, encoding="utf-8-sig")

    boot_summary = (
        boot.dropna(subset=["rho"])
        .groupby(["estimator", "metric"])["rho"]
        .agg(
            n_boot="count",
            mean="mean",
            sd="std",
            ci_low=lambda x: np.quantile(x, 0.025),
            ci_high=lambda x: np.quantile(x, 0.975),
        )
        .reset_index()
    )
    boot_summary = boot_summary.merge(observed_df, on=["estimator", "metric"], how="left")
    boot_summary.to_csv(
        OUT / "project_bootstrap_core_hub_summary.csv", index=False, encoding="utf-8-sig"
    )

    # 3. Leave-one-project-out. Core scores are recomputed after removing the
    # project, rather than holding the full-corpus core score fixed.
    loo_rows = []
    for removed in all_projects:
        retained = all_projects[all_projects != removed]
        scores = core_scores_for_projects(retained)
        for estimator in ESTIMATORS:
            for metric in METRICS:
                rho, n_features = association_from_scores(
                    scores, retained, estimator, metric
                )
                loo_rows.append(
                    {
                        "removed_project": removed,
                        "estimator": ESTIMATOR_LABEL[estimator],
                        "metric": metric,
                        "rho": rho,
                        "n_features": n_features,
                    }
                )
    loo = pd.DataFrame(loo_rows)
    loo = loo.merge(
        observed_df[["estimator", "metric", "rho_observed"]],
        on=["estimator", "metric"],
        how="left",
    )
    loo["delta_rho"] = loo["rho"] - loo["rho_observed"]
    loo.to_csv(OUT / "leave_one_project_out_core_hub.csv", index=False, encoding="utf-8-sig")
    idx = loo.groupby(["estimator", "metric"])["delta_rho"].apply(
        lambda x: x.abs().idxmax()
    )
    most_influential = loo.loc[idx.to_numpy()].copy()
    loo_summary = (
        loo.groupby(["estimator", "metric"])["rho"]
        .agg(
            n_fits="count",
            min_rho="min",
            median_rho="median",
            max_rho="max",
            min_delta=lambda x: np.nanmin(x - x.median()),
            max_delta=lambda x: np.nanmax(x - x.median()),
        )
        .reset_index()
        .merge(
            most_influential[
                ["estimator", "metric", "removed_project", "rho", "delta_rho"]
            ].rename(
                columns={
                    "removed_project": "most_influential_project",
                    "rho": "rho_after_influential_removal",
                    "delta_rho": "influential_delta",
                }
            ),
            on=["estimator", "metric"],
            how="left",
        )
    )
    loo_summary.to_csv(
        OUT / "leave_one_project_out_summary.csv", index=False, encoding="utf-8-sig"
    )

    # Human-readable audit summary.
    lines = [
        "# Joint-confounding and project-level robustness",
        "",
        "The independent resampling unit was the original BioProject within each crop.",
        f"Project bootstrap iterations: {N_BOOT}; permutation iterations: {N_PERM}.",
        "Permutation p values use the Monte Carlo correction (b + 1) / (B + 1).",
        "",
        "## Rank-residual partial Spearman associations",
        "",
        "| Estimator | Metric | Features | Partial rho | Freedman-Lane p |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for _, row in partial.iterrows():
        lines.append(
            f"| {row.estimator} | {row.metric} | {int(row.n_features)} | "
            f"{row.partial_rho:.3f} | {row.p_freedman_lane:.4f} |"
        )
    lines += [
        "",
        "## Joint prevalence-by-abundance stratified permutation",
        "",
        "| Estimator | Metric | Features | Rho | p | Joint cells |",
        "| --- | --- | ---: | ---: | ---: | ---: |",
    ]
    for _, row in joint.iterrows():
        lines.append(
            f"| {row.estimator} | {row.metric} | {int(row.n_features)} | "
            f"{row.rho:.3f} | {row.p_joint_strata:.4f} | {int(row.n_joint_cells)} |"
        )
    lines += [
        "",
        "## Project bootstrap",
        "",
        "| Estimator | Metric | Rho observed | Mean bootstrap rho | 95% CI |",
        "| --- | --- | ---: | ---: | ---: |",
    ]
    for _, row in boot_summary.iterrows():
        lines.append(
            f"| {row.estimator} | {row.metric} | {row.rho_observed:.3f} | "
            f"{row['mean']:.3f} | {row.ci_low:.3f} to {row.ci_high:.3f} |"
        )
    lines += [
        "",
        "## Leave-one-project-out",
        "",
        "| Estimator | Metric | Range of rho | Largest absolute change | Project |",
        "| --- | --- | ---: | ---: | --- |",
    ]
    for _, row in loo_summary.iterrows():
        lines.append(
            f"| {row.estimator} | {row.metric} | {row.min_rho:.3f} to {row.max_rho:.3f} | "
            f"{row.influential_delta:+.3f} | {row.most_influential_project} |"
        )
    (OUT / "project_level_robustness.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    print(partial.to_string(index=False))
    print(joint.to_string(index=False))
    print(boot_summary.to_string(index=False))
    print(loo_summary.to_string(index=False))


if __name__ == "__main__":
    main()
