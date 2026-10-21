#!/usr/bin/env python
"""Compute cross-study prevalence (core score) for every feature."""

from __future__ import annotations

from pathlib import Path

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


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(MATRIX)
    features = [c for c in df.columns if c not in META]
    counts = df[features].fillna(0)

    project_meta = df[["project", "crop"]].drop_duplicates().set_index("project")
    presence = (counts > 0).groupby(df["project"]).any()
    prevalence = presence.mean(axis=0)

    project_crop = df.groupby("project")["crop"].first()
    crop_prev = {}
    within_prev = (counts > 0).groupby(df["project"]).mean()
    is_core_project = within_prev >= 0.70
    crop_core = {}
    for crop in ["maize", "rice", "wheat"]:
        projects = project_crop[project_crop == crop].index
        crop_prev[crop] = presence.loc[projects].mean(axis=0)
        crop_core[crop] = is_core_project.loc[projects].mean(axis=0)

    totals = counts.sum(axis=1).replace(0, pd.NA)
    rel = counts.div(totals, axis=0).fillna(0)
    rel_project = rel.groupby(df["project"]).mean()
    mean_rel = rel_project.mean(axis=0)
    n_samples_present = (counts > 0).sum(axis=0)

    out = pd.DataFrame(
        {
            "feature": features,
            "feature_type": [
                "genus" if f.startswith("g__") else "family" if f.startswith("f__") else "other"
                for f in features
            ],
            "n_projects_present": presence.sum(axis=0).values,
            "prevalence_all": prevalence.values,
            "prevalence_maize": crop_prev["maize"].values,
            "prevalence_rice": crop_prev["rice"].values,
            "prevalence_wheat": crop_prev["wheat"].values,
            "min_crop_prevalence": pd.concat(crop_prev, axis=1).min(axis=1).values,
            "mean_within_project_prevalence": within_prev.mean(axis=0).values,
            "n_core_projects": is_core_project.sum(axis=0).values,
            "core_fraction_maize": crop_core["maize"].values,
            "core_fraction_rice": crop_core["rice"].values,
            "core_fraction_wheat": crop_core["wheat"].values,
            "min_crop_core_fraction": pd.concat(crop_core, axis=1).min(axis=1).values,
            "universal_core_70": (pd.concat(crop_core, axis=1).min(axis=1) >= 0.70).values,
            "n_samples_present": n_samples_present.values,
            "mean_relative_abundance": mean_rel.values,
        }
    )
    out = out.sort_values(
        ["min_crop_core_fraction", "min_crop_prevalence", "mean_relative_abundance"],
        ascending=False,
    )
    out.to_csv(OUT / "core_prevalence.csv", index=False, encoding="utf-8-sig")

    top = out.head(30)
    print(top.to_string(index=False))
    print(f"features={len(out)}")


if __name__ == "__main__":
    main()
