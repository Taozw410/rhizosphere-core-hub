# Rhizosphere core status and network centrality

This repository contains code, derived tables, figures and manuscript files for the analysis of cross-study core status and network centrality across 45 public rhizosphere 16S projects of maize, rice and wheat.

## Main finding

Raw associations between the cross-study core score and network degree were positive, but they were partly explained by prevalence and abundance. Conditional associations were weak and concentrated in correlation-based networks (SparCC and, for degree, CLR-Spearman). MB and GLasso showed little conditional association. Core features were above degree-matched nulls in absolute betweenness, but they were not generally more broker-like than non-core features.

Core status is therefore an occupancy axis, not a proxy for network centrality or ecological keystone status.

## Repository contents

- `manuscript/`: final revised manuscript, figure/table document and supplementary workbooks.
- `scripts/`: preprocessing, network analysis, null models, statistical models and figure-generation scripts.
- `data/`: 45-project design table, coordinates, soil covariates and metadata used by the analysis.
- `results/`: compact result tables, figures and number-source ledger. CSV files larger than 1 MB are stored as `.csv.gz`.
- `figures/`: 300-dpi TIFF versions of the main and supplementary figures.

## Data provenance

Raw sequence reads are public in SRA/ENA and are not redistributed here. BioProject accessions are listed in the manuscript and project tables. SoilGrids values are model predictions, not site measurements; measured and modelled values are kept as separate columns.

## Reproduction

The local analysis used Python 3.12 and R 4.5.3. Script paths and exact filenames are retained. To restore a gzipped result table:

```bash
gzip -dk results/name.csv.gz
```

The manuscript and supplementary files are provided for review. No result in this repository establishes functional keystone status because no removal, addition, isotope-tracing or functional experiment was performed.

## Licenses

- Code: MIT.
- Derived data and figures: CC BY 4.0.
- Public source data remain under their original repository terms.
