# Stable broker taxa: definition, results and functional annotation

## Definition

For each setting × estimator, betweenness null z was converted to a within-combination percentile rank across features. A **candidate stable broker** required:

- data in ≥12 setting × estimator combinations;
- mean percentile rank ≥0.75;
- top-20% rank in ≥50% of combinations.

A **strict stable broker** required ≥16 combinations, mean rank ≥0.80, minimum rank ≥0.50 and top-20% in ≥50% of combinations.

## Results

- Strict stable brokers: **2** — *Kutzneria* and *Azohydromonas*.
- Candidate stable brokers: **18**.
- All 18 candidates were non-core: maximum core score 0.133; none reached the core threshold of 0.40.
- All were low-abundance: maximum mean relative abundance 0.0010.
- Across all features, stable-broker score and core score were only weakly correlated (Spearman rho = 0.165); the extreme brokers were concentrated among rare, non-core taxa.
- Phylum distribution of the 18 candidates: Actinobacteriota 4, Proteobacteria 4, Bacteroidota 2, Planctomycetota 2, Firmicutes 2, Acidobacteriota 2, Crenarchaeota 1, Myxococcota 1. No phylum was significantly enriched after the candidate selection (Proteobacteria p=0.135; Actinobacteriota p=0.526).

## Top candidate stable brokers

| feature | phylum | broker score | mean rank | min rank | core score | abundance |
| --- | --- | --- | --- | --- | --- | --- |
| g__Kutzneria | Actinobacteriota | 0.866 | 0.934 | 0.728 | 0.000 | 0.000071 |
| g__Flavisolibacter sp. | Bacteroidota | 0.853 | 0.917 | 0.756 | 0.000 | 0.000055 |
| g__Sinorhizobium sp. RAC02 | Proteobacteria | 0.752 | 0.895 | 0.497 | 0.067 | 0.000233 |
| g__Actinosynnema pretiosum | Actinobacteriota | 0.750 | 0.848 | 0.548 | 0.000 | 0.000165 |
| g__Singulisphaera | Planctomycetota | 0.697 | 0.838 | 0.466 | 0.067 | 0.000294 |
| g__Azohydromonas | Proteobacteria | 0.689 | 0.819 | 0.561 | 0.000 | 0.000583 |
| g__Candidatus Nitrososphaera | Crenarchaeota | 0.656 | 0.844 | 0.374 | 0.000 | 0.000871 |
| g__Filimonas | Bacteroidota | 0.655 | 0.810 | 0.286 | 0.000 | 0.000158 |
| g__Zavarzinella | Planctomycetota | 0.640 | 0.788 | 0.253 | 0.000 | 0.000094 |
| g__Solibacillus | Firmicutes | 0.633 | 0.834 | 0.238 | 0.067 | 0.000278 |

Full table: `分析输出/stable_broker_taxa.csv`.

## Functional annotation

FAPROTAX coverage was low: only **1 of 18** candidate brokers received a function — *Actinosynnema pretiosum* → nitrate_reduction. The remaining 17 were unassigned. This is expected because FAPROTAX assigned functions to only 271 of 2,024 records and is biased toward well-characterized functional groups.

Literature-level ecology (hypothesis-generating, not a substitute for metagenomics):

- **N cycling**: *Sinorhizobium* and *Azohydromonas* are known diazotrophs; *Candidatus Nitrososphaera* is an ammonia-oxidizing archaeon; *Actinosynnema* has nitrate reduction annotation.
- **Polymer degradation**: *Sorangium* is cellulolytic; *Flavisolibacter*, *Filimonas*, *Singulisphaera* and *Zavarzinella* are associated with polysaccharide turnover.
- **Secondary metabolites**: *Kutzneria*, *Actinocorallia*, *Actinosynnema* and *Aeromicrobium* are Actinobacteria with rich secondary metabolism.
- **Spore-forming heterotrophs**: *Solibacillus* and *Paenisporosarcina*.
- **Aerobic heterotrophs**: *Rudaea*, *Thermomonas*, *Acidipila-Silvibacterium*, *Terracidiphilus*.

The candidate set is therefore **taxonomically and functionally heterogeneous**. It is not a single functional guild; it is a set of rare taxa that occupy consistently high betweenness positions across network definitions.

## Interpretation

This is the positive counterpart of the core–keystone result:

- Core taxa are high-degree and relatively clique-embedded.
- Stable brokers are rare, non-core taxa with consistently high betweenness across estimators and settings.
- “Core” and “stable broker” are therefore different axes: core is occupancy, stable broker is cross-definition topological position.

The result provides a concrete candidate list for follow-up: *Kutzneria*, *Flavisolibacter*, *Sinorhizobium*, *Actinosynnema*, *Singulisphaera*, *Azohydromonas* and *Nitrososphaera* are the top candidates.

## Caveats

- Betweenness null z is sensitive to network fragmentation; LCC handling reduces but does not eliminate this.
- Candidate selection depends on the 0.75/0.50 thresholds; the strict set contains only two taxa.
- FAPROTAX coverage is low; most functional assignments are literature-based hypotheses.
- Genus-level 16S cannot resolve species or strains; functional inference requires metagenomics, culture or experimental validation.
