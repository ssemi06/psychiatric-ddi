# Table 4. ClinPGx individual variability and psychiatric genetic overlap

## 4a. PM/IM/NM/UM matrix with phenoconversion

| pair | drug | pharmacogene | genetic_phenotype | functional_phenotype_after_co_exposure | phenoconversion | clinpgx_best_evidence_level | n_allele_annotation_rows |
|---|---|---|---|---|---|---|---|
| FENTANYL + BUPRENORPHINE | FENTANYL | CYP2D6 | PM | PM | False | 3 | 2 |
| FENTANYL + BUPRENORPHINE | FENTANYL | CYP2D6 | IM | IM | False | 3 | 2 |
| FENTANYL + BUPRENORPHINE | FENTANYL | CYP2D6 | NM | NM | False | 3 | 2 |
| FENTANYL + BUPRENORPHINE | FENTANYL | CYP2D6 | UM | UM | False | 3 | 2 |
| FENTANYL + BUPRENORPHINE | FENTANYL | CYP3A4 | PM | PM | False | 2A | 6 |
| FENTANYL + BUPRENORPHINE | FENTANYL | CYP3A4 | IM | IM | False | 2A | 6 |
| FENTANYL + BUPRENORPHINE | FENTANYL | CYP3A4 | NM | NM | False | 2A | 6 |
| FENTANYL + BUPRENORPHINE | FENTANYL | CYP3A4 | UM | UM | False | 2A | 6 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | CYP3A4 | PM | PM | False | 3 | 2 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | CYP3A4 | IM | IM | False | 3 | 2 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | CYP3A4 | NM | NM | False | 3 | 2 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | CYP3A4 | UM | UM | False | 3 | 2 |
| FENTANYL + BUPRENORPHINE | FENTANYL | OPRM1 | PM | PM | False | 3 | 7 |
| FENTANYL + BUPRENORPHINE | FENTANYL | OPRM1 | IM | IM | False | 3 | 7 |
| FENTANYL + BUPRENORPHINE | FENTANYL | OPRM1 | NM | NM | False | 3 | 7 |
| FENTANYL + BUPRENORPHINE | FENTANYL | OPRM1 | UM | UM | False | 3 | 7 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | OPRM1 | PM | PM | False | 3 | 1 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | OPRM1 | IM | IM | False | 3 | 1 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | OPRM1 | NM | NM | False | 3 | 1 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | OPRM1 | UM | UM | False | 3 | 1 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | SLC6A4 | PM | PM | False | 3 | 1 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | SLC6A4 | IM | IM | False | 3 | 1 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | SLC6A4 | NM | NM | False | 3 | 1 |
| FENTANYL + BUPRENORPHINE | BUPRENORPHINE | SLC6A4 | UM | UM | False | 3 | 1 |
| METHADONE + FLUOXETINE | METHADONE | CYP2D6 | PM | PM | False | 3 | 4 |
| METHADONE + FLUOXETINE | METHADONE | CYP2D6 | IM | PM | True | 3 | 4 |
| METHADONE + FLUOXETINE | METHADONE | CYP2D6 | NM | PM | True | 3 | 4 |
| METHADONE + FLUOXETINE | METHADONE | CYP2D6 | UM | IM | True | 3 | 4 |
| METHADONE + FLUOXETINE | FLUOXETINE | CYP2D6 | PM | PM | False | 3 | 1 |
| METHADONE + FLUOXETINE | FLUOXETINE | CYP2D6 | IM | IM | False | 3 | 1 |
| METHADONE + FLUOXETINE | FLUOXETINE | CYP2D6 | NM | NM | False | 3 | 1 |
| METHADONE + FLUOXETINE | FLUOXETINE | CYP2D6 | UM | UM | False | 3 | 1 |

Unique pharmacogenes: 6; allele-annotation rows: 216 (counted separately by design).

## 4b. Open Targets psychiatric enrichment (one-sided Fisher, BH-FDR)

| disease | network_genes | disease_genes_score_ge_0.3 | overlap | expected_overlap | odds_ratio | p_value | fdr_bh | significant_fdr_0.05 |
|---|---|---|---|---|---|---|---|---|
| MDD | 57 | 317 | 19 | 0.93 | 32.122 | 2.17e-20 | 2.17e-19 | True |
| Bipolar disorder | 57 | 168 | 15 | 0.49 | 45.028 | 9.13e-19 | 4.57e-18 | True |
| Pain | 57 | 286 | 16 | 0.84 | 27.712 | 1.02e-16 | 3.39e-16 | True |
| Schizophrenia | 57 | 350 | 16 | 1.02 | 22.327 | 2.45e-15 | 6.13e-15 | True |
| Respiratory depression | 57 | 3 | 3 | 0.01 | nan | 2.37e-08 | 4.74e-08 | True |
| Opioid use disorder | 57 | 13 | 4 | 0.04 | 162.969 | 4.6e-08 | 7.66e-08 | True |
| Peripheral nervous system disorder | 57 | 746 | 11 | 2.18 | 6.087 | 8.82e-06 | 1.26e-05 | True |
| ADHD | 57 | 275 | 7 | 0.8 | 10.017 | 1.49e-05 | 1.86e-05 | True |
| Neuropathic pain | 57 | 54 | 4 | 0.16 | 29.272 | 1.86e-05 | 2.07e-05 | True |
| Substance use disorder | 57 | 121 | 2 | 0.35 | 5.905 | 0.0488 | 0.0488 | True |

## 4c. ClinicalTrials.gov co-use exclusion audit

| n_trials | n_excluding_opioid_or_benzo_couse | pct_excluding_couse | n_excluding_suicidality |
|---|---|---|---|
| 695 | 292 | 42.0 | 262 |