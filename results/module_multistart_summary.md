# Multi-start Louvain module-position sensitivity

Louvain was run from 20 fixed seeds at resolution 1; the maximum-modularity
partition was retained for each network. Zi and Pi used unweighted degree.
Negative associations were converted to absolute weights for module detection,
so the modules are unsigned association modules.

## Feature-level associations

Adjusted associations controlled prevalence, mean relative abundance and log(module size).

| Estimator | Metric | Features | Raw rho | Size-adjusted rho | p |
| --- | --- | ---: | ---: | ---: | ---: |
| glasso_wi | within-module degree z-score | 141 | 0.147 | -0.016 | 0.8578 |
| glasso_wi | participation coefficient | 140 | 0.016 | -0.048 | 0.5724 |
| glasso_wi | within-module edge density | 141 | 0.161 | -0.028 | 0.7338 |
| mb_adj | within-module degree z-score | 146 | 0.139 | 0.053 | 0.5146 |
| mb_adj | participation coefficient | 146 | -0.196 | -0.065 | 0.4254 |
| mb_adj | within-module edge density | 146 | 0.222 | 0.161 | 0.0440 |
| sparcc | within-module degree z-score | 146 | 0.493 | 0.222 | 0.0064 |
| sparcc | participation coefficient | 146 | 0.396 | 0.214 | 0.0112 |
| sparcc | within-module edge density | 146 | 0.343 | 0.137 | 0.0954 |
| sparcc | mean absolute within-module correlation | 146 | 0.171 | -0.097 | 0.2478 |
| spearman_clr | within-module degree z-score | 146 | 0.206 | 0.113 | 0.1862 |
| spearman_clr | participation coefficient | 146 | 0.062 | 0.097 | 0.2362 |
| spearman_clr | within-module edge density | 146 | 0.112 | 0.030 | 0.7302 |
| spearman_clr | mean absolute within-module correlation | 146 | 0.205 | -0.016 | 0.8488 |

## Module-level associations

Correlations were computed within networks, averaged within projects, and
bootstrapped over projects.

| Estimator | Outcome | Networks | Projects | Raw mean rho (95% CI) | Size-adjusted mean rho (95% CI) |
| --- | --- | ---: | ---: | ---: | ---: |
| glasso_wi | density | 88 | 22 | -0.034 (-0.217, 0.146) | -0.082 (-0.286, 0.122) |
| mb_adj | density | 126 | 28 | 0.013 (-0.099, 0.115) | 0.032 (-0.060, 0.123) |
| sparcc | density | 136 | 27 | -0.053 (-0.190, 0.084) | -0.059 (-0.216, 0.104) |
| sparcc | mean_absr | 136 | 27 | -0.005 (-0.147, 0.134) | -0.046 (-0.200, 0.106) |
| spearman_clr | density | 144 | 28 | 0.049 (-0.114, 0.207) | 0.139 (-0.045, 0.311) |
| spearman_clr | mean_absr | 144 | 28 | 0.092 (-0.082, 0.261) | 0.178 (-0.013, 0.354) |
