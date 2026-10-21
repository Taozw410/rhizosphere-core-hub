# core–hub 跨估计器复核

数据：论文2 已算好的 72 张配对网络 × 4 估计器；先按项目汇总中心性 z，再跨项目平均。

| estimator | n features | rho | p |
| --- | --- | --- | --- |
| glasso_wi | 187 | 0.355 | 0.1429 |
| mb_adj | 189 | 0.383 | 0.0350 |
| sparcc | 189 | 0.593 | 0.0010 |
| spearman_clr | 189 | 0.279 | 0.1259 |

## 估计器之间中心性的一致性（Pearson）

| estimator | glasso_wi | mb_adj | sparcc | spearman_clr |
| --- | --- | --- | --- | --- |
| glasso_wi | 1.000 | 0.873 | 0.804 | 0.768 |
| mb_adj | 0.873 | 1.000 | 0.858 | 0.848 |
| sparcc | 0.804 | 0.858 | 1.000 | 0.762 |
| spearman_clr | 0.768 | 0.848 | 0.762 | 1.000 |
