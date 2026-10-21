# Held-out crop validation

Core scores were defined using two crops and tested against broker ranks in the held-out crop.

| held-out crop | training crops | n features | rho | p |
| --- | --- | --- | --- | --- |
| maize | rice + wheat | 194 | −0.134 | 0.029 |
| rice | maize + wheat | 187 | 0.076 | 0.413 |
| wheat | maize + rice | 220 | −0.115 | 0.419 |

There was no consistent positive generalization from training core score to held-out broker rank. Maize showed a significant negative relationship, while rice and wheat were not significant. The stable-broker list should therefore be treated as corpus-level and hypothesis-generating, not as a cross-crop portable keystone list. A truly external cohort remains necessary.
