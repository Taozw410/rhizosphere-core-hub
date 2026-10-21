# core 与模组结构

指标：Zi = 模组内度 z；Pi = 参与系数；module_density = 模组内部边密度；module_absr = 模组内平均绝对相关（仅相关型网络）。

| estimator | n | rho core-Zi | p | rho core-Pi | p | rho core-density | p | rho core-|r| | p |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| glasso_wi | 141 | 0.109 | 0.583 | -0.027 | 0.914 | 0.151 | 0.398 | nan | nan |
| mb_adj | 146 | 0.111 | 0.362 | -0.202 | 0.008 | 0.201 | 0.011 | nan | nan |
| sparcc | 146 | 0.476 | 0.001 | 0.405 | 0.005 | 0.356 | 0.002 | 0.184 | 0.432 |
| spearman_clr | 146 | 0.220 | 0.123 | 0.116 | 0.320 | 0.107 | 0.371 | 0.182 | 0.413 |

## 非全局 hub 子集（mean degree z < 0）

| estimator | n | rho core-Zi | p | rho core-density | p |
| --- | --- | --- | --- | --- | --- |
| glasso_wi | 75 | 0.150 | 0.328 | 0.180 | 0.433 |
| mb_adj | 70 | 0.067 | 0.528 | 0.091 | 0.342 |
| sparcc | 69 | 0.340 | 0.143 | 0.244 | 0.170 |
| spearman_clr | 78 | 0.172 | 0.327 | 0.055 | 0.610 |
