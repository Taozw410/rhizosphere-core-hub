"""Publication-facing table titles and column labels for Paper 3."""

from __future__ import annotations


TRANSLATIONS = {
    "estimator": "Estimator",
    "metric": "Centrality metric or model",
    "setting": "Network setting",
    "n_features": "No. of features",
    "n_core": "No. of core features",
    "n_noncore": "No. of non-core features",
    "core_mean": "Mean in core features",
    "noncore_mean": "Mean in non-core features",
    "difference": "Mean difference (core minus non-core)",
    "ci_low": "95% CI lower bound",
    "ci_high": "95% CI upper bound",
    "p": "p-value",
    "p_core_btw_null": "Permutation p-value for betweenness",
    "p_core_eig_null": "Permutation p-value for eigenvector centrality",
    "rho_core_btw_null": "Spearman rho for betweenness",
    "rho_core_eig_null": "Spearman rho for eigenvector centrality",
    "threshold": "Core-score threshold",
    "term": "Model term",
    "beta": "Coefficient",
    "se": "Standard error",
    "beta_95ci_low": "Coefficient 95% CI lower",
    "beta_95ci_high": "Coefficient 95% CI upper",
    "t": "t statistic",
    "n_projects": "No. of projects",
    "r2": "Model R-squared",
    "n_ph_measured": "No. with measured pH",
    "n_ph_imputed": "No. with SoilGrids pH",
    "ph_only_beta": "Unadjusted standardised pH coefficient",
    "ph_only_beta_95ci_low": "Unadjusted pH coefficient 95% CI lower",
    "ph_only_beta_95ci_high": "Unadjusted pH coefficient 95% CI upper",
    "ph_only_p": "Unadjusted pH p-value",
    "ph_only_r2": "Unadjusted pH model R-squared",
    "ph_adj_beta": "Adjusted standardised pH coefficient",
    "ph_adj_beta_95ci_low": "Adjusted pH coefficient 95% CI lower",
    "ph_adj_beta_95ci_high": "Adjusted pH coefficient 95% CI upper",
    "ph_adj_p": "Adjusted pH p-value",
    "model_r2_adj": "Covariate-adjusted model R-squared",
    "ph_partial_r2": "Partial R-squared for pH",
    "partial_rho": "Partial Spearman rho",
    "p_freedman_lane": "Freedman-Lane permutation p-value",
    "rho": "Spearman rho",
    "rho_observed": "Observed Spearman rho",
    "mean": "Bootstrap mean",
    "sd": "Bootstrap SD",
    "n_boot": "No. of bootstrap replicates",
    "removed_project": "Removed project",
    "delta_rho": "Change in Spearman rho",
    "most_influential_project": "Most influential project",
    "influential_delta": "Change after influential removal",
    "rho_raw": "Raw Spearman rho",
    "rho_module_size_adjusted": "Module-size-adjusted partial rho",
    "p_module_size_adjusted": "Module-size-adjusted permutation p-value",
    "mean_rho_raw": "Mean raw rho",
    "mean_rho_size_adjusted": "Mean module-size-adjusted rho",
    "raw_95ci_low": "Raw rho 95% CI lower",
    "raw_95ci_high": "Raw rho 95% CI upper",
    "adjusted_95ci_low": "Adjusted rho 95% CI lower",
    "adjusted_95ci_high": "Adjusted rho 95% CI upper",
}


def display_headers(header: list[str]) -> list[str]:
    return [TRANSLATIONS.get(item, item.replace("_", " ")) for item in header]


CELL_LABELS = {
    "sparcc": "SparCC",
    "spearman_clr": "CLR-Spearman",
    "mb_adj": "MB",
    "glasso_wi": "GLasso",
    "btw_null_z": "Betweenness null z",
    "eig_null_z": "Eigenvector null z",
    "degree": "Degree",
    "eigenvector": "Eigenvector",
}


def display_value(value: str) -> str:
    text = str(value).strip()
    if text.lower() in {"", "nan", "none"}:
        return "NA" if text.lower() == "nan" else ""
    if text in CELL_LABELS:
        return CELL_LABELS[text]
    try:
        number = float(text)
    except ValueError:
        return text
    if number.is_integer():
        return str(int(number))
    return f"{number:.3f}"


def table_title(table_id: str) -> str:
    titles = {
        "S2": "Sensitivity of core-non-core differences in null-model-standardised centrality to the core-score threshold",
        "S4": "Project-level pH as an exploratory moderator of the core-centrality association",
        "S18": "Prevalence and abundance adjustment, joint stratified permutation and missing-node sensitivity",
        "S19": "Within-crop project bootstrap of core-centrality associations",
        "S20": "Leave-one-project-out influence diagnostics",
        "S21": "Multi-start Louvain and module-size sensitivity",
    }
    return titles.get(table_id, table_id)
