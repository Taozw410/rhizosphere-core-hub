#!/usr/bin/env python
"""Write the paper-3 number-to-source ledger."""

from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re") / "论文3-core_hub"

TEXT = r'''# 论文3 结论—数字—唯一来源（2026-10-21）

| 结论 | 关键数字 | 唯一来源 |
| --- | --- | --- |
| 数据基础 | 45 项目；1,219 样本；2,025 特征 | out_analysis/feature_space_report.md、analysis_summary.md |
| 网络层级 | 72 配对网络；144 个单研究网络实例；33 个 pair cluster；28 个实际项目 | 分析输出/analysis_scope_counts.csv |
| 严格 core | universal core 仅 unassigned；Sphingomonas 0.60；Gemmatimonadaceae/Gemmatimonas/Ellin6067/Nitrospira 0.533 | 分析输出/core_prevalence.csv |
| core 与混杂 | analyzed features 中 core–prevalence rho=0.676，core–abundance rho=0.628 | 分析输出/core_confounding_correlations.csv |
| 原始 core–degree | 六设置：SparCC 0.395–0.590；CLR-Spearman 0.209–0.329；MB 0.210–0.341；GLasso 0.092–0.347 | 分析输出/core_hub_net_settings.csv |
| 控制 prevalence、abundance 后 partial rho | SparCC degree 0.209 (p=0.0124)、eigen 0.206 (p=0.0146)；CLR degree 0.183 (p=0.0272)、eigen 0.154 (p=0.0633)；MB/GLasso 接近 0 | 分析输出/partial_core_hub_freedman_lane.csv |
| 联合分层置换 | 23 个 prevalence×abundance 联合层；SparCC degree/eigen 0.474/0.452；CLR 0.284/0.274 | 分析输出/joint_prevalence_abundance_permutation.csv |
| Core × estimator 交互（feature random intercept） | degree χ²=90.602；eigen χ²=85.345；均 df=3、p<0.001 | 分析输出/core_estimator_interaction_results.csv |
| Rank interaction | degree χ²=28.115；eigen χ²=17.547 | 分析输出/core_estimator_rank_interaction_results.csv |
| Project + feature random intercept | degree χ²=39.401；eigen χ²=32.859；BH 后 SparCC 仍大于其余 | 分析输出/project_random_interaction_results.csv |
| Missing-node sensitivity | present-only vs zero-imputed 最大 rho 差 0.033 | 分析输出/missing_node_sensitivity.csv |
| Project bootstrap | 2,000 次；原始 core–degree 95% CI 均 >0 | 分析输出/project_bootstrap_core_hub_summary.csv |
| Leave-one-project-out | 45 次；最大绝对改变 0.074 | 分析输出/leave_one_project_out_summary.csv |
| Null-z raw association | CLR betweenness 六设置均负、eigen 六设置均正；四估计器主设置见文件 | 分析输出/core_hub_null_lcc_settings.csv |
| Null-z confounder adjusted | CLR betweenness 3/6、eigen 4/6 达 p<0.05 | 分析输出/null_partial_confounding.csv |
| Core vs non-core | CLR btw difference −0.7835 (p=0.0004)；CLR eig +0.3738 (p=0.004)；MB btw −0.227 (p=0.0036) | 分析输出/core_null_group_diff.csv |
| Alternative nulls | configuration CLR btw −0.372 (p=0.001998)、eig 0.359 (p=0.001998)；G(n,m) CLR eig 0.359 (p=0.020979) | 分析输出/alternative_null_results.csv |
| Module analysis | 20 seeds、resolution=1、max modularity；SparCC adjusted Zi 0.222 (p=0.0064)、Pi 0.214 (p=0.0112) | 分析输出/core_module_metrics_multistart.csv、module_multistart_summary.md |
| Stable brokers | strict 2；candidate 18；max core 0.133；max abundance 0.0010；FAPROTAX 1/18 | 分析输出/stable_broker_taxa.csv、stable_broker_functional_annotation.md |
| Within-study split-half | degree 0.327；eigen 0.322；betweenness 0.118 | 分析输出/within_study_split_half.md |
| Held-out crop | maize −0.134 (p=0.030)；rice 0.076 (p=0.414)；wheat −0.115 (p=0.420) | 分析输出/heldout_crop_validation.md |
| Design covariates | system、region、depth、n_features 均 p≥0.151 | 分析输出/core_hub_covariate_regression.csv |
| pH moderator | n=27；5 measured / 22 SoilGrids；adjusted pH beta −0.021 到 +0.030；all p≥0.453 | 分析输出/core_hub_ph_moderator.csv |
'''


def main() -> None:
    path = ROOT / "分析输出" / "paper3_number_source.md"
    path.write_text(TEXT, encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
