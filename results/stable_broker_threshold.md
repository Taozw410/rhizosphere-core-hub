# Stable broker threshold sensitivity

The main candidate definition required at least 12 setting by estimator combinations, mean betweenness percentile rank at least 0.75 and top-20% rank in at least half of combinations. It produced 18 candidates.

Adjacent definitions were highly overlapping.

| definition | n candidates | overlap with main | Jaccard |
| --- | --- | --- | --- |
| 12 combinations, 0.75 rank, 0.50 top20 | 18 | 18 | 1.000 |
| 10 combinations, 0.75 rank, 0.50 top20 | 20 | 18 | 0.900 |
| 12 combinations, 0.75 rank, 0.40 top20 | 20 | 18 | 0.900 |
| 8 combinations, 0.75 rank, 0.50 top20 | 21 | 18 | 0.857 |
| 10 combinations, 0.75 rank, 0.60 top20 | 15 | 15 | 0.833 |
| 16 combinations, 0.75 rank, 0.50 top20 | 11 | 11 | 0.611 |
| strict 16 combinations, 0.80 rank, 0.50 top20 | 2 | 2 | 0.105 |

The 18-candidate set is stable to small changes in the combination count, mean rank and top-20% fraction. Stricter definitions reduce the set to 11 or 2 taxa. The candidate list should therefore be reported as threshold-sensitive but not arbitrary.
