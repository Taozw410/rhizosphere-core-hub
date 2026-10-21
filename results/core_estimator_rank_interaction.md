# Rank-based core by estimator interaction

Model: percentile(hub_z) = core_score x estimator + prevalence_z + abundance_z + n_projects_z + (1 | feature).

| Outcome | Interaction chi-square | df | p |
| --- | ---: | ---: | ---: |
| Degree rank | 28.115 | 3 | 3.435e-06 |
| Eigenvector rank | 17.547 | 3 | 5.454e-04 |

| Estimator | Degree rank slope | Eigenvector rank slope |
| --- | ---: | ---: |
| SparCC | 0.569 | 0.460 |
| CLR-Spearman | 0.308 | 0.212 |
| MB | 0.298 | 0.248 |
| GLasso | 0.237 | 0.186 |
