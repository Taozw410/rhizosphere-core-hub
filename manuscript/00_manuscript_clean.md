# Abstract (draft, 2026-10-21)

**Title.** Core status and network centrality in rhizosphere microbiomes: an estimator-dependent association partly explained by prevalence and abundance across 45 studies

**Abstract.** Rhizosphere core taxa are often treated as ecological backbone taxa and, by extension, as network hubs or brokers. We tested whether cross-study core status predicts network centrality across 45 public rhizosphere 16S projects of maize, rice and wheat (15 projects per crop; 1,219 samples; 2,025 features). Core score was the minimum crop-level fraction of projects in which a feature reached 70% within-project prevalence. We compared SparCC, CLR-Spearman, Meinshausen-Bühlmann (MB) and graphical lasso (GLasso) networks across six settings and used degree-preserving nulls. Only the unassigned taxonomic bucket met the strict universal-core definition; the strongest resolved candidates were Sphingomonas (0.60) and Gemmatimonas, Gemmatimonadaceae, Ellin6067 and Nitrospira (0.53). Raw associations between core score and degree were estimator-dependent (SparCC rho 0.395-0.590; CLR-Spearman 0.209-0.329; MB 0.210-0.341; GLasso 0.092-0.347). Among analysed features, core score correlated with prevalence (rho = 0.676) and mean relative abundance (rho = 0.628). After controlling both, partial associations were weak for SparCC (degree rho = 0.209, p = 0.012; eigenvector rho = 0.206, p = 0.015) and CLR-Spearman (0.183, p = 0.027; 0.154, p = 0.063), and close to zero for MB and GLasso. A formal core-by-estimator interaction remained after adding prevalence and abundance covariates (degree chi-square = 90.602; eigenvector chi-square = 85.345; both p < 0.001). Core features were above degree-matched nulls in absolute betweenness, but non-core features were further above the null in CLR-Spearman and MB networks. Eighteen candidate stable brokers were identified; all were non-core and low abundance, and FAPROTAX annotated only one. No statistically significant association was detected with project-level pH, but only five of the 27 regression projects had measured pH. Core status should not be used as a proxy for broker-like centrality, and network conclusions depend jointly on prevalence, abundance and the estimator.

**Keywords.** rhizosphere microbiome; core taxa; network centrality; prevalence; compositional data; co-occurrence network; maize; rice; wheat


# Introduction (draft, 2026-10-21)

Rhizosphere microbial communities are assembled from regional species pools under host, soil and management filters. Comparative studies have shown that maize, rice and wheat recruit distinct rhizosphere communities (Peiffer et al. 2013; Ding et al. 2019; Favela et al. 2021), and macroecological analyses have begun to relate these patterns to host, climate and soil context (Brunel et al. 2020). Within this literature, a subset of taxa is often called the core rhizosphere microbiome because it is widespread across samples or sites. Core status is sometimes then treated as evidence that a taxon also has a central role in a co-occurrence network or in community function.

Four concepts need to remain separate. Core describes occupancy: a feature is common enough across samples or studies to belong to the persistent community pool. Hub describes network topology: a node has high degree or high eigenvector centrality. Broker describes a path-based position: a node has high betweenness relative to a degree-matched null. Keystone describes a functional or dynamical effect on community structure or function that is disproportionate to abundance. The present study measures core status and several topological metrics. It does not measure removal sensitivity, stable-isotope incorporation, gene expression or any other functional criterion required to identify a keystone taxon.

Co-occurrence networks are widely used to move from taxonomic inventories to community structure, but their interpretation has three limitations. First, co-occurrence is not evidence of ecological interaction because shared environmental responses, compositional constraints and technical artefacts can generate edges (Faust & Raes 2012; Blanchet et al. 2020; Röttjers & Faust 2018). Second, network inference depends on the quantity being estimated: SparCC and CLR-Spearman summarise co-variation, whereas MB and GLasso estimate sparse conditional-dependence structures (Friedman & Alm 2012; Kurtz et al. 2015; Weiss et al. 2016; Hirano & Takemoto 2019). Third, a hub is a topological description, whereas a keystone is a dynamical claim, and the two need not coincide (Berry & Widder 2014; Banerjee et al. 2018). Cross-study synthesis adds a fourth problem: prevalence and abundance can jointly influence both core classification and the probability that a feature enters a network.

It therefore remains unclear whether cross-study core status predicts network centrality, whether any such association persists after controlling prevalence and abundance, and whether the answer differs among centrality metrics and network estimators. We address these questions using 45 public rhizosphere 16S projects of maize, rice and wheat (15 per crop; 1,219 samples), reprocessed into one genus-level feature space. We define a graded cross-study core score, compare four network estimators under a paired design, use degree-preserving and alternative nulls, and evaluate project-level covariates. We distinguish degree, eigenvector centrality and betweenness because a taxon can be well connected, embedded within a cohesive module, or important for shortest paths without occupying all three positions.


# Results (draft, 2026-10-21)

## 3.1 The strict core is sparse and threshold-dependent

We analysed 45 public rhizosphere 16S projects of maize, rice and wheat (15 projects per crop; 1,219 samples), reprocessed into one feature space of 2,025 genus-level or family-level features. A feature received a within-project core flag when its prevalence in that project was at least 70%. The crop-level core fraction was the proportion of projects of a crop carrying that flag, and the cross-study core score was the minimum fraction across maize, rice and wheat. At the strict universal-core definition (core score >= 0.70), only the unassigned taxonomic bucket qualified. Because this bucket is a taxonomic artefact, it was excluded from biological interpretation. The strongest resolved candidates were Sphingomonas (score 0.60) and Gemmatimonadaceae, Gemmatimonas, Ellin6067 and Nitrospira (0.53; Fig. 1).

The sparsity of the strict core did not justify a binary classification. In the CLR-Spearman sensitivity grid, relaxing the within-project prevalence threshold from 70% to 50% and 30% changed the raw core-degree association from rho = 0.214-0.317 (p = 0.062-0.198) to 0.199-0.335 (p = 0.008-0.092) and 0.408-0.435 (p < 0.001), respectively (Table S1). Crop-specific associations were weaker (maize rho = 0.201, p = 0.213; rice rho = 0.152, p = 0.480), and wheat had fewer than 20 stable features for this comparison. We therefore retained the continuous core score rather than treating core status as a binary trait.

## 3.2 Core-centrality associations are estimator-dependent and partly confounded

The formal cross-estimator analysis used 72 paired subsample networks derived from 33 study-pair clusters. These represented 144 single-study network instances and 28 unique projects. Within a setting, all four estimators were applied to the same matched feature set and samples; networks were therefore paired across estimators but not independent across projects. Each feature participated in a median of 16 networks (range 10-28), depending on estimator. Degree was standardised within each network as a z score, and a feature's mean centrality was calculated across networks in which it was present. Missing nodes were not assigned zero centrality in the primary analysis.

Raw associations between core score and degree were positive for every estimator but differed in magnitude across the six settings (Fig. 2A; Table 1): SparCC rho = 0.395-0.590, CLR-Spearman rho = 0.209-0.329, MB rho = 0.210-0.341 and GLasso rho = 0.092-0.347. These raw coefficients cannot be interpreted as independent effects of core status. Among the 141-146 analysed features, core score correlated with cross-study prevalence (Spearman rho = 0.676) and mean relative abundance (rho = 0.628). Prevalence and abundance were themselves strongly correlated (rho = 0.628).

After rank-residual partialling of prevalence and abundance, the associations became smaller (Fig. 2B; Table S18). Partial rho remained positive for SparCC degree (0.209, Freedman-Lane p = 0.012) and eigenvector centrality (0.206, p = 0.015), and for CLR-Spearman degree (0.183, p = 0.027); CLR-Spearman eigenvector centrality was weaker (0.154, p = 0.063). MB and GLasso were close to zero (absolute partial rho <= 0.058; all p >= 0.494). A joint prevalence-by-abundance stratified permutation produced the same ordering: SparCC degree and eigenvector rho were 0.474 and 0.452 (p = 0.004 and 0.009), CLR-Spearman values were 0.284 and 0.274 (p = 0.008 and 0.018), and MB and GLasso remained non-significant (p >= 0.210).

A formal interaction model included prevalence, abundance and the number of contributing projects as covariates. The core-by-estimator interaction remained for degree (likelihood-ratio chi-square = 90.602, df = 3, p < 0.001) and eigenvector centrality (chi-square = 85.345, df = 3, p < 0.001). Estimated degree slopes were 1.434 for SparCC, 0.770 for CLR-Spearman, 0.546 for MB and 0.524 for GLasso; eigenvector slopes were 1.180, 0.626, 0.431 and 0.296, respectively. A rank-based model removed density-scale differences and retained the interaction (degree chi-square = 28.115; eigenvector chi-square = 17.547; both p < 0.001). A hierarchical model with project and feature random intercepts also retained it (degree chi-square = 39.401; eigenvector chi-square = 32.859; both p < 0.001). After Benjamini-Hochberg correction of pairwise slope contrasts, SparCC had a steeper core association than every other estimator for both centralities. CLR-Spearman differed from GLasso for eigenvector centrality (adjusted p = 0.034), but not from MB or GLasso for degree. The robust contrast is therefore correlation-based SparCC versus the conditional-dependence estimators, not a fully ordered ranking of all four methods.

The raw association was not driven by one project. In 2,000 within-crop project bootstraps that recomputed the core score after resampling, the 95% percentile intervals for the raw core-degree correlation were positive for every estimator (SparCC 0.279-0.527; CLR-Spearman 0.067-0.339; MB 0.044-0.308; GLasso 0.057-0.339; Table S19). Leave-one-project-out estimates remained in the same direction in all 45 fits; the largest absolute change from the full-corpus estimate was 0.074 (Table S20). These checks establish stability across projects, not independence from prevalence or abundance. Changing the missing-node rule also had little effect on the raw coefficient: present-only versus zero-imputed values differed by at most 0.033 across estimators (Table S18).

## 3.3 Degree-preserving nulls separate absolute from relative brokerage

We next asked whether core features occupied positions beyond those expected from degree. Betweenness and eigenvector centrality were evaluated within the largest connected component (LCC) against 20 degree-preserving rewired graphs. In CLR-Spearman networks, the raw rank association with core score was negative for betweenness in all six settings and positive for eigenvector centrality in all six. After controlling prevalence and abundance, betweenness remained negative in all six settings but reached p < 0.05 in three; eigenvector remained positive in all six and reached p < 0.05 in four (Table S18). The direction was therefore reproducible, whereas its statistical support varied with setting and confounding adjustment. SparCC, MB and GLasso did not show a comparably consistent adjusted pattern.

Absolute null position differed from relative ranking. Core features had positive betweenness null z in every estimator (SparCC 2.027, CLR-Spearman 2.003, MB 0.396, GLasso 1.711), indicating that they were more betweenness-central than degree-matched null graphs (Fig. 4; Table 2). Non-core features were, however, further above the null in CLR-Spearman (2.786; difference -0.784, 95% bootstrap CI -1.100 to -0.466, p < 0.001) and MB (0.623; difference -0.227, 95% CI -0.376 to -0.084, p = 0.004). The core-non-core difference was not detected in SparCC (+0.107, 95% CI -0.194 to 0.414, p = 0.482) or GLasso (-0.251, 95% CI -0.773 to 0.328, p = 0.372). For eigenvector centrality, core features were higher than non-core features in CLR-Spearman (+0.374, 95% CI 0.131 to 0.630, p = 0.004) and MB (+0.165, 95% CI 0.024 to 0.311, p = 0.026).

Alternative nulls were consistent with a cautious interpretation. Under a configuration-model null, the raw CLR-Spearman pattern remained (betweenness rho = -0.372, p = 0.002; eigenvector rho = 0.359, p = 0.002). Under a density-matched G(n,m) null, only the CLR-Spearman eigenvector association remained (rho = 0.359, p = 0.021). SparCC betweenness was not robust under either alternative null. The core threshold comparison retained the expected direction at core-score cutoffs of 0.30 and 0.40; only five and one feature remained at 0.50 and 0.60, respectively, and those comparisons were underpowered (Table S2). We therefore describe the CLR-Spearman pattern as suggestive and metric-specific, not as evidence that core features are ecological brokers.

## 3.4 Module position is continuous and sensitive to confounding and module size

Louvain community detection was run from 20 fixed seeds at resolution 1, and the maximum-modularity partition was retained for each network. Partitions were not fully stable across seeds, especially in correlation networks, so we did not impose Zi-Pi role thresholds or classify taxa as module hubs or connectors. Negative associations were converted to absolute weights before module detection; MB and GLasso retained their native binary adjacency. Zi and Pi were calculated from unweighted degree. Mean absolute within-module correlation was calculated over all off-diagonal feature pairs in a module, not only over retained edges.

At the feature level, SparCC produced the clearest raw module-position signal: core score was associated with higher within-module degree z score (rho = 0.493), participation coefficient (rho = 0.396) and within-module density (rho = 0.343; Fig. 5). After controlling prevalence, abundance and log module size, the Zi and Pi associations remained positive but smaller (rho = 0.222 and 0.214; p = 0.006 and 0.011), whereas the density association weakened (rho = 0.137, p = 0.095). MB showed a modest size-adjusted density association (rho = 0.161, p = 0.044). No size-adjusted Zi or Pi association was detected for CLR-Spearman, MB or GLasso (p >= 0.186). At the module level, correlations between a module's mean core score and its density or mean absolute within-module correlation were estimated within networks and bootstrapped over projects; all 95% intervals included zero after controlling module size (Table S21). The module analysis therefore does not support a categorical claim that core features are module hubs or connectors.

## 3.5 Stable brokers are rare, non-core and functionally unresolved

We defined a stable-broker score from the betweenness null z ranks across six settings and four estimators. A candidate had to be present in at least 12 setting-by-estimator combinations, have a mean percentile rank of at least 0.75 and fall in the top 20% in at least half of those combinations. A stricter definition required at least 16 combinations, a mean rank of at least 0.80, a minimum rank of at least 0.50 and the same top-20% requirement.

Only two features met the strict definition: Kutzneria and Azohydromonas. The candidate set contained 18 features. All 18 were non-core (maximum core score 0.133), and all were low abundance (maximum mean relative abundance 0.0010; Fig. 6; Table 3). The candidate set was not phylum-specific and included Actinobacteriota, Proteobacteria, Bacteroidota, Planctomycetota, Firmicutes, Acidobacteriota, Crenarchaeota and Myxococcota. Small changes in the combination count, rank threshold or top-20% fraction retained 18 of 18 candidates, with Jaccard overlaps of 0.83-0.90; stricter definitions reduced the set to 11 or two features (Table S14).

FAPROTAX assigned a function to only one of the 18 candidates (Actinosynnema pretiosum, nitrate reduction), whereas the remaining 17 were unannotated. The sparse functional coverage prevents assignment of these candidates to a common guild. Literature-based ecology suggests a mixture of nitrogen-cycle, polymer-degrading, secondary-metabolite-producing and spore-forming taxa, but these annotations are hypotheses for follow-up rather than evidence of function in this corpus.

## 3.6 Within-study and held-out validation bound the result

Within-study split-half validation showed moderate reproducibility for degree (mean rho = 0.327) and eigenvector centrality (0.322), but weak reproducibility for betweenness (0.118). Top-20% overlap was also low for betweenness (mean Jaccard = 0.149; Table S15). Broker rankings from one network are therefore noisy even within the same study.

Core scores defined in two crops did not generalise positively to broker ranks in the held-out crop (maize: rho = -0.134, p = 0.030; rice: rho = 0.076, p = 0.414; wheat: rho = -0.115, p = 0.420; Table S16). This is a held-out-project analysis within the 45-project corpus, not an independent external cohort. The stable-broker list is therefore a corpus-level candidate set, not a portable cross-crop keystone list.

## 3.7 Design covariates and pH do not explain the estimator dependence

Project-level regressions used each project-by-estimator core-hub Fisher z as the response (n = 27 per model). System type, primer region, sequencing depth and network size were not associated with the response after adjustment (all p >= 0.151; Table S3). Depth was correlated with network size (r = 0.570), and its apparent association weakened after including network size. These covariates were weakly associated with one another (system type by primer region, Cramer's V = 0.121; crop by primer region, Cramer's V = 0.161).

Measured pH was available for seven of 45 projects; the remaining values came from the nearest valid SoilGrids pixel. Measured and modelled values agreed only moderately (n = 7; mean difference -0.05 pH units, SD 0.86, Pearson r = 0.430). In the project-level regression subset, five of 27 projects had measured pH and 22 used SoilGrids. Adjusted pH coefficients ranged from -0.021 to +0.030, all 95% confidence intervals included zero and all p values were >= 0.453; the partial R-squared for pH ranged from <0.001 to 0.026 (Table S4). No statistically significant association was detected between project-level pH and the analysed effect sizes, but the small number of measured values limits precision.

## 3.8 Summary of the evidence

The strict core was sparse and threshold-dependent. Raw core-centrality associations were positive, but prevalence and abundance explained part of the association, and the residual signal was concentrated in SparCC and, for degree, CLR-Spearman. MB and GLasso showed little conditional association. Core features were above degree-matched nulls in absolute betweenness, yet non-core features were more extreme in several networks. The module analysis yielded continuous, size-sensitive associations rather than discrete roles. Candidate stable brokers were rare, non-core features, but functional evidence was sparse and cross-crop transportability was not established.


# Discussion (draft, 2026-10-21)

## 4.1 Core status is an occupancy axis, not a centrality phenotype

Core taxa are often treated as the ecological backbone of a microbiome because they are widespread and abundant. Our results show why that description should not be converted automatically into a topological role. At the strict definition, only the unassigned taxonomic bucket was universally present, and even the strongest resolved candidates reached a minimum crop-level core fraction of only 0.53-0.60. More importantly, the raw association between core score and centrality was reduced after controlling prevalence and abundance. The remaining association was estimator-dependent and generally weak.

This result separates four questions that are sometimes collapsed into the word hub. Occupancy asks how often a feature is present. Degree asks how many associations it has. Eigenvector centrality asks whether it is connected to otherwise well-connected nodes. Betweenness asks whether it lies on many shortest paths. A taxon can score highly on one and not another, and none of these metrics establishes a disproportionate functional effect. Keystone status requires removal, addition, stable-isotope, metagenomic or other functional evidence that was not collected here.

## 4.2 Prevalence, abundance and estimator jointly define the comparison

The strong raw correlations in SparCC networks should not be read as evidence that SparCC recovers a more real ecological role than MB or GLasso. The methods estimate different quantities. SparCC and CLR-Spearman summarise co-variation; MB and GLasso estimate conditional dependence after accounting for the other features in the model. A core feature can co-vary strongly with many features because it is prevalent or abundant without being a strong conditional dependency. The formal core-by-estimator interaction therefore describes an inferential dependence, not a ranking of estimators by ecological truth.

The confounding analysis sharpens this point. Core score correlated with prevalence (rho = 0.676) and abundance (rho = 0.628) among analysed features. The raw core-degree relationship was stable across project bootstraps and leave-one-project-out fits, but that stability does not remove the shared source of variation. After partialling prevalence and abundance, only weak positive associations remained for SparCC and CLR-Spearman degree; MB and GLasso were close to zero. The joint stratified permutation produced the same ordering. An analysis that reports only the raw correlation would therefore overstate the case for core features as hubs.

## 4.3 Absolute and relative centrality answer different questions

Degree-preserving nulls revealed a second interpretive boundary. Core features had positive betweenness null z in every estimator, so they were above the degree-matched expectation in absolute terms. Yet non-core features were further above the null in CLR-Spearman and MB. A negative rank correlation between core score and betweenness null z therefore does not mean that core features lie below the null. It means that other features are even more extreme. We report both the group means and the core-versus-non-core difference to prevent this distinction from being lost.

The null pattern was also sensitive to confounding and null specification. In CLR-Spearman networks, the direction of lower betweenness and higher eigenvector centrality was consistent across settings, but adjusted statistical support varied: three of six settings for betweenness and four of six for eigenvector. The raw CLR eigenvector pattern survived both configuration and density-matched nulls, whereas the betweenness pattern survived only the configuration null. We therefore treat the CLR pattern as suggestive of module embedding rather than as a stable broker phenotype. The module analysis is consistent with this caution: feature-level Zi and Pi associations were reduced after controlling module size, and module-level density or within-module correlation was not clearly associated with mean core score.

## 4.4 Rare brokers are candidates, not keystones

The stable-broker analysis provides a positive but deliberately limited result. Eighteen features occupied high betweenness ranks across many settings and estimators; none was core, and all were low abundance. FAPROTAX assigned a function to only one candidate, and literature annotations suggested several different ecological strategies rather than a single guild. The candidate list is useful because it converts a network index into testable hypotheses, but it is not evidence that these taxa control rhizosphere function. Betweenness was only weakly reproducible in split-half networks, and core scores from two crops did not predict broker ranks in the third. Any follow-up should therefore treat the list as corpus-level and prioritise experimental or metagenomic discrimination among candidates.

## 4.5 Environmental and design context

System type, sequencing depth and primer region did not explain the estimator dependence in the project-level regressions. Soil pH was available as measured values for only seven of 45 projects; in the regression subset, five of 27 values were measured. No statistically significant pH association was detected, but the confidence intervals do not exclude modest effects, and SoilGrids values are model predictions rather than site measurements. The pH analysis is therefore exploratory and should not be described as evidence that pH has no ecological effect.

## 4.6 Limitations and implications

The study has five main boundaries. First, the feature space is genus-level where resolved and family-level otherwise; 16S data cannot identify species or strains. Second, the 45 projects are a convenience sample of public data, not a random sample of global rhizosphere soils. Third, several networks were fragmented, especially GLasso, so LCC-based betweenness and eigenvector estimates have unequal precision across estimators. Fourth, Louvain partitions varied across random starts and negative edges were converted to absolute association weights; module results are therefore descriptive and should not be used for Zi-Pi role classification. Fifth, the functional annotation is sparse and the held-out crop analysis is internal to the corpus rather than an external cohort.

## 4.7 Conclusion

Across 45 rhizosphere studies, core status was positively associated with degree in raw analyses, but a substantial part of that association was shared with prevalence and abundance. After adjustment, the evidence was weak and concentrated in correlation-based networks. Core features were above degree-matched nulls in absolute betweenness, but they were not generally more broker-like than non-core features. Stable brokers were rare, low-abundance, non-core candidates with unresolved function. Core and keystone are not interchangeable, and neither is a network hub. Network analyses should report the estimator, the node set, the missing-node rule, confounding control and the centrality metric before assigning ecological roles.


# Methods (draft, 2026-10-21)

## 5.1 Data and feature space

We used 45 public rhizosphere 16S projects of maize (Zea mays), rice (Oryza sativa) and wheat (Triticum aestivum), 15 projects per crop. Projects were selected from a larger public-data screen and reprocessed through one pipeline: cutadapt 5.2 for primer removal where needed, DADA2 1.38.0 for denoising and paired-end merging, and SILVA 138.1 assignTaxonomy for taxonomic assignment. The final matrix contained 1,219 samples and 2,025 features, with genus-level names where resolved, family-level fallback names otherwise, and one unassigned bucket. Samples were retained if they contained at least 1,000 bacterial reads in the feature space. Accessions are listed in Table S0.

For each project, we recorded system type (field, pot/greenhouse, growth chamber or mixed), median bacterial read depth, primer region and soil pH. System type was taken from the BioProject description or linked publication. Primer region was assigned from recovered primer sequences where available and from the modal amplicon length otherwise. Soil pH was taken from measured values when available and from the nearest valid SoilGrids 250 m pixel otherwise.

## 5.2 Cross-study core score

Feature refers to a genus-level or family-level taxon; core taxon is used only where the taxonomic level is clear. For feature i and project j, within-project prevalence p_ij was the fraction of samples in project j with at least one read of feature i. The feature received a project-level core flag if p_ij >= 0.70. For crop c, the crop-core fraction f_ic was the fraction of projects of crop c in which feature i carried the flag. The cross-study core score was

core_i = min(f_i,maize, f_i,rice, f_i,wheat).

The strict universal core required core_i >= 0.70. We also evaluated within-project prevalence thresholds of 0.30, 0.50 and 0.70 and core-score cutoffs of 0.30, 0.40, 0.50 and 0.60. Mean relative abundance was calculated by converting each sample to relative abundance, averaging within project and then across projects.

## 5.3 Network construction and centrality aggregation

For the first-pass CLR-Spearman analysis, counts were transformed as

CLR(x_i) = log(x_i + 0.5) - mean_j log(x_j + 0.5).

Spearman correlations were calculated on CLR values, and edges were retained when their absolute weight was in the top 10% of all non-diagonal candidate pairs. This produced analysable networks for 43 of 45 projects; one project had only eight features at 50% prevalence and one had only four samples.

For each network, degree k_i was standardised as

z_i = (k_i - mean(k)) / sd(k),

where the mean and standard deviation were taken across nodes in that network. A feature's mean degree centrality was the arithmetic mean of its within-network degree z scores over the networks in which the feature was present. Missing nodes were not assigned a zero in the primary analysis. Features contributed to a median of 16 networks (range 10-28), depending on estimator. We repeated the main comparison using present-only and zero-imputed values; the largest change in the raw core-degree coefficient was 0.033.

Eigenvector centrality and betweenness were also computed. Because several thresholded networks were fragmented, both were evaluated within the largest connected component (LCC); nodes outside the LCC were excluded from those metrics. Betweenness was calculated on the unweighted thresholded graph and normalised by the number of node pairs.

## 5.4 Paired networks and estimator settings

The cross-estimator comparison used the 72 paired subsample networks generated in the companion benchmark. These networks came from 33 study-pair clusters, contained 144 single-study network instances and represented 28 unique projects. Within a pair, node sets and sample sizes were matched. The four estimators were SparCC, CLR-Spearman, MB and GLasso.

Estimator runs used 10 lambdas, lambda.min.ratio = 0.2 in the primary setting, and StARS with rep.num = 10. Random seeds were fixed as 20261015 + 1000 times the pair-cluster index plus the replicate number. For CLR-Spearman and SparCC, the 10% threshold was applied to all non-diagonal candidate feature pairs, not only to non-zero edges. MB and GLasso used the native sparse refit matrices; their edges were binary adjacency values. Main and sensitivity settings are listed in Table S1. The five sensitivity settings varied read depth, lambda.min.ratio, prevalence and rare-taxa filtering.

Density was calculated as mean degree divided by n - 1 within each network. To remove density-scale effects, the interaction models were repeated with within-setting-by-estimator percentile ranks of centrality rather than z scores.

## 5.5 Module analyses

For each network, Louvain community detection was run from 20 fixed seeds at resolution = 1, and the partition with the highest modularity was retained. No consensus partition or Zi-Pi role threshold was imposed. For SparCC and CLR-Spearman, the 90th percentile of absolute non-diagonal association weights defined the adjacency; the absolute weights were retained for Louvain. Negative associations therefore contributed to unsigned association modules, and edge signs were not preserved. MB and GLasso used their native binary adjacency. Zi and Pi were calculated from unweighted degree.

Within-module edge density was the number of intra-module edges divided by m(m - 1), where m was module size. Mean absolute within-module correlation was the mean absolute association over all off-diagonal feature pairs within a module, not only over retained edges. Associations between core score and Zi, Pi and module metrics were first estimated at the feature level. Because module size can affect both Zi and density, these models were repeated using rank-residual partial Spearman correlations controlling prevalence, mean relative abundance and log(module size). Module-level correlations were calculated separately within each network, averaged within project and bootstrapped over projects.

## 5.6 Null models

To separate edge number from network position, we generated 20 degree-preserving rewired graphs for each network using keeping_degseq with niter = max(1,000, 5 times the number of edges). Null graphs were computed within the LCC, and only connected realisations were retained. For each node, observed betweenness or eigenvector centrality was compared with the null median and median absolute deviation:

z = (observed - median_null) / (1.4826 times MAD_null).

When MAD was zero, the null standard deviation was used; z scores were capped at plus or minus 10. Networks with fewer than five valid null graphs were excluded. A supplementary run used 10 null graphs for all four estimators and 50 graphs for SparCC and CLR-Spearman.

Two alternative nulls were evaluated in the main setting: a configuration-model graph preserving the degree sequence followed by simplification, and a density-matched G(n,m) graph preserving node and edge counts. These nulls preserve different features and were treated as complementary sensitivity analyses.

## 5.7 Statistical models

We distinguished primary, secondary and exploratory analyses before interpreting the results. Primary analyses were the estimator-by-core interaction for degree, the corresponding eigenvector model and the degree-preserving null comparison. Secondary analyses were rank-based and project-random-intercept sensitivity models, prevalence-abundance adjustment, joint stratified permutation, project bootstrap, leave-one-project-out analysis, alternative nulls, module-size sensitivity and split-half or held-out validation. Design covariates and pH were exploratory.

For the formal interaction model, the outcome was mean degree z or mean eigenvector z for a feature under a given estimator. The model was

hub_z = core_score times estimator + prevalence_z + abundance_z + n_projects_z + (1 | feature).

The interaction was tested by likelihood ratio against an additive model. A second model used

hub_z = core_score times estimator + prevalence_z + abundance_z + (1 | feature) + (1 | project)

on the project-by-feature-by-estimator table. Pairwise slope contrasts in this model were adjusted with the Benjamini-Hochberg procedure. The independent observational unit for resampling and inference was the project, not the individual network; repeated network instances from the same project were treated as repeated observations.

For continuous core-centrality associations, we used Spearman's rank correlation for description. Confounding by prevalence and abundance was evaluated with rank-residual partial Spearman correlation. P values for the partial coefficient used Freedman-Lane permutation with 9,999 permutations. We also permuted core scores within joint quintile strata of prevalence and abundance (999 permutations). All Monte Carlo p values were calculated as (b + 1) / (B + 1), where b was the number of null statistics at least as extreme as the observed value.

We additionally performed 2,000 within-crop project bootstraps. In each bootstrap, 15 projects were sampled with replacement within each crop, the core score was recomputed and mean centrality was recalculated from the sampled project instances. This procedure preserves the minimum-across-crops definition of the core score. Leave-one-project-out fits removed one original project, recomputed the core score and centrality mean, and refitted the association. Confidence intervals for bootstrap and group comparisons were percentile intervals.

## 5.8 Stable brokers and functional annotation

For each setting-by-estimator combination, betweenness null z was converted to a within-combination percentile rank. A candidate stable broker had to occur in at least 12 combinations, have a mean percentile rank of at least 0.75 and be in the top 20% in at least half of the combinations. A strict stable broker required at least 16 combinations, a mean rank of at least 0.80, a minimum rank of at least 0.50 and the same top-20% criterion. Threshold sensitivity and Jaccard overlaps are reported in Table S14.

FAPROTAX 1.2.12 was used for functional annotation. Feature names were matched after removal of g__ and f__ prefixes, Candidatus prefixes and strain suffixes, using exact matches first and prefix matches second. FAPROTAX assigned functions to 271 of 2,024 records; unassigned taxa were retained as unannotated rather than treated as functionally absent.

## 5.9 Validation and covariates

Within-study reproducibility was assessed by randomly splitting each project with at least eight samples into two halves, rebuilding CLR-Spearman networks independently and comparing degree, eigenvector and betweenness ranks on the common feature set. Top-20% overlap was summarised with the Jaccard index; 39 projects were eligible.

Held-out crop validation defined the core score from two crops and evaluated its association with broker rank in the third crop. The validation broker rank was the mean within-crop percentile of betweenness null z across estimators. The association was tested with an abundance-stratified permutation. This is an internal held-out-project analysis, not an external cohort.

For project-level covariate models, the response was Fisher z = atanh(rho) for the core-centrality Spearman correlation within a project and estimator, weighted by the number of features minus three. The primary covariate model was

Fisher_z = system_controlled + depth_z + region_V3V4 + n_features_z.

The pH model added pH_z. pH was standardised within the analysed subset. Region V1-V3 and mixed system type, each represented by one project, were excluded from these models. The pH regression contained 27 projects, of which five had measured pH and 22 used SoilGrids. Model R-squared and partial R-squared for pH were reported separately.

## 5.10 Software and reproducibility

Analyses were performed in Python 3.12 (pandas, NumPy, Pillow) and R 4.5.3 (igraph 2.3.4, lme4 and lmerTest through a reproducible project environment). Exact p values are reported to three decimal places where possible; permutation or bootstrap values below 0.001 are reported as p < 0.001. All source tables used for each figure and reported coefficient are listed in the supplementary data index. BioProject accessions are provided in Table S0. Derived feature tables, network objects, analysis code and figure-generation code are available at https://github.com/Taozw410/rhizosphere-core-hub.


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


# References

| # | First author | Year | Journal | Title | DOI |
| --- | --- | ---: | --- | --- | --- |
| 1 | Peiffer | 2013 | PNAS | Diversity and heritability of the maize rhizosphere microbiome under field conditions | 10.1073/pnas.1302837110 |
| 2 | Ding | 2019 | FEMS Microbiology Ecology | Microbiomes inhabiting rice roots and rhizosphere | 10.1093/femsec/fiz040 |
| 3 | Favela | 2021 | ISME Journal | Maize germplasm chronosequence shows crop breeding history impacts recruitment of the rhizosphere microbiome | 10.1038/s41396-021-00923-z |
| 4 | Brunel | 2020 | Trends in Plant Science | Towards unraveling macroecological patterns in rhizosphere microbiomes | 10.1016/j.tplants.2020.04.015 |
| 5 | Xiong | 2021 | New Phytologist | Host selection shapes crop microbiome assembly and network complexity | 10.1111/nph.16890 |
| 6 | Faust | 2012 | Nature Reviews Microbiology | Microbial interactions: from networks to models | 10.1038/nrmicro2832 |
| 7 | Blanchet | 2020 | Ecology Letters | Co-occurrence is not evidence of ecological interactions | 10.1111/ele.13525 |
| 8 | Röttjers | 2018 | FEMS Microbiology Reviews | From hairballs to hypotheses: biological insights from microbial networks | 10.1093/femsre/fuy030 |
| 9 | Friedman | 2012 | PLoS Computational Biology | Inferring correlation networks from genomic survey data | 10.1371/journal.pcbi.1002687 |
| 10 | Kurtz | 2015 | PLoS Computational Biology | Sparse and compositionally robust inference of microbial ecological networks | 10.1371/journal.pcbi.1004226 |
| 11 | Weiss | 2016 | ISME Journal | Correlation detection strategies in microbial data sets vary widely in sensitivity and precision | 10.1038/ismej.2015.235 |
| 12 | Hirano | 2019 | BMC Bioinformatics | Difficulty in inferring microbial community structure based on co-occurrence network approaches | 10.1186/s12859-019-2915-1 |
| 13 | Berry | 2014 | Frontiers in Microbiology | Deciphering microbial interactions and detecting keystone species with co-occurrence networks | 10.3389/fmicb.2014.00219 |
| 14 | Banerjee | 2018 | Nature Reviews Microbiology | Keystone taxa as drivers of microbiome structure and functioning | 10.1038/s41579-018-0024-1 |
| 15 | Clark | 2021 | Global Ecology and Biogeography | What drives study-dependent differences in distance-decay relationships of microbial communities? | 10.1111/geb.13266 |
| 16 | Ohta | 2017 | GigaScience | Calculating the quality of public high-throughput sequencing data to obtain a suitable subset for reanalysis from the Sequence Read Archive | 10.1093/gigascience/gix029 |
| 17 | Kang | 2021 | Frontiers in Cellular and Infection Microbiology | Reprocessing 16S rRNA gene amplicon sequencing studies: (meta)data issues, robustness, and reproducibility | 10.3389/fcimb.2021.720637 |
| 18 | Callahan | 2016 | Nature Methods | DADA2: high-resolution sample inference from Illumina amplicon data | 10.1038/nmeth.3869 |
| 19 | Martin | 2011 | EMBnet.journal | Cutadapt removes adapter sequences from high-throughput sequencing reads | 10.14806/ej.17.1.200 |
| 20 | Quast | 2013 | Nucleic Acids Research | The SILVA ribosomal RNA gene database project: improved data processing and web-based tools | 10.1093/nar/gks1219 |
| 21 | Louca | 2016 | Science | Decoupling function and taxonomy in the global ocean microbiome | 10.1126/science.aaf4507 |
| 22 | Bates | 2015 | Journal of Statistical Software | Fitting linear mixed-effects models using lme4 | 10.18637/jss.v067.i01 |
| 23 | Kuznetsova | 2017 | Journal of Statistical Software | lmerTest package: tests in linear mixed effects models | 10.18637/jss.v082.i13 |