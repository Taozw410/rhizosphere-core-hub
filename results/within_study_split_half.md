# Within-study split-half validation

Each project was randomly split into two halves. Networks were rebuilt independently in each half with the same CLR-Spearman pipeline. Centrality ranks were compared across halves on the common feature set.

Thirty-nine projects had enough samples and features for the comparison.

| metric | mean rho | median rho | mean top-20% Jaccard |
| --- | --- | --- | --- |
| degree | 0.327 | 0.326 | 0.248 |
| eigenvector | 0.322 | 0.311 | 0.258 |
| betweenness | 0.118 | 0.133 | 0.149 |

Degree and eigenvector ranks were moderately reproducible. Betweenness ranks were weakly reproducible, and top-20% broker overlap was low. Single-network broker rankings are therefore noisy even within the same study. This supports aggregating centrality across studies and network definitions, and it cautions against treating a broker from one network as a stable ecological role.
