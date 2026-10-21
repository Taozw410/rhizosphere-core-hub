# Project and feature random-intercept interaction

Model: hub_z = core_score x estimator + prevalence_z + abundance_z + (1 | feature) + (1 | project).

| Outcome | Interaction chi-square | df | p |
| --- | ---: | ---: | ---: |
| Degree | 39.401 | 3 | 1.427e-08 |
| Eigenvector | 32.859 | 3 | 3.449e-07 |

| Estimator | Degree slope | Eigenvector slope |
| --- | ---: | ---: |
| SparCC | 1.465 | 1.282 |
| CLR-Spearman | 0.828 | 0.779 |
| MB | 0.641 | 0.589 |
| GLasso | 0.561 | 0.410 |

Pairwise slope contrasts were adjusted with Benjamini-Hochberg.
SparCC remained steeper than every other estimator for both metrics.
CLR-Spearman differed from GLasso for eigenvector centrality (adjusted p = 0.034),
but the degree contrasts involving CLR, MB and GLasso were not resolved after correction.
