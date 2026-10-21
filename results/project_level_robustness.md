# Joint-confounding and project-level robustness

The independent resampling unit was the original BioProject within each crop.
Project bootstrap iterations: 2000; permutation iterations: 9999.
Permutation p values use the Monte Carlo correction (b + 1) / (B + 1).

## Rank-residual partial Spearman associations

| Estimator | Metric | Features | Partial rho | Freedman-Lane p |
| --- | --- | ---: | ---: | ---: |
| GLasso | degree | 141 | 0.032 | 0.7081 |
| GLasso | eigenvector | 141 | 0.058 | 0.4931 |
| MB | degree | 146 | 0.042 | 0.6217 |
| MB | eigenvector | 146 | 0.046 | 0.5787 |
| SparCC | degree | 146 | 0.209 | 0.0124 |
| SparCC | eigenvector | 146 | 0.206 | 0.0146 |
| CLR-Spearman | degree | 146 | 0.183 | 0.0272 |
| CLR-Spearman | eigenvector | 146 | 0.154 | 0.0633 |

## Joint prevalence-by-abundance stratified permutation

| Estimator | Metric | Features | Rho | p | Joint cells |
| --- | --- | ---: | ---: | ---: | ---: |
| GLasso | degree | 141 | 0.228 | 0.3830 | 23 |
| GLasso | eigenvector | 141 | 0.207 | 0.2120 | 23 |
| MB | degree | 146 | 0.217 | 0.2180 | 23 |
| MB | eigenvector | 146 | 0.260 | 0.2100 | 23 |
| SparCC | degree | 146 | 0.474 | 0.0040 | 23 |
| SparCC | eigenvector | 146 | 0.452 | 0.0090 | 23 |
| CLR-Spearman | degree | 146 | 0.284 | 0.0080 | 23 |
| CLR-Spearman | eigenvector | 146 | 0.274 | 0.0180 | 23 |

## Project bootstrap

| Estimator | Metric | Rho observed | Mean bootstrap rho | 95% CI |
| --- | --- | ---: | ---: | ---: |
| CLR-Spearman | degree | 0.252 | 0.207 | 0.067 to 0.339 |
| CLR-Spearman | eigenvector | 0.269 | 0.213 | 0.069 to 0.357 |
| GLasso | degree | 0.209 | 0.199 | 0.057 to 0.339 |
| GLasso | eigenvector | 0.165 | 0.159 | 0.031 to 0.288 |
| MB | degree | 0.210 | 0.181 | 0.044 to 0.308 |
| MB | eigenvector | 0.235 | 0.204 | 0.067 to 0.332 |
| SparCC | degree | 0.472 | 0.402 | 0.279 to 0.527 |
| SparCC | eigenvector | 0.442 | 0.368 | 0.233 to 0.500 |

## Leave-one-project-out

| Estimator | Metric | Range of rho | Largest absolute change | Project |
| --- | --- | ---: | ---: | --- |
| CLR-Spearman | degree | 0.222 to 0.283 | +0.032 | PRJNA454003 |
| CLR-Spearman | eigenvector | 0.230 to 0.284 | -0.039 | PRJNA554261 |
| GLasso | degree | 0.176 to 0.242 | -0.033 | PRJNA601112 |
| GLasso | eigenvector | 0.131 to 0.205 | +0.040 | PRJNA816337 |
| MB | degree | 0.177 to 0.251 | +0.041 | PRJNA771711 |
| MB | eigenvector | 0.160 to 0.262 | -0.074 | PRJNA554261 |
| SparCC | degree | 0.437 to 0.494 | -0.035 | PRJNA607209 |
| SparCC | eigenvector | 0.407 to 0.459 | -0.035 | PRJNA607209 |
