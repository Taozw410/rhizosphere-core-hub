# Alternative null models

## Null definitions

- `configuration` Degree sequence preserved with a configuration model, then simplified.
- `gnm` Erdos-Renyi random graph with the same node and edge counts as the observed largest connected component.
- The main analysis already used degree-preserving edge rewiring.

## Core-hub correlations

| null type | estimator | core-betweenness rho (p) | core-eigenvector rho (p) |
| --- | --- | --- | --- |
| configuration | SparCC | 0.052 (0.895) | 0.229 (0.027) |
| configuration | CLR | −0.372 (0.001) | 0.359 (0.001) |
| configuration | MB | −0.090 (0.222) | 0.154 (0.084) |
| configuration | GLasso | 0.119 (0.509) | −0.056 (0.779) |
| gnm | SparCC | 0.384 (0.730) | 0.349 (0.344) |
| gnm | CLR | 0.197 (0.696) | 0.359 (0.020) |
| gnm | MB | 0.108 (0.846) | 0.173 (0.523) |
| gnm | GLasso | 0.196 (0.249) | 0.054 (0.781) |

## Interpretation

The CLR pattern, lower betweenness and higher eigenvector with increasing core score, survives the configuration null and the eigenvector side survives the density-matched G(n,m) null. This pattern is therefore not specific to degree-preserving rewiring.

SparCC does not show a robust betweenness signal under either alternative null. Its eigenvector signal appears under the configuration null but not under G(n,m). The earlier conclusion that SparCC coupling is largely degree-driven remains appropriate.

MB and GLasso are mostly null under both alternatives.

## Caveats

The configuration model can create multi-edges before simplification and does not preserve clustering. The G(n,m) null preserves density but not degree. These nulls are complementary, not interchangeable.
