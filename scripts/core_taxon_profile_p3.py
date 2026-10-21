#!/usr/bin/env python
"""Build a taxon-level profile of core status and network roles."""

from __future__ import annotations

from pathlib import Path

import pandas as pd


ROOT = Path(r"D:\CodexWork\mic-re\论文3-core_hub")
OUT = ROOT / "分析输出"


def main() -> None:
    core = pd.read_csv(OUT / "core_prevalence.csv")
    net = pd.read_csv(OUT / "net_centrality_all.csv")
    null = pd.read_csv(OUT / "betweenness_null_lcc_all.csv")
    mod = pd.read_csv(OUT / "module_metrics_long.csv")

    net = net[net["setting"] == "main"]
    net_agg = (
        net.groupby(["estimator", "feature"])[["z", "eigen_z"]]
        .mean()
        .reset_index()
        .pivot(index="feature", columns="estimator", values=["z", "eigen_z"])
    )
    net_agg.columns = [f"{a}_{b}" for a, b in net_agg.columns]
    net_count = net.groupby("feature")["project"].nunique().rename("n_projects_network")

    null = null[null["setting"] == "main"]
    null_agg = (
        null.groupby(["estimator", "feature"])[["btw_null_z", "eig_null_z", "lcc_frac"]]
        .mean()
        .reset_index()
        .pivot(index="feature", columns="estimator", values=["btw_null_z", "eig_null_z", "lcc_frac"])
    )
    null_agg.columns = [f"{a}_{b}" for a, b in null_agg.columns]
    null_count = null.groupby("feature")["project"].nunique().rename("n_projects_null")

    mod_agg = (
        mod.groupby(["estimator", "feature"])[["zi", "pi", "module_density", "module_size"]]
        .mean()
        .reset_index()
        .pivot(index="feature", columns="estimator", values=["zi", "pi", "module_density", "module_size"])
    )
    mod_agg.columns = [f"{a}_{b}" for a, b in mod_agg.columns]
    mod_count = mod.groupby("feature")["project"].nunique().rename("n_projects_module")

    fmap = pd.read_csv(Path(r"D:\CodexWork\mic-re\out_analysis\feature_map.csv"))
    fmap = fmap.set_index("feature")[["level", "total_reads"]]
    phy = pd.read_csv(Path(r"D:\CodexWork\mic-re\out_analysis\feature_phylum.csv"))
    phy = phy.drop_duplicates("feature").set_index("feature")["phylum"]

    out = core.set_index("feature").join([net_agg, net_count, null_agg, null_count, mod_agg, mod_count, fmap, phy])
    out = out.reset_index()
    out = out[out["min_crop_core_fraction"] >= 0.40].copy()
    out = out.sort_values(
        ["min_crop_core_fraction", "mean_relative_abundance"], ascending=False
    )

    keep = [
        "feature",
        "level",
        "phylum",
        "min_crop_core_fraction",
        "prevalence_maize",
        "prevalence_rice",
        "prevalence_wheat",
        "mean_relative_abundance",
        "z_sparcc",
        "z_spearman_clr",
        "z_mb_adj",
        "z_glasso_wi",
        "btw_null_z_sparcc",
        "btw_null_z_spearman_clr",
        "eig_null_z_sparcc",
        "eig_null_z_spearman_clr",
        "zi_sparcc",
        "pi_sparcc",
        "zi_spearman_clr",
        "pi_spearman_clr",
        "n_projects_network",
        "n_projects_null",
    ]
    out = out[[c for c in keep if c in out.columns]]
    out.to_csv(OUT / "core_taxon_profile.csv", index=False, encoding="utf-8-sig")

    lines = [
        "# 核心类群的网络角色画像",
        "",
        "纳入 min_crop_core_fraction ≥ 0.40 的特征；中心性与零模型均取主设置。",
        "",
        "| feature | level | phylum | core min | abundance | SparCC z | CLR z | SparCC btw-null | CLR btw-null | CLR eig-null | SparCC Zi | SparCC Pi |",
        "| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for _, r in out.iterrows():
        lines.append(
            f"| {r['feature']} | {r.get('level','')} | {r.get('phylum','')} | "
            f"{r['min_crop_core_fraction']:.2f} | {r['mean_relative_abundance']:.4f} | "
            f"{r.get('z_sparcc', float('nan')):.2f} | {r.get('z_spearman_clr', float('nan')):.2f} | "
            f"{r.get('btw_null_z_sparcc', float('nan')):.2f} | {r.get('btw_null_z_spearman_clr', float('nan')):.2f} | "
            f"{r.get('eig_null_z_spearman_clr', float('nan')):.2f} | "
            f"{r.get('zi_sparcc', float('nan')):.2f} | {r.get('pi_sparcc', float('nan')):.2f} |"
        )
    (OUT / "core_taxon_profile.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
