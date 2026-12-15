# Table 3. Four-axis convergence scores, ablation and selected portfolio

## 3a. Top 10 pairs of 1261

| rank | drug_a | drug_b | track | s_base_direct_overlap | S_PK | S_PD_AOP | S_TX | S_ClinPGx | S_conv | S_indirect | interaction_direction | interaction_class |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | MDMA | FLUOXETINE | INCB x Psychiatric co-med | 5 | 76.923 | 94.612 | 52.31 | 32.678 | 66.246 | 62.644 | undetermined (no shared L1000 signature) | Strong |
| 2 | FENTANYL | FLUOXETINE | INCB x Psychiatric co-med | 4 | 50.0 | 74.863 | 52.31 | 67.928 | 62.403 | 59.445 | undetermined (no shared L1000 signature) | Strong |
| 3 | METHADONE | FLUOXETINE | INCB x Psychiatric co-med | 2 | 73.077 | 39.156 | 52.31 | 78.797 | 60.178 | 58.858 | undetermined (no shared L1000 signature) | Strong |
| 4 | METHADONE | SERTRALINE | INCB x Psychiatric co-med | 3 | 73.077 | 47.402 | 12.455 | 97.199 | 59.28 | 56.255 | undetermined (no shared L1000 signature) | Strong |
| 5 | MDMA | DULOXETINE | INCB x Psychiatric co-med | 5 | 76.923 | 96.408 | 2.491 | 31.262 | 56.467 | 53.03 | undetermined (no shared L1000 signature) | Strong |
| 6 | METHYLPHENIDATE | FLUOXETINE | INCB x Psychiatric co-med | 3 | 23.077 | 71.133 | 72.238 | 58.469 | 56.174 | 55.337 | undetermined (no shared L1000 signature) | Strong |
| 7 | MDMA | SERTRALINE | INCB x Psychiatric co-med | 5 | 76.923 | 89.224 | 12.455 | 27.888 | 55.461 | 51.362 | undetermined (no shared L1000 signature) | Strong |
| 8 | FENTANYL | HALOPERIDOL | INCB x Psychiatric co-med | 4 | 50.0 | 81.68 | 0.0 | 73.41 | 55.356 | 53.027 | undetermined (no shared L1000 signature) | Strong |
| 9 | METHYLPHENIDATE | HALOPERIDOL | INCB x Psychiatric co-med | 3 | 34.615 | 74.366 | 38.963 | 64.255 | 54.82 | 54.281 | potentiating (concordant L1000 signature) | Strong |
| 10 | MDMA | HALOPERIDOL | INCB x Psychiatric co-med | 5 | 61.538 | 98.922 | 0.0 | 38.464 | 54.677 | 51.472 | undetermined (no shared L1000 signature) | Strong |

## 3b. Selected 4-role portfolio

| role | drug_a | drug_b | track | s_base_direct_overlap | shared_pd_targets | pk_detail | cross_mie | shared_ke | lincs_concordance | S_PK | S_PD_AOP | S_TX | S_ClinPGx | S_conv | S_indirect | interaction_class | rank |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Interaction Track 1 - Cross-MIE AOP convergence, potentiating or opposing, over central, p | FENTANYL | BUPRENORPHINE | INCB Yellow x INCB Green | 4 | KCNH2/OPRD1/OPRK1/OPRM1 |  | 1 | 21 | 0.0 | 0.0 | 49.018175805095844 | 0.0 | 69.97500057956387 | 32.199 | 26.858 | Strong | 127 |
| Synergy Track 2 - Opioid PK amplification + serotonergic/cardiac neurotoxicity hub | METHADONE | FLUOXETINE | INCB x Psychiatric co-med | 2 | KCNH2/OPRK1 | METHADONE-/ABCB1->FLUOXETINE(p=5.1);FLUOXETINE-/CYP2D6->METHADONE(p=6.2);FLUOXETINE-/CYP2C | 1 | 15 | 0.0 | 73.07692307692307 | 39.15629722516961 | 52.310374891020054 | 78.79743999896488 | 60.178 | 58.858 | Strong | 3 |
| PK-sparing comparator | FENTANYL | LORAZEPAM | INCB Yellow x INCB Green | 0 |  |  | 0 | 0 | 0.0 | 0.0 | 0.0 | 0.0 | 18.392500066043322 | 4.598 | 4.598 | Weak | 1033 |
| Counterexample filtered out by experimental evidence | PHENTERMINE | FLUVOXAMINE | INCB x Psychiatric co-med | 0 |  |  | 0 | 0 | -0.0078 | 0.0 | 2.3582153995967063 | 62.27425582264292 | 14.036659706508853 | 16.671 | 16.889 | Counterexample (Filtered Out) | 512 |

- **focus_pair_2 is a declared override** -> `METHADONE + FLUOXETINE`: Focus 2 is the highest-ranked INCB x psychiatric pair that is free of a pharmacologic self-contradiction. The data-driven rank-1 pair (MDMA + FLUOXETINE) is retained under portfolio.caveat_pk_pd_conflict.
- **comparator_3 is a declared override** -> `FENTANYL + LORAZEPAM`: The former antagonism comparator rested on a single LINCS concordance of -0.167 measured only in non-neural cancer lines (A549;VCAP). A transcriptomic antagonism call from non-neural cell lines cannot support a neurotoxicity mitigation claim, so that criterion is retired. Comparator 3 is instead a PK-sparing control: Focus 1's CYP3A4-competing partner (MIDAZOLAM) is swapped for LORAZEPAM, which is cleared by UGT glucuronidation, giving S_PK = 0 while the PD liability of an opioid + benzodiazepine pair - additive respiratory depression at the receptor level - remains entirely intact.
- **Retired selection criterion `lincs_non_neural_antagonism`** (`interaction_class == 'Antagonistic/Mitigation' when LINCS concordance <= -0.15`): Only 2 of 1261 pairs met the cut and they drew their signature exclusively from non-neural cancer lines (A549, VCAP, MCF7). The class label is still computed and reported for transparency, but it no longer selects a portfolio role.

## 3c. Displaced / retired pairs, retained for audit (NOT part of the portfolio)

| role | drug_a | drug_b | track | s_base_direct_overlap | shared_pd_targets | pk_detail | cross_mie | shared_ke | lincs_concordance | S_PK | S_PD_AOP | S_TX | S_ClinPGx | S_conv | S_indirect | interaction_class | rank |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| EXCLUDED FROM PORTFOLIO - data-driven rank-1 pair with a PK-PD self-contradiction | MDMA | FLUOXETINE | INCB x Psychiatric co-med | 5 | HTR2A/HTR2C/SLC6A2/SLC6A3/SLC6A4 | MDMA-/CYP2D6->FLUOXETINE(p=5.7);FLUOXETINE-/CYP2D6->MDMA(p=6.2);FLUOXETINE-/CYP2C19->MDMA( | 1 | 67 | 0.0 | 76.92307692307692 | 94.61202441813998 | 52.310374891020054 | 32.67823745729422 | 66.246 | 62.644 | Strong | 1 |
| RETIRED - former antagonism comparator | MIDAZOLAM | RISPERIDONE | INCB x Psychiatric co-med | 1 | KCNH2 |  | 1 | 21 | -0.1667 | 0.0 | 23.288640236648344 | 7.472910698717151 | 40.12981152582724 | 18.514 | 18.196 | Antagonistic/Mitigation | 434 |

- **caveat_pk_pd_conflict** `MDMA + FLUOXETINE` (S_conv=66.246, track_rank=1): Data-driven rank 1, but pharmacologically self-contradictory: fluoxetine's SERT blockade is the same action that blunts the SERT-mediated neurotoxicity of MDMA it is supposed to amplify. A PK-PD conflict pair. Corroboration is also absent: shared_pgx_genes_unique = 0 and zero FAERS co-reports of serotonin syndrome. Excluded from the Focus role and reported as a caveat instead of being deleted.
  - evidence: {'pk_direction': 'fluoxetine inhibits CYP2D6/CYP2C19/CYP3A4 -> raises MDMA exposure', 'pd_direction': 'fluoxetine blocks SLC6A4 (SERT) -> blocks the carrier MDMA needs for serotonergic neurotoxicity', 'shared_pgx_genes_unique': 0, 'faers_log_couse': 0.0, 'faers_cosignal_reports': 0, 'track_rank': 1, 'S_conv': 66.246}
- **caveat_retired_antagonism_pick** `MIDAZOLAM + RISPERIDONE` (S_conv=18.514, track_rank=388): Only 2 of 1261 pairs met the cut and they drew their signature exclusively from non-neural cancer lines (A549, VCAP, MCF7). The class label is still computed and reported for transparency, but it no longer selects a portfolio role.

## 3d. Ablation 1 - naive direct-overlap baseline vs 4-axis S_conv

| n_pairs | top50_baseline_le1 | top50_outside_baseline_top50 | top50_outside_baseline_top100 | median_rank_gain_top50 | max_rank_gain_top50 | n_pairs_baseline_tied_at_zero | n_pairs_with_zero_baseline | top50_zero_baseline | top50_zero_baseline_pct | top20_zero_baseline | spearman_base_vs_conv | mean_Sconv_baseline_zero | mean_Sconv_baseline_pos | n_cross_mie_pairs | n_cross_mie_zero_baseline |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1261 | 10 | 32 | 20 | 42.5 | 491 | 726 | 726 | 1 | 2.0 | 0 | 0.6513 | 10.295 | 24.028 | 663 | 215 |

S_base ties 726 pairs at zero and cannot rank them; the rank-gain metrics quantify how far the 4-axis score moves pairs that the naive direct-overlap baseline cannot separate

## 3e. Ablation 2 - circularity-free S_indirect (direct-overlap term removed from Axis 2)

S_indirect = 0.25*S_PK + 0.30*S_PD_AOP_indirect + 0.20*S_TX + 0.25*S_ClinPGx, where S_PD_AOP_indirect drops the direct shared-target term and redistributes its weight over cross-MIE/KE, STRING PPI and shared pathways. S_base appears nowhere in it.

| spearman_base_vs_indirect | spearman_conv_vs_indirect | top50_zero_baseline_indirect | top50_zero_baseline_indirect_pct | top100_zero_baseline_indirect | mean_Sindirect_baseline_zero | mean_Sindirect_baseline_pos |
|---|---|---|---|---|---|---|
| 0.5861 | 0.9936 | 1 | 2.0 | 8 | 10.54 | 22.54 |

### Discovery rate for pairs the baseline cannot see (S_base = 0 AND cross-MIE = 1)

| n_pairs | n_in_indirect_top50 | n_in_indirect_top100 | recovery_rate_top50_pct | recovery_rate_top100_pct | share_of_indirect_top50_pct | best_pair |
|---|---|---|---|---|---|---|
| 215 | 0 | 5 | 0.0 | 2.3 | 0.0 | ZOLPIDEM + DULOXETINE (S_indirect=38.883) |

## 3f. Top 10 by S_indirect

| drug_a | drug_b | track | s_base_direct_overlap | cross_mie | S_indirect | S_conv | rank |
|---|---|---|---|---|---|---|---|
| MDMA | FLUOXETINE | INCB x Psychiatric co-med | 5 | 1 | 62.644 | 66.246 | 1 |
| FENTANYL | FLUOXETINE | INCB x Psychiatric co-med | 4 | 1 | 59.445 | 62.403 | 2 |
| METHADONE | FLUOXETINE | INCB x Psychiatric co-med | 2 | 1 | 58.858 | 60.178 | 3 |
| METHADONE | SERTRALINE | INCB x Psychiatric co-med | 3 | 1 | 56.255 | 59.28 | 4 |
| METHYLPHENIDATE | FLUOXETINE | INCB x Psychiatric co-med | 3 | 1 | 55.337 | 56.174 | 6 |
| METHYLPHENIDATE | HALOPERIDOL | INCB x Psychiatric co-med | 3 | 1 | 54.281 | 54.82 | 9 |
| MDMA | DULOXETINE | INCB x Psychiatric co-med | 5 | 1 | 53.03 | 56.467 | 5 |
| FENTANYL | HALOPERIDOL | INCB x Psychiatric co-med | 4 | 1 | 53.027 | 55.356 | 8 |
| MDMA | HALOPERIDOL | INCB x Psychiatric co-med | 5 | 1 | 51.472 | 54.677 | 10 |
| MDMA | SERTRALINE | INCB x Psychiatric co-med | 5 | 1 | 51.362 | 55.461 | 7 |