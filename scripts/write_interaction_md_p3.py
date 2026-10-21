#!/usr/bin/env python
"""Regenerate reader-friendly summaries for the three interaction models."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re") / "论文3-core_hub" / "分析输出"


def rows_for(result: pd.DataFrame, model: str) -> dict[str, pd.Series]:
    part = result[result["model"] == model]
    return {row["contrast"]: row for _, row in part.iterrows()}


def main() -> None:
    feature = pd.read_csv(ROOT / "core_estimator_interaction_results.csv")
    rank = pd.read_csv(ROOT / "core_estimator_rank_interaction_results.csv")
    hierarchical = pd.read_csv(ROOT / "project_random_interaction_results.csv")

    degree = rows_for(feature, "degree")
    eigen = rows_for(feature, "eigenvector")
    lines = [
        "# Core by estimator interaction",
        "",
        "Model: hub_z = core_score x estimator + prevalence_z + abundance_z + n_projects_z + (1 | feature).",
        "",
        "| Outcome | Interaction chi-square | df | p |",
        "| --- | ---: | ---: | ---: |",
        (
            f"| Degree | {degree['slope_sparcc']['interaction_LRT_Chisq']:.3f} | 3 | "
            f"{degree['slope_sparcc']['interaction_LRT_p']:.3e} |"
        ),
        (
            f"| Eigenvector | {eigen['slope_sparcc']['interaction_LRT_Chisq']:.3f} | 3 | "
            f"{eigen['slope_sparcc']['interaction_LRT_p']:.3e} |"
        ),
        "",
        "| Estimator | Degree slope | Eigenvector slope |",
        "| --- | ---: | ---: |",
    ]
    for key, label in [
        ("slope_sparcc", "SparCC"),
        ("slope_spearman_clr", "CLR-Spearman"),
        ("slope_mb_adj", "MB"),
        ("slope_glasso_wi", "GLasso"),
    ]:
        lines.append(
            f"| {label} | {degree[key]['estimate']:.3f} | {eigen[key]['estimate']:.3f} |"
        )
    (ROOT / "core_estimator_interaction.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    degree_rank = rows_for(rank, "rank_degree")
    eigen_rank = rows_for(rank, "rank_eigenvector")
    lines = [
        "# Rank-based core by estimator interaction",
        "",
        "Model: percentile(hub_z) = core_score x estimator + prevalence_z + abundance_z + n_projects_z + (1 | feature).",
        "",
        "| Outcome | Interaction chi-square | df | p |",
        "| --- | ---: | ---: | ---: |",
        (
            f"| Degree rank | {degree_rank['slope_sparcc']['interaction_Chisq']:.3f} | 3 | "
            f"{degree_rank['slope_sparcc']['interaction_p']:.3e} |"
        ),
        (
            f"| Eigenvector rank | {eigen_rank['slope_sparcc']['interaction_Chisq']:.3f} | 3 | "
            f"{eigen_rank['slope_sparcc']['interaction_p']:.3e} |"
        ),
        "",
        "| Estimator | Degree rank slope | Eigenvector rank slope |",
        "| --- | ---: | ---: |",
    ]
    for key, label in [
        ("slope_sparcc", "SparCC"),
        ("slope_spearman_clr", "CLR-Spearman"),
        ("slope_mb_adj", "MB"),
        ("slope_glasso_wi", "GLasso"),
    ]:
        lines.append(
            f"| {label} | {degree_rank[key]['estimate']:.3f} | "
            f"{eigen_rank[key]['estimate']:.3f} |"
        )
    (ROOT / "core_estimator_rank_interaction.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    h_degree = rows_for(hierarchical, "degree")
    h_eigen = rows_for(hierarchical, "eigenvector")
    lines = [
        "# Project and feature random-intercept interaction",
        "",
        "Model: hub_z = core_score x estimator + prevalence_z + abundance_z + (1 | feature) + (1 | project).",
        "",
        "| Outcome | Interaction chi-square | df | p |",
        "| --- | ---: | ---: | ---: |",
        (
            f"| Degree | {h_degree['slope_sparcc']['interaction_Chisq']:.3f} | 3 | "
            f"{h_degree['slope_sparcc']['interaction_p']:.3e} |"
        ),
        (
            f"| Eigenvector | {h_eigen['slope_sparcc']['interaction_Chisq']:.3f} | 3 | "
            f"{h_eigen['slope_sparcc']['interaction_p']:.3e} |"
        ),
        "",
        "| Estimator | Degree slope | Eigenvector slope |",
        "| --- | ---: | ---: |",
    ]
    for key, label in [
        ("slope_sparcc", "SparCC"),
        ("slope_spearman_clr", "CLR-Spearman"),
        ("slope_mb_adj", "MB"),
        ("slope_glasso_wi", "GLasso"),
    ]:
        lines.append(
            f"| {label} | {h_degree[key]['estimate']:.3f} | "
            f"{h_eigen[key]['estimate']:.3f} |"
        )
    lines += [
        "",
        "Pairwise slope contrasts were adjusted with Benjamini-Hochberg.",
        "SparCC remained steeper than every other estimator for both metrics.",
        "CLR-Spearman differed from GLasso for eigenvector centrality (adjusted p = 0.034),",
        "but the degree contrasts involving CLR, MB and GLasso were not resolved after correction.",
    ]
    (ROOT / "project_random_interaction.md").write_text(
        "\n".join(lines) + "\n", encoding="utf-8"
    )

    print("updated interaction summaries")


if __name__ == "__main__":
    main()
