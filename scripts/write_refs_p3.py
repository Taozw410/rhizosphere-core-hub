#!/usr/bin/env python
"""Write the paper-3 reference ledger used by the manuscript build."""

from pathlib import Path


ROOT = Path(r"D:\CodexWork\mic-re") / "论文3-core_hub" / "稿件"

TEXT = r'''# References

| # | First author | Year | Journal | Title | DOI |
| --- | --- | ---: | --- | --- | --- |
| 1 | Peiffer | 2013 | PNAS | Diversity and heritability of the maize rhizosphere microbiome under field conditions | 10.1073/pnas.1302837110 |
| 2 | Ding | 2019 | FEMS Microbiology Ecology | Microbiomes inhabiting rice roots and rhizosphere | 10.1093/femsec/fiz040 |
| 3 | Favela | 2021 | ISME Journal | Maize germplasm chronosequence shows crop breeding history impacts recruitment of the rhizosphere microbiome | 10.1038/s41396-021-00923-z |
| 4 | Brunel | 2020 | Trends in Plant Science | Towards unraveling macroecological patterns in rhizosphere microbiomes | 10.1016/j.tplants.2020.04.015 |
| 5 | Xiong | 2021 | New Phytologist | Host selection shapes crop microbiome assembly and network complexity | 10.1111/nph.16890 |
| 6 | Faust | 2012 | Nature Reviews Microbiology | Microbial interactions: from networks to models | 10.1038/nrmicro2832 |
| 7 | Blanchet | 2020 | Ecology Letters | Co-occurrence is not evidence of ecological interactions | 10.1111/ele.13525 |
| 8 | Röttjers | 2018 | FEMS Microbiology Reviews | From hairballs to hypotheses: biological insights from microbial networks | 10.1093/femsre/fuy030 |
| 9 | Friedman | 2012 | PLoS Computational Biology | Inferring correlation networks from genomic survey data | 10.1371/journal.pcbi.1002687 |
| 10 | Kurtz | 2015 | PLoS Computational Biology | Sparse and compositionally robust inference of microbial ecological networks | 10.1371/journal.pcbi.1004226 |
| 11 | Weiss | 2016 | ISME Journal | Correlation detection strategies in microbial data sets vary widely in sensitivity and precision | 10.1038/ismej.2015.235 |
| 12 | Hirano | 2019 | BMC Bioinformatics | Difficulty in inferring microbial community structure based on co-occurrence network approaches | 10.1186/s12859-019-2915-1 |
| 13 | Berry | 2014 | Frontiers in Microbiology | Deciphering microbial interactions and detecting keystone species with co-occurrence networks | 10.3389/fmicb.2014.00219 |
| 14 | Banerjee | 2018 | Nature Reviews Microbiology | Keystone taxa as drivers of microbiome structure and functioning | 10.1038/s41579-018-0024-1 |
| 15 | Clark | 2021 | Global Ecology and Biogeography | What drives study-dependent differences in distance-decay relationships of microbial communities? | 10.1111/geb.13266 |
| 16 | Ohta | 2017 | GigaScience | Calculating the quality of public high-throughput sequencing data to obtain a suitable subset for reanalysis from the Sequence Read Archive | 10.1093/gigascience/gix029 |
| 17 | Kang | 2021 | Frontiers in Cellular and Infection Microbiology | Reprocessing 16S rRNA gene amplicon sequencing studies: (meta)data issues, robustness, and reproducibility | 10.3389/fcimb.2021.720637 |
| 18 | Callahan | 2016 | Nature Methods | DADA2: high-resolution sample inference from Illumina amplicon data | 10.1038/nmeth.3869 |
| 19 | Martin | 2011 | EMBnet.journal | Cutadapt removes adapter sequences from high-throughput sequencing reads | 10.14806/ej.17.1.200 |
| 20 | Quast | 2013 | Nucleic Acids Research | The SILVA ribosomal RNA gene database project: improved data processing and web-based tools | 10.1093/nar/gks1219 |
| 21 | Louca | 2016 | Science | Decoupling function and taxonomy in the global ocean microbiome | 10.1126/science.aaf4507 |
| 22 | Bates | 2015 | Journal of Statistical Software | Fitting linear mixed-effects models using lme4 | 10.18637/jss.v067.i01 |
| 23 | Kuznetsova | 2017 | Journal of Statistical Software | lmerTest package: tests in linear mixed effects models | 10.18637/jss.v082.i13 |
'''


def main() -> None:
    path = ROOT / "refs" / "refs_p3.md"
    path.write_text(TEXT, encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
