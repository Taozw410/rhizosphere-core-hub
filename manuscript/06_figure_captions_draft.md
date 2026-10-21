# Figure and table captions (draft, 2026-10-21)

## Fig. 1. Cross-study core fractions of the strongest resolved rhizosphere features.

Crop-specific core fractions for the 12 resolved features with the highest minimum crop-level core fraction. A project-level core flag required within-project prevalence >= 70%; the crop-level fraction is the proportion of projects of that crop carrying the flag. Green, maize; blue, rice; orange, wheat; black squares, the minimum across the three crops (the cross-study core score). The unassigned taxonomic bucket is omitted. n = 45 projects (15 per crop).

## Fig. 2. Raw and confounder-adjusted associations between core score and centrality.

(A) Spearman's rank correlation (rho) between the cross-study core score and mean degree centrality for four network estimators and six settings. The panel is descriptive; no significance symbols are shown. (B) Rank-residual partial Spearman correlation after controlling cross-study prevalence and mean relative abundance. Asterisks indicate Freedman-Lane permutation p < 0.05 using 9,999 permutations; exact values are in Table S18. The primary setting used a within-project prevalence threshold of 50% and retained the top 10% of non-diagonal candidate pairs ranked by absolute weight. Networks were matched across estimators within each setting. The number of analysed features ranged from 101 to 189 across settings and from 141 to 146 across estimators in panel B. SparCC and CLR-Spearman estimate co-variation; MB and GLasso estimate conditional dependence.

## Fig. 3. Core score and degree-preserving null centrality across six settings.

Feature-level Spearman's rank correlation between core score and betweenness null z (A) or eigenvector null z (B). Null z was computed within the largest connected component using 20 degree-preserving rewired graphs and summarised as a median/MAD robust z score capped at plus or minus 10. Cells are descriptive raw correlations; confounder-adjusted partial correlations and their permutation p values are reported in Table S18. The number of analysed features ranged from 23 to 187 across cells. Negative betweenness rho indicates that higher core scores are associated with lower betweenness null z; positive eigenvector rho indicates the opposite. The figure describes relative ranking, not absolute position relative to the null.

## Fig. 4. Core and non-core features relative to degree-preserving nulls.

Mean betweenness null z (left) and eigenvector null z (right) for core (red; core score >= 0.40) and non-core (blue) features in the primary setting. Bars show feature-level means; vertical lines show 95% percentile bootstrap confidence intervals based on 5,000 resamples of features. Core and non-core categories contained 19 and 216-235 features, depending on estimator. Positive values indicate centrality above the degree-matched null. The figure separates absolute null position from the core-versus-non-core contrast. Pairwise tests are reported in Table 2; feature resampling does not remove dependence among features from the same project.

## Fig. 5. Core score and continuous module-position metrics.

Cell text shows the raw Spearman rho and the rho adjusted for prevalence, mean relative abundance and log module size. Zi is within-module degree z score, Pi is the participation coefficient, Density is within-module edge density and Mean |r| is the mean absolute association over all off-diagonal feature pairs in a module. Louvain community detection used 20 fixed seeds at resolution = 1; the maximum-modularity partition was retained. Negative associations were converted to absolute weights, producing unsigned association modules. Zi and Pi used unweighted degree. Values are shown for 141-146 features per estimator. These are continuous associations; no Zi-Pi role thresholds or hub/connector classifications were applied.

## Fig. 6. Stable brokers are rare non-core features.

Stable-broker score, defined from the mean betweenness percentile across setting-by-estimator combinations and penalised by its standard deviation, plotted against cross-study core score. Red points are the 18 candidate stable brokers; dark red points meet the strict definition; blue points are core features (core score >= 0.40); grey points are other features. Candidate brokers were non-core and low abundance. FAPROTAX annotated only one of the 18 candidates. The candidate set depends on the stated threshold grid and does not establish keystone function.

## Table 1. Raw core-degree associations across estimators and settings.

Values are Spearman's rank correlations between the cross-study core score and mean degree z across features. Columns are the six matched network settings (depth >= 3,000 reads; lambda.min.ratio = 0.1; primary; no rare-taxa filter; prevalence 15%; prevalence 40%). Raw coefficients are descriptive; confounder-adjusted partial associations and inferential p values are reported in Table S18. Feature counts range from 101 to 189.

## Table 2. Core versus non-core centrality relative to degree-preserving nulls.

For each estimator and centrality metric, the table reports the feature-level mean null z in core and non-core groups, the mean difference (core minus non-core), a 95% percentile bootstrap confidence interval and a two-sided bootstrap p value. Core was defined as core score >= 0.40. Null z was computed within the largest connected component using 20 degree-preserving null graphs. Resampling units were features, not projects. Positive values indicate centrality above the degree-matched null; negative values indicate below it.

## Table 3. Candidate stable brokers.

Top 12 of the 18 candidate stable brokers. A candidate required at least 12 setting-by-estimator combinations, mean percentile rank >= 0.75 and top-20% rank in at least half of the combinations. The strict definition required at least 16 combinations, mean rank >= 0.80 and minimum rank >= 0.50. Core score is the minimum crop-level fraction of projects with a project-level core flag. Full results are provided in Tables S8-S10.

## Supplementary figures and tables

- Fig. S1. Role space of core taxa: betweenness null z versus eigenvector null z in CLR-Spearman networks, coloured by core score.
- Fig. S2. Core-score threshold sensitivity of the core versus non-core null-z differences (0.30 and 0.40; 0.50 and 0.60 underpowered).
- Fig. S3. Per-project core-hub Fisher z versus soil pH, with measured and SoilGrids-filled values distinguished.
- Table S0. BioProject accessions and sample counts.
- Table S1. Nine-setting core-hub sensitivity grid and six paired estimator settings.
- Table S2. Sensitivity of null-model-standardised centrality differences to the core-score threshold.
- Table S3. Project-level covariate regression with 95% coefficient intervals.
- Table S4. Project-level pH moderator models, coefficient intervals and tertile summaries.
- Table S5. Project-level field and primer covariates.
- Table S6. Core versus non-core null-z summaries and differences.
- Table S7. Taxon-level core and network profiles.
- Table S8. Stable-broker scores and candidate classifications.
- Table S9. FAPROTAX annotation of candidate stable brokers.
- Table S10. Phylum enrichment of candidate stable brokers.
- Table S11. Network density by estimator.
- Table S12. Rank-based core-by-estimator interaction.
- Table S13. Project and feature random-intercept interaction with Benjamini-Hochberg correction.
- Table S14. Stable-broker threshold grid and Jaccard overlap.
- Table S15. Within-study split-half reproducibility.
- Table S16. Held-out crop validation.
- Table S17. Alternative null models.
- Table S18. Prevalence and abundance adjustment, joint stratified permutation and missing-node sensitivity.
- Table S19. Within-crop project bootstrap.
- Table S20. Leave-one-project-out diagnostics.
- Table S21. Multi-start Louvain and module-size sensitivity.
