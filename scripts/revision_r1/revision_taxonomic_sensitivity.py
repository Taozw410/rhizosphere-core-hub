from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re")
INPUT = ROOT / "paper3_revision_20261222" / "inputs"
OUT = ROOT / "paper3_revision_20261222" / "analysis"


def main() -> None:
    fm = pd.read_csv(INPUT / "feature_matrix.csv")
    meta = pd.read_csv(INPUT / "45_project_covariates_ph.csv")
    crop = meta.set_index("project")["crop"].to_dict()

    summary = []
    all_features = []
    for prefix, label in [("g__", "genus"), ("f__", "family")]:
        features = [column for column in fm.columns if column.startswith(prefix)]
        project_flags = []
        network_z = []
        prevalence_rows = []

        for project, group in fm.groupby("project"):
            counts = group[features].fillna(0).to_numpy(dtype=float)
            prevalence = (counts > 0).mean(axis=0)
            prevalence_rows.append(
                pd.DataFrame(
                    {
                        "project": project,
                        "crop": crop.get(project, ""),
                        "feature": features,
                        "prevalence": prevalence,
                    }
                )
            )
            project_flags.append(
                pd.DataFrame(
                    {
                        "project": project,
                        "crop": crop.get(project, ""),
                        "feature": features,
                        "core_flag": prevalence >= 0.70,
                    }
                )
            )

            keep = (prevalence >= 0.50) & (counts.sum(axis=0) > 0)
            if keep.sum() < 10:
                continue
            x = np.log(counts[:, keep] + 0.5)
            x = x - x.mean(axis=1, keepdims=True)
            ranked = pd.DataFrame(x).rank(axis=0).to_numpy()
            corr = np.corrcoef(ranked, rowvar=False)
            np.fill_diagonal(corr, np.nan)
            abs_corr = np.abs(corr)
            upper = abs_corr[np.triu_indices_from(corr, 1)]
            upper = upper[np.isfinite(upper)]
            if upper.size == 0:
                continue
            threshold = np.quantile(upper, 0.90)
            degree = (abs_corr >= threshold).sum(axis=0).astype(float)
            sd = degree.std(ddof=0)
            if not np.isfinite(sd) or sd == 0:
                continue
            z = (degree - degree.mean()) / sd
            named = np.array(features, dtype=object)[keep]
            network_z.append(
                pd.DataFrame(
                    {
                        "project": project,
                        "feature": named,
                        "degree_z": z,
                    }
                )
            )

        flags = pd.concat(project_flags, ignore_index=True)
        crop_fractions = (
            flags.groupby(["feature", "crop"])["core_flag"]
            .mean()
            .unstack("crop")
            .reindex(columns=["maize", "rice", "wheat"])
        )
        core_score = crop_fractions.min(axis=1).rename("min_crop_core_fraction")

        prev = pd.concat(prevalence_rows, ignore_index=True)
        prevalence_all = (
            prev.groupby("feature")["prevalence"]
            .mean()
            .rename("prevalence_all")
        )

        net = pd.concat(network_z, ignore_index=True)
        feature_mean = (
            net.groupby("feature")["degree_z"]
            .agg(mean_degree_z="mean", n_projects="count")
            .join(core_score)
            .join(prevalence_all)
            .dropna(subset=["mean_degree_z", "min_crop_core_fraction"])
        )
        stable = feature_mean[
            (feature_mean["n_projects"] >= 10)
            & (feature_mean["prevalence_all"] >= 0.50)
        ].copy()
        stable.insert(0, "taxonomic_level", label)
        rho = stable[["min_crop_core_fraction", "mean_degree_z"]].corr(
            method="spearman"
        ).iloc[0, 1]
        summary.append(
            {
                "taxonomic_level": label,
                "n_features_total": len(features),
                "n_projects_networked": net["project"].nunique(),
                "n_features_tested": len(stable),
                "rho_core_degree": rho,
            }
        )
        all_features.append(stable)

    pd.DataFrame(summary).to_csv(
        OUT / "revision_taxonomic_level_summary.csv", index=False
    )
    pd.concat(all_features, ignore_index=True).to_csv(
        OUT / "revision_taxonomic_level_feature_summary.csv", index=False
    )
    print(pd.DataFrame(summary).to_string(index=False))


if __name__ == "__main__":
    main()
