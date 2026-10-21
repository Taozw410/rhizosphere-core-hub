# Core by estimator interaction

Model: hub_z = core_score x estimator + prevalence_z + abundance_z + n_projects_z + (1 | feature).

| Outcome | Interaction chi-square | df | p |
| --- | ---: | ---: | ---: |
| Degree | 90.602 | 3 | 1.626e-19 |
| Eigenvector | 85.345 | 3 | 2.188e-18 |

| Estimator | Degree slope | Eigenvector slope |
| --- | ---: | ---: |
| SparCC | 1.434 | 1.180 |
| CLR-Spearman | 0.770 | 0.626 |
| MB | 0.546 | 0.431 |
| GLasso | 0.524 | 0.296 |
