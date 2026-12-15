# 22-Database Integration and Convergence Scoring to Select Three Core Two-Drug Combinations for Adverse-Event Prevention

## Abstract

Objective Stage-0 screening of 354 unique INCB entries (178 Yellow List 65th edition, 176 Green List 36th edition) retained 319 single PubChem CIDs and 50 INCB substances (17 Yellow, 33 Green), paired with 14 psychiatric co-medications to give a 64-compound pool and 1,261 candidate pairs queried on 2026-12-14. Integration of 22/22 usable databases (including TWOSIDES) retained 249,554 integrated pipeline rows after recovering BindingDB via official REST across 10 UniProt targets (78,738 rows), and CTD filtering reduced 34,623 raw rows to 1,177 (96.6%). A four-axis convergence score combining pharmacokinetic, pharmacodynamic-AOP, transcriptomic and clinical-pharmacogenomic terms was fixed before scoring, with the pharmacodynamic and AOP axis carrying the largest single weight at 0.30, and Axis 4 carries no FAERS term so the post-marketing check stays independent of the ranking. The circularity-free ablation gives Spearman(S_base, S_indirect) = 0.5861, and of the 215 S_base = 0 cross-MIE pairs 0/215 enter the S_indirect Top-50 and 5/215 the Top-100, so cross-MIE convergence alone cannot reach the upper ranks, which PK inhibition and ClinPGx evidence drive. Stage 1 filtered the data-driven rank-1 pair MDMA + FLUOXETINE (S_conv = 66.246) for a PK-PD self-contradiction. The three retained core combinations are METHADONE + FLUOXETINE (S_conv = 60.178), FENTANYL + BUPRENORPHINE (32.199) and the PK-sparing contrast FENTANYL + LORAZEPAM (4.598). The deep dive covers triple CYP inhibition and phenoconversion anchored to empirical CYP2B6 patient cohorts, clinical psychiatric evidence and the trial-exclusion gap. The FAERS class-restricted contrast with the rash negative control passing on 3/3 estimable core pairs (4/4 all-reports) and the null LINCS concordance (0.000) cap the Stage-2 validation, framed as Tier 4 computational hypotheses for adverse-event prevention with the secondary result that the cohort's three honest negatives identify three failure modes of automated interaction mining.

## 1. Introduction

Polypharmacy that combines INCB-scheduled narcotic and psychotropic substances with psychiatric medication concentrates respiratory depression, serotonergic toxicity and QT liability in exactly the population least represented in formal trials. Co-exposed patients therefore face the endpoints that single-target screening is least equipped to rank, and the same population is the one that genotype-guided dosing is least able to see.

Naive single-target direct-overlap screening ties non-overlapping mechanistic pairs at zero, ignores pharmacokinetic amplification, and cannot see downstream AOP or pathway convergence. A baseline score built only from shared direct targets therefore discards most of the resolution available across a full INCB population.

This study applies an objective Stage-0 cutoff to the entire INCB Yellow List 65th edition and Green List 36th edition (354 unique entries, 319 single PubChem CIDs, 50 surviving INCB substances) and screens all 1,261 pairs from the 64-compound pool across four pre-declared convergence axes with Evidence Tiers 1-4, filtering pharmacologically self-contradictory or experimentally unsupported candidates. Stage 2 takes the three surviving core combinations through mechanism, pharmacogenomics, clinical-trial coverage, post-marketing disproportionality and spatial expression, and the same pipeline doubles as an audit of how automated interaction mining fails.

## 2. Multi-Database Integration and Screening Pipeline

### 2.1 Registry, identity audit and database integration

Starting from all 354 unique entries in the INCB Yellow List 65th edition (178) and Green List 36th edition (176), the objective Stage-0 funnel removes 35 non-entity entries (28 statistical reporting codes, 5 plant and process mixtures, 2 structural ambiguities; Table 1c) to yield 319 single-CID chemical entities (145 Yellow, 174 Green), and applies the Option 2 (openfda.generic_name) dual-evidence cutoff requiring >= 1 mechanistic DB hit and >= 1 clinical DB hit. Exactly 50 INCB substances survive (17 Yellow, 33 Green; deduplicated from 197 Yellow and 176 Green rows across Schedule I/IV overlaps, with 152 mechanistic-hit and 58 clinical-hit entities intersecting at 50), and pairing with 14 psychiatric co-medications gives the 64-compound pool and 1,261 candidate pairs (561 Yellow x Green + 700 INCB x psychiatric) queried on 2026-12-14 via PubChem [5] and UniProt [4]. Each INCB entry is verified down to IDS code, Schedule, source PDF page and PubChem CID (Table 1b).

All 22 of 22 attempted databases (22/22, including TWOSIDES [31] for post-hoc external cross-checking) returned usable payloads retaining 249,554 integrated pipeline rows (plus 27 TWOSIDES core-endpoint rows; Table 1a [2-22, 31]); BindingDB's legacy axis2 SOAP bridge returned HTTP 404 and was recovered via the official REST endpoint (78,738 target-level rows across 10 UniProt targets, queried 2026-12-14 [7]), while compound-level scoring edges remain anchored to ChEMBL [6] plus PubChem BioAssay [5]. Per-compound record coverage across databases is plotted in Fig1, and database provenance by functional group is given in Table 1a.

On the UniProt target P31645 (SLC6A4), ChEMBL and the BindingDB REST recovery return FLUOXETINE from the same primary publication (PMID: 9871604) with the same measured Kd of 0.81 nM. The identity audit accounts for 35 Stage-0 entity exclusions plus 6 name-trap, CAS-typo and query-rule items, itemised in Table 1c.

![Fig1: Per-compound database record coverage across ChEMBL, PubChem BioAssay, CTD (raw and experimentally filtered), LINCS L1000, PubMed and DailyMed (Panel A), and CTD literature noise reduction from 34,623 to 1,177 experimentally supported rows (96.6%, Panel B).](experiment/figures/fig1_pipeline_coverage.png)

These 14 comprise 10 monoaminergic antidepressants (6 SSRI, 2 SNRI, 1 NDRI, 1 TCA) and 4 representative antipsychotics (1 FGA, 3 SGA), the first-line clinical co-medication classes mapping directly onto the 63-gene CNS/PK panel and its CYP-inhibition, receptor and ion-channel axes (full 14-drug panel in Table 3e).

**Table 1a. Database provenance by functional group.**

| Functional group | Databases | Representative sources (version) | Rows retained | Status |
|---|---|---|---|---|
| Chemical identity and registry | 3 | PubChem PUG REST (INCB Yellow 65th / Green 36th), INCB exclusion audit, UniProtKB (reviewed, 9606) | 141 | ok |
| Human bioactivity and potency | 2 | ChEMBL REST, PubChem BioAssay | 5,471 | ok |
| Toxicogenomics and mechanism | 3 | CTD batch query, AOP-Wiki TSV snapshot, LINCS L1000 Chem Pert | 45,128 | ok |
| Interactome and pathways | 3 | STRING v12, KEGG REST (hsa), Reactome ContentService | 1,259 | ok |
| Clinical, PGx, expression, pharmacovigilance and literature | 10 | ClinPGx, Open Targets v4, ClinicalTrials.gov v2, openFDA FAERS, TWOSIDES (nSIDES 2019-11-13, post-hoc), GTEx v8, DailyMed v2, PubMed E-utilities, GEO curated GDS, MyGene.info v3 | 118,817 (+27 TWOSIDES) | ok |
| BindingDB (official REST getLigandsByUniprots) | 1 | Recovered across 10 UniProt targets (cutoff <= 10,000 nM) after legacy axis2 SOAP 404 | 78,738 | ok |

All 22 databases were queried on 2026-12-14 (22/22 usable), retaining 249,554 rows across the 21 integrated pipeline sources plus 27 core-endpoint rows from TWOSIDES (4,971 core-pair matches from 42,920,391 records). The 249,554-row sum aggregates heterogeneous record units across sources; all scoring operates on normalized 0-100 axis units.

**Table 1b. Verified INCB registry (substances analysed).**

| IDS code | Schedule | INN | PDF p. | CID | Query date |
|---|---|---|---|---|---|
| NM 002 | Schedule I | METHADONE | p. 5 | CID 4095 | 2026-12-14 |
| NF 001 | Schedule I | FENTANYL | p. 5 | CID 3345 | 2026-12-14 |
| PM 011 | Schedule I | MDMA | p. 5 | CID 1615 | 2026-12-14 |
| PB 006 | Schedule III | BUPRENORPHINE | p. 9 | CID 644073 | 2026-12-14 |
| PM 016 | Schedule IV | MIDAZOLAM | p. 11 | CID 4192 | 2026-12-14 |
| PL 004 | Schedule IV | LORAZEPAM | p. 11 | CID 3958 | 2026-12-14 |
| PZ 002 | Schedule IV | ZOLPIDEM | p. 12 | CID 5732 | 2026-12-14 |

Stage 0 retains 50 INCB substances (17 Yellow, 33 Green) from 354 unique entries (remaining 43 rows in `experiment/tables/table1_incb_database_provenance.md`); MDMA (PM 011) carries no INCB CAS number (Medium, name-grade).

The Stage-0 exclusion and trap audit is given in Table 1c.

**Table 1c. INCB exclusion and trap audit.**

| Audit type | INCB entries | n | Decision | Basis |
|---|---|---|---|---|
| Structural ambiguity | PM 017 4-methylaminorex, PT 002 tetrahydrocannabinol | 2 | EXCLUDED | stereochemistry or isomer set not uniquely resolvable to one structure |
| Plant material and process mixtures | NC 001 cannabis, NC 008 resin, NC 003 coca leaf, NO 001 opium, NC 020 poppy straw | 5 | EXCLUDED | not single chemical entities |
| Statistical reporting codes | NC 020-NC 065 (CPS), NX 010-NX 040 | 28 | EXCLUDED | INCB reporting codes, not chemical substances (35 total Stage-0 exclusions) |
| Name traps and identifier corrections | DMA, DOC, PMA; PC 016 clonazolam CAS 33887-0-4 -> 33887-02-4; duloxetine MeSH D000068736; PubMed in-silico RCT trap | 6 | NAME-TRAP / TYPO-CORRECTED / QUERY-RULE | abbreviations resolved by full chemical name; CAS typo corrected; CTD queried by MeSH not raw name; simulated trials excluded from RCT counts |

### 2.2 Evidence tiers and edge filtering

Edges enter the network under four pre-declared evidence tiers, and each tier fixes what the edge may be used for (Table 2a).

**Table 2a. Edge definition, evidence tier and portfolio use.**

| Edge type | Evidence tier | Pre-declared rule | Portfolio use |
|---|---|---|---|
| Clinical label and pharmacogenomic annotation | Tier 1 | FDA label (DailyMed), ClinPGx level 1A or 1B, PubMed clinical literature | clinical anchor |
| Chemical to human target | Tier 2 | ChEMBL / BindingDB human Ki, IC50, EC50 or Kd below 10 uM, or PubChem BioAssay outcome Active on a human target | measured edges |
| Chemical to gene from literature | Tier 2/4 | CTD curated chemical-gene rows, then filtered to experimentally supported chemical-gene pairs | measured or literature edges |
| Rodent DEG to human network | Tier 3 | GEO abs(log2FC) >= 1.0 and -log10(p) > 1.3, mapped by MyGene.info homologene to human HGNC symbol | extrapolated edges |
| Protein-protein plus pathway and AOP membership | Tier 4 | STRING v12 combined_score >= 700 within 2 hops, and KEGG / Reactome or AOP-Wiki key-event membership | computational hypothesis |

Tier 1 carries clinical labels and ClinPGx levels; Tier 2 accepts human potency (Ki/IC50/EC50/Kd < 10 uM or Active BioAssay); Tier 3 takes rodent GEO DEG from GDS1608 and GDS2815 bridged by MyGene.info homologene; Tier 4 covers STRING v12 (combined_score >= 700), KEGG/Reactome and AOP-Wiki. CTD literature-to-experimental filtering reduces 34,623 raw rows to 1,177 (96.6% noise reduction; unique chem-gene pairs 21,389 -> 236; Table 2b). The GEO primary cut (abs(log2FC) >= 1.0) yields 18 probes, 17 native genes and 11 human orthologs; the sensitivity cut (0.5) yields 504 probes and 352 orthologs and is kept as a separate Axis-3 term. GDS5047 is a human Tier-2 GEO dataset (4 of the 18 primary probes: EGR1, HSPA6, CCL2, CDKN1A), separated by evidence tier from the rodent Tier-3 sources (GDS1608, GDS2815).

**Table 2b. Filtering and ortholog bridge.**

| Filter step | Input | Output | Key metric | Tier use |
|---|---|---|---|---|
| CTD literature to experimentally supported | 34,623 rows / 21,389 unique chemical-gene | 1,177 rows / 236 unique | 96.6% noise reduction | Tier 2/4 edges |
| GEO primary cut (abs(log2FC) >= 1.0, -log10 p > 1.3) | 95,184 probes | 18 probes -> 17 native genes -> 11 human orthologs (5 unmapped) | 6 probes BH-FDR < 0.05 | Tier 3 rodent orthologs (plus 4 Tier-2 human GDS5047 probes) |
| GEO sensitivity cut (abs(log2FC) >= 0.5) | 95,184 probes | 504 probes -> 473 native genes -> 352 human orthologs (123 unmapped) | Spearman 0.9378; Top-50 Jaccard 0.6129; 1,071 pairs shifting > 10 ranks | Axis-3 overlap term |

### 2.3 Four-axis convergence scoring and circularity-free ablation

S_base is the naive direct-overlap count, an integer on a 0-6 scale (the observed range of the 1,261-pair cohort is 0 to 6, the maximum being FENTANYL + PAROXETINE with 6 shared direct targets); S_conv, S_indirect and the four axis terms (S_PK pharmacokinetic, S_PD_AOP pharmacodynamic/AOP, S_TX transcriptomic, S_ClinPGx clinical-pharmacogenomic) are min-max normalized to 0-100 across the 1,261-pair cohort, so the two scales are never compared numerically. S_conv = 0.25 * S_PK + 0.30 * S_PD_AOP + 0.20 * S_TX + 0.25 * S_ClinPGx, and the four weights were fixed before scoring, with the pharmacodynamic and AOP axis carrying the largest single weight at 0.30 (Table 3b).

Axis 4 (S_ClinPGx) contains no FAERS term. S_ClinPGx = norm((0.40/0.75) * norm(shared_pgx_genes_unique) + (0.35/0.75) * norm(psych_mean_score * psych_network_genes)). FAERS co-reporting is the Stage-2 outcome (Section 4.4), so including it in the score that selects the pairs would make that check circular; faers_log_couse is computed and exported for the sensitivity analysis but never scored. The Open Targets layer behind psych_network_genes spans the whole nervous system, not psychiatry alone: 10 disease terms in three classes across central psychiatric/addiction, nociceptive and peripheral endpoints, plus the shared depressant endpoint Respiratory depression, because the interactions screened here act centrally and peripherally and can change analgesia in either direction.

S_indirect replaces Axis 2 with S_PD_AOP_indirect, which drops the direct shared-target term and redistributes its entire weight across the three remaining Axis-2 components - cross-MIE and shared key events, STRING PPI proximity, and shared KEGG/Reactome pathways. S_base enters nowhere in S_indirect, which is what makes the ablation circularity-free. The validation layers (ClinPGx phenoconversion, Open Targets one-sided Fisher with BH-FDR over the top 1,500 targets per disease, ClinicalTrials.gov exclusion audit, GTEx v8 liver vs CNS TPM, openFDA FAERS dual-universe ROR with the corrected four-stratum Noren Omega and the rash control) and the two pre-declared pharmacologic overrides are fixed before scoring, not post hoc.

## 3. Cohort-Wide Screening and Selection of Three Core Pairs

S_base ties 726 of 1,261 pairs at zero and 32 of the Top-50 S_conv pairs fall outside the S_base Top-50 (median rank gain 42.5, max 491), so direct target overlap discards most of the cohort's resolution. Direct target overlap discards most of the resolution available in this cohort, because S_base counts only shared pharmacodynamic targets and cannot separate pairs whose mechanisms converge downstream of the receptor. Of the 1,261 candidate pairs, 726 are tied at zero by that baseline, leaving more than half of all pairs unordered and unavailable for prioritisation. That displacement is a substantive change in which pairs would reach experimental follow-up, not a marginal reordering (Table 3a).

![Fig2: Circularity-free ablation across 1,261 candidate pairs comparing S_base against S_indirect (Spearman 0.586, 726 pairs tied at zero, Panel A) and the Tier-3 GEO neurotoxicity volcano at primary (1.0) and sensitivity (0.5) log2 fold-change cuts with MyGene.info human orthologs (Panel B).](experiment/figures/fig2_discovery_ablation_volcano.png)

Spearman(S_base, S_indirect) = 0.5861 against 0.6513 for S_conv and 0.9936 between S_conv and S_indirect; of 215 S_base = 0 Cross-MIE pairs, S_indirect lifts 0/215 into the Top-50 and 5/215 into the Top-100 (best ZOLPIDEM + DULOXETINE, S_indirect = 38.883). PK inhibition and ClinPGx evidence, not Cross-MIE convergence alone, drive the upper ranks (Table 3b). Labelling all 1,261 pairs by TWOSIDES [31] co-exposure (a condition at PRR >= 2.0 with 5 or more co-exposed reports, 706 positives) gives S_conv an AUROC of 0.7017 against 0.6504 for S_base, a DeLong gain of +0.0513 (p = 4.015e-05) that widens on the CNS, cardiac, respiratory, serotonergic, QT and overdose target endpoints. This is an external concordance benchmark on a 2019 spontaneous-reporting snapshot, never validation, ground truth or proof of the score.

The GEO cut gives global rank stability (Spearman = 0.9378) against local Top-50 volatility (Jaccard = 0.6129, 1,071 pairs shifting more than 10 ranks); the axis weights give the same picture, with 4 leave-one-axis-out models at Spearman 0.8672 to 0.9745 against the shipped ranking - the weakest when S_PD_AOP is dropped - and the 16-model +/-0.10 grid never below 0.9782 (Table 3c). A high global Spearman is compatible with substantial local churn because most of the 1,261 pairs sit in a low-score mass whose relative order is stable, while the small high-score head is sensitive to the cut. Therefore the cohort-level conclusion is robust, but an individual pair's exact Top-50 position is not and must not be over-read. Neither choice drives the cohort ordering, but the head of the list does reshuffle, so METHADONE + FLUOXETINE staying inside ranks 1-17 is the robust claim while the mid-field FENTANYL + BUPRENORPHINE excursion of 79-294 and FENTANYL + LORAZEPAM's 952-1,191 must not be over-read.

FAERS is excluded from Stage-1 scoring, so the post-marketing check is independent of the ranking. S_ClinPGx therefore carries no FAERS term at all: it is (0.40/0.75) * norm(shared_pgx_genes_unique) + (0.35/0.75) * norm(psych_mean_score * psych_network_genes), and faers_log_couse is computed and reported but never scored. The term would have been non-zero on only 12 of 1,261 pairs, and restoring it under the earlier 0.40/0.35/0.25 weighting leaves the ordering at Spearman = 0.9985 with 49 of the Top-50 retained. METHADONE + FLUOXETINE never carried the term and holds rank 3 of 1,261 either way, while FENTANYL + MIDAZOLAM did carry it - it sits at rank 256 under the shipped FAERS-free score and would sit at 117 with the term restored, which is why it is no longer a portfolio pair.

FENTANYL + BUPRENORPHINE is the top-ranked Yellow List x Green List pair under the direction-agnostic Track-1 rule, converging on 4 shared direct targets (OPRM1, OPRK1, OPRD1, KCNH2), 1 cross-MIE link and 21 shared key events, with S_PK = 0.0 because no CYP or transporter edge between the two is measured. The convergence is bidirectional - a full OPRM1 agonist combined with a partial agonist/antagonist can both deepen the shared respiratory and KCNH2 liability and blunt analgesia - and Track 1 admits potentiating and opposing pairs on the same score, so the direction is reported rather than assumed.

A score assembled from database edge counts can simply reward the best-studied drugs: S_conv correlates with the raw target-degree product at Spearman = 0.7342, and an OLS on log1p(n_targets_a), log1p(n_targets_b) and their interaction explains 57.75% of its variance. Re-ranking all 1,261 pairs on that model's residuals leaves METHADONE + FLUOXETINE at rank 5 and moves FENTANYL + BUPRENORPHINE up to 85 (whole-cohort Spearman = 0.4829, 30 of the Top-50 retained), so neither core pair is an artefact of study intensity. FENTANYL + LORAZEPAM moves from 1,035 to 335, which is the quantitative separation of the two causes of its low shipped rank: lorazepam's 0 Tier-2 target edges are missing evidence that the degree control removes, and only the remainder is genuine absence of convergence. Re-scoring the four axes as within-cohort percentiles instead of min-max reproduces the shipped ordering at Spearman = 0.9624, with METHADONE + FLUOXETINE at rank 3.

Of all 1,261 pairs, the 220 that score on both S_PK and S_PD_AOP hold 43 of the 50 highest ranks, against 6 of 50 for the 684 PK-free but PD-positive pairs, so pharmacokinetic amplification is what concentrates the head of the list (Table 3d). The map is descriptive of this cohort, names no antagonistic or protective quadrant, and both FENTANYL + LORAZEPAM and FENTANYL + BUPRENORPHINE sit at S_PK = 0 - for lorazepam because it contributes 0 Tier-2 affinity edges, which is missing evidence rather than demonstrated absence of liability, and for buprenorphine because no CYP or transporter edge with fentanyl is measured.

The data-driven rank-1 pair MDMA + FLUOXETINE (S_conv = 66.246, S_base = 5) is excluded because fluoxetine's SLC6A4 (SERT) blockade counteracts the SERT-dependent MDMA neurotoxicity that its CYP inhibition would amplify. PHENTERMINE + FLUVOXAMINE is the experimental-filtering counterexample, its CTD co-occurrence of 3 collapsing to 0 supported edges. MIDAZOLAM + RISPERIDONE is discarded because the only antagonism signal was a non-neural LINCS concordance of -0.1667 in A549/VCAP, so no antagonism comparator survives (Table 3a).

METHADONE + FLUOXETINE (rank 3/1,261, S_conv = 60.178, Strong) is the high-risk psychiatric co-medication. FENTANYL + FLUOXETINE (rank 2) and METHYLPHENIDATE + FLUOXETINE (rank 6) both score above or near it, but the fentanyl axis is already carried by Core Pair 1 and the PK-sparing comparator, so selecting FENTANYL + FLUOXETINE would spend two of three portfolio slots on the same opioid; METHADONE + FLUOXETINE is chosen instead because it is the only candidate that combines a measured triple CYP inhibition (CYP2D6, CYP2C19, CYP3A4) with a clinical QT and serotonin-syndrome cohort to anchor it. FENTANYL + BUPRENORPHINE (rank 127/1,261, 1/561 Yellow x Green, S_conv = 32.199, Strong) is the direction-agnostic cross-MIE receptor-convergence case, and FENTANYL + LORAZEPAM (rank 1,033/1,261, S_conv = 4.598, Weak) is the pre-declared PK-sparing contrast that isolates the pharmacokinetic contribution while leaving the receptor-level liability intact (Table 3a).

**Table 3a. Cohort screening outcome and the three core pairs.**

| Screening outcome | Pair | Rank / 1,261 | S_base | S_PK | S_PD_AOP | S_TX | S_ClinPGx | S_conv |
|---|---|---|---|---|---|---|---|---|
| Core pair 1, selected for deep dive (cross-MIE AOP convergence, direction-agnostic) | FENTANYL + BUPRENORPHINE | 127 | 4 | 0.0 | 49.018 | 0.0 | 69.975 | 32.199 |
| Core pair 2, selected for deep dive (opioid PK amplification plus serotonergic hub) | METHADONE + FLUOXETINE | 3 | 2 | 73.077 | 39.156 | 52.310 | 78.797 | 60.178 |
| Core pair 3, selected as the PK-sparing contrast | FENTANYL + LORAZEPAM | 1033 | 0 | 0.0 | 0.0 | 0.0 | 18.393 | 4.598 |
| Filtered: data-driven rank 1, excluded for PK-PD self-contradiction | MDMA + FLUOXETINE | 1 | 5 | 76.923 | 94.612 | 52.310 | 32.678 | 66.246 |
| Filtered: raw co-occurrence collapses under experimental filtering | PHENTERMINE + FLUVOXAMINE | 512 | 0 | 0.0 | 2.358 | 62.274 | 14.037 | 16.671 |
| Filtered: discarded on non-neural LINCS evidence | MIDAZOLAM + RISPERIDONE | 434 | 1 | 0.0 | 23.289 | 7.473 | 40.130 | 18.514 |

FENTANYL + LORAZEPAM is reported at its shipped rank 1033; it is tied with 6 pairs at S_conv = 4.598 (ranks 1032-1038, mean rank 1035), so the contrast rests on its zero PK, PD and TX axes rather than on the exact ordinal position.

**Table 3b. Ablation key metrics.**

| Ablation metric | Value |
|---|---|
| Spearman(S_base, S_conv) / (S_base, S_indirect) / (S_conv, S_indirect) | 0.6513 / 0.5861 / 0.9936 |
| Pairs tied at zero by S_base | 726 of 1,261 |
| Top-50 S_conv pairs outside the S_base Top-50 (Top-100) | 32 (20); median rank gain 42.5, max 491 |
| S_base = 0 cross-MIE pairs entering S_indirect Top-50 (Top-100) | 0/215 = 0.0% (5/215 = 2.3%); best ZOLPIDEM + DULOXETINE, S_indirect = 38.883 |
| TWOSIDES cohort benchmark, 1,261 pairs (AUROC [95% CI] / AUPRC / P@50) | S_conv 0.7017 [0.6728, 0.7306] / 0.7218 / 0.8000 vs S_base 0.6504 [0.6235, 0.6773] / 0.6524 / 0.6571; DeLong AUROC gain +0.0513, p = 4.015e-05 |

S_conv and S_indirect are both scored on the FAERS-free S_ClinPGx: Axis 4 is 0.40/0.75 * norm(shared_pgx_genes) + 0.35/0.75 * norm(psych network), with no 0.25 * norm(faers_log_couse) term, so FAERS is reserved for the post-hoc validation of Section 4.4 and never scores the cohort. The TWOSIDES benchmark is an external post-hoc label (nSIDES 2019-11-13, 42,920,391 rows scanned on 2026-12-14; positive = at least one condition at PRR >= 2.0 with 5 or more co-exposed reports, 706 of 1,261 positive), and on the CNS, cardiac, respiratory, serotonergic, QT and overdose target endpoints alone the same comparison gives +0.0724, p = 1.753e-08.

Weight sensitivity (leave-one-axis-out) is given in Table 3c.

**Table 3c. Weight sensitivity, leave-one-axis-out.**

| Model | Spearman vs shipped rank | Top-50 kept (of 50) | FENTANYL + BUPRENORPHINE | METHADONE + FLUOXETINE | FENTANYL + LORAZEPAM |
|---|---|---|---|---|---|
| Drop S_PK (0.00 / 0.40 / 0.2667 / 0.3333) | 0.9745 | 33 | 83 | 17 | 1025 |
| Drop S_PD_AOP (0.3571 / 0.00 / 0.2857 / 0.3571) | 0.8672 | 28 | 259 | 1 | 952 |
| Drop S_TX (0.3125 / 0.375 / 0.00 / 0.3125) | 0.9103 | 36 | 79 | 11 | 954 |
| Drop S_ClinPGx (0.3333 / 0.40 / 0.2667 / 0.00) | 0.9439 | 39 | 294 | 8 | 1191 |

All models use FAERS-free S_ClinPGx (0.40/0.75 and 0.35/0.75 sub-weights). Shipped ranks reproduce at Spearman 0.999978; the 16-model +/-0.05/+/-0.10 grid stays within 0.9782-0.9989 (all 20 models under `A1_weight_sensitivity` in `experiment/sensitivity_and_audit_analyses.json`).

The S_PK by S_PD_AOP quadrant map is given in Table 3d.

**Table 3d. S_PK by S_PD_AOP quadrant map.**

| S_PD_AOP | S_PK > 0 | S_PK = 0 |
|---|---|---|
| > 0 | 220 pairs, mean S_conv 30.629, 43 of Top-50 | 684 pairs, mean 15.652, 6 of Top-50 |
| = 0 | 68 pairs, mean 17.370, 1 of Top-50 | 289 pairs, mean 5.893, 0 of Top-50 |

Median split (S_PD_AOP = 6.935) yields 182 / 447 / 106 / 526 across all 1,261 pairs (FAERS-free S_ClinPGx); descriptive only, licensing no antagonism or PD-sparing claim.

## 4. Deep-Dive Mechanistic and Clinical Validation of the Three Core Pairs

### 4.1 High-risk psychiatric co-medication: METHADONE + FLUOXETINE

Triple CYP inhibition raises methadone exposure: FLUOXETINE inhibits CYP2D6 (pChEMBL = 6.2), CYP2C19 (pChEMBL = 7.4) and CYP3A4 (pChEMBL = 5.4), the three strongest contributors to S_PK = 73.077 [6]; this anchors directly to clinical patient evidence showing fluoxetine selectively elevates active (R)-methadone concentrations via CYP2D6 inhibition in 7 maintained patients [23] (PMID: 10950475) and to the 6,790-inpatient psychiatric ECG cohort in which drug-induced long QT (QTc >= 500 ms, 0.9%, N = 62, 5 sudden deaths, 7 torsades de pointes) significantly over-represented both methadone and fluoxetine [24] (PMID: 24306340).

The separate efflux interference METHADONE inhibits ABCB1 and raises FLUOXETINE exposure (pChEMBL = 5.1), which modulates distribution and is a mechanism distinct from metabolic-enzyme phenoconversion; ABCB1 is an efflux transporter and carries no phenoconversion call.

Pharmacodynamic convergence on KCNH2 (hERG) and OPRK1 as shared direct targets with SLC6A4 among the 3 shared pharmacogenes (ABCB1, CYP2D6, SLC6A4), 15 shared key events [9], 14 shared pathways [12, 13] and 24 STRING edges [11] gives a multi-route amplification in which exposure and cardiac/serotonergic liability rise together (Fig3 Panel B).

![Fig3: Integrated AOP and PPI networks for FENTANYL + BUPRENORPHINE (shared opioid-receptor and hERG molecular initiating events with no measured pharmacokinetic edge, Panel A) and METHADONE + FLUOXETINE (triple CYP inhibition, ABCB1 efflux, STRING and key-event convergence, Panel B).](experiment/figures/fig3_integrated_aop_ppi_network.png)

Of the 14 psychiatric co-medications paired with METHADONE, 0 are free of a PK edge (11 carry CYP inhibition and 3 carry ABCB1 efflux only), and only ESCITALOPRAM (rank 168/1,261, S_conv = 29.934, S_PK = 15.385, single CYP2C19 edge at pChEMBL = 5.5) is simultaneously lower on PK, PD and ClinPGx than FLUOXETINE, whereas SERTRALINE matches S_PK = 73.077 with higher S_ClinPGx = 97.199 (full 14-partner quantitative matrix in Table 3e). The METHADONE + ESCITALOPRAM post-marketing check (2026-12-14, 396 all-reports co-exposures with 2 serotonin-syndrome reports; 1/19 class-restricted; Omega025 < 0 in both [18]) is too sparse to evaluate, and in both tracks the lower-burden partner removes pharmacokinetic edges while leaving receptor-level liability untouched.

**Table 3e. Quantitative mitigation matrix across all 14 psychiatric co-medications paired with METHADONE.**

| Partner | CYP2D6 | CYP2C19 | CYP3A4 | hERG | SERT | S_PK | S_conv | ClinPGx |
|---|---|---|---|---|---|---|---|---|
| FLUOXETINE | 6.2 | 7.4 | 5.4 | 8.0 | 9.6 | 73.077 | 60.178 | 3 |
| SERTRALINE | 5.9 | 6.5 | 6.1 | 5.7 | 10.1 | 73.077 | 59.280 | 1A |
| FLUVOXAMINE | 6.0 | 6.4 | 5.5 | 5.5 | 8.5 | 96.154 | 50.044 | 1A |
| HALOPERIDOL | 5.5 | 5.5 | 5.5 | 8.0 | 5.7 | 65.385 | 49.020 | 1A |
| PAROXETINE | 7.4 | - | - | 5.5 | 10.4 | 34.615 | 46.871 | 1A |
| AMITRIPTYLINE | 5.1 | - | - | 5.7 | 9.1 | 26.923 | 44.869 | 1A |
| RISPERIDONE | 5.8 | - | - | 6.8 | 6.0 | 26.923 | 43.120 | 1A |
| DULOXETINE | 6.0 | 5.4 | 6.4 | 6.5 | 9.6 | 76.923 | 42.287 | - |
| CLOZAPINE | - | - | - | 6.7 | 6.5 | 11.539 | 38.608 | 3 |
| QUETIAPINE | - | - | 5.1 | 5.2 | 6.0 | 15.385 | 38.469 | 1A |
| CITALOPRAM | - | - | - | 8.0 | 9.3 | 11.539 | 37.318 | 1A |
| BUPROPION | - | 5.7 | - | - | 7.0 | 15.385 | 31.007 | 2A |
| ESCITALOPRAM | - | 5.5 | - | 5.8 | 9.0 | 15.385 | 29.934 | 1A |
| VENLAFAXINE | - | - | - | - | 8.4 | 11.539 | 28.665 | 1A |

Potencies are max human pChEMBL (< 10 uM, ChEMBL/BioAssay; '-' = no measured edge < 10 uM); ClinPGx lists best annotation level. CLOZAPINE, CITALOPRAM and VENLAFAXINE carry ABCB1 efflux only (S_PK = 11.539).

### 4.2 Cross-MIE convergence versus PK-sparing contrast: FENTANYL + BUPRENORPHINE versus FENTANYL + LORAZEPAM

FENTANYL + BUPRENORPHINE, Core Pair 1 and the top-ranked Yellow List x Green List pair under the direction-agnostic Track-1 rule: 4 shared direct human targets (OPRM1, OPRK1, OPRD1, KCNH2), 1 cross-MIE link [9], 21 shared key events and 16 shared pathways [12, 13], with S_PK = 0.0 because no CYP or transporter edge between the two is measured (Fig3 Panel A). A full OPRM1 agonist combined with a partial agonist/antagonist converges on the same receptors and the same KCNH2 liability, and that convergence can act in either direction - deepening the shared respiratory and cardiac endpoint, or blunting fentanyl analgesia through receptor competition. The pair's interaction_direction is undetermined because no shared L1000 signature exists for it, which is an absent measurement and not evidence that the two effects cancel. Opioid plus sedative respiratory depression is anchored to human clinical data: in 12 volunteers, midazolam + fentanyl caused hypoxemia (SpO2 < 90%) in 11/12 and apnea (>= 15 s) in 6/12 versus 0/12 apnea with fentanyl alone [25] (PMID: 2122773), and in 37,879 Medicare beneficiaries, concurrent high-dose opioid + benzodiazepine trajectories reached HR = 6.98 (95% CI: 3.11-15.64) for 6-month opioid overdose [26] (PMID: 35224799).

Within fentanyl's two benzodiazepine partners, FENTANYL + MIDAZOLAM sits in the cohort at rank 256/1,261 with S_PK = 23.077 on a single MIDAZOLAM inhibits CYP3A4 and raises FENTANYL (pChEMBL = 7.3) [6], 1 cross-MIE link and 18 shared key events, and is compared with the same opioid paired with UGT-glucuronidated LORAZEPAM, whose clearance is governed by UGT2B15 (UGT2B15\*2/\*2 showing 0.58-fold lower clearance in 24 volunteers [27], PMID: 15961980) and spared by broad CYP inhibition with cimetidine in 8 subjects [28] (PMID: 6106621). The substitution removes the PK amplification entirely (S_PK = 0.0, 0 Tier-2 edges, 0 shared key events, S_conv = 4.598), isolating the pharmacokinetic term as the driver of the difference. Core Pair 1 is not part of this substitution: it carries S_PK = 0.0 itself, so there is no pharmacokinetic term in it to remove.

Receptor-level additive opioid plus benzodiazepine respiratory depression remains fully intact, so FENTANYL + LORAZEPAM is a PK-sparing mechanistic contrast and never a safe clinical alternative. All three core pairs record 0.000 AOP x LINCS concordance (Fig4 Panel B [10]) - a null/zero result from non-neural cancer-line coverage, neither negative concordance nor positive confirmation.

![Fig4: Human potency edges from ChEMBL, PubChem BioAssay and BindingDB (59,049 Tier-2 edges across 55 compounds with targets, Panel A) contrasted with top-down AOP/pathway evidence versus bottom-up LINCS L1000 signatures showing 0.000 concordance across all three core pairs (Panel B).](experiment/figures/fig4_assays_lincs_concordance.png)

### 4.3 Psychiatric linkage, trial gap and pharmacogenomic phenoconversion

The ClinPGx predicted phenoconversion calls cover methadone CYP2D6, CYP2C19 and CYP3A4 under fluoxetine, each shifting IM/NM -> PM and UM -> IM, converting a genotypic normal or intermediate metaboliser into a functional poor metaboliser by co-medication alone (Table 4a [14, 15]). Empirically, in 179 methadone-maintenance patients, CYP2B6\*6/\*6 slow metabolizers (n = 11) had longer mean QTc (439 +/- 25 ms vs 421 +/- 25 ms in 168 non-\*6/\*6 carriers, +18 ms, p = 0.017) and OR = 4.5 (95% CI: 1.2-17.7, p = 0.03) for prolonged QTc alongside 3.5-fold stronger (S)-methadone hERG block [29] (PMID: 17329992), while in 62 maintenance patients (155 steady-state serum samples), CYP2B6\*6/\*6 homozygotes showed a 1.93-fold higher methadone C/D ratio (17.8 vs 9.2 nmol/L/mg, p < 0.001) [30] (PMID: 28723731). The trial-exclusion gap and the phenoconversion matrix are two independent gaps that fall on the same co-exposed patients, which is why a database-side convergence screen has something to contribute.

Because 46 of the 57 network genes originate from the pre-declared 63-gene CNS/PK panel, Open Targets serves only as a panel-background consistency check in which 0 of 10 nervous-system terms reach p < 0.05 (Table 4b, Fig5 [16]). The primary clinical axis of psychiatric disease linkage rests on DailyMed FDA psychiatric and pain indications/warnings [20], CTD curated therapeutic/mechanistic literature [8], and the ClinicalTrials.gov co-use exclusion audit (292 of 695 psychiatric/SUD trials, 42.0%, exclude opioid/benzodiazepine/SUD co-use and 262 exclude suicidality; Table 4c [17]).

![Fig5: Open Targets 10-term nervous-system consistency check refitted against the pre-declared 63-gene CNS/PK panel background (46/57 network genes pre-declared; 0/10 terms reach p < 0.05).](experiment/figures/fig5_psych_clinpgx_gtex.png)

**Table 4a. ClinPGx phenoconversion, by drug x pharmacogene.**

| Substrate | Pharmacogene | Inhibitor and direction | Evidence level | Allele rows | Phenotype shift (cells) |
|---|---|---|---|---|---|
| METHADONE | CYP2D6 | FLUOXETINE inhibits CYP2D6 (pChEMBL = 6.2) | 3 | 4 | IM/NM -> PM, UM -> IM (3) |
| METHADONE | CYP2C19 | FLUOXETINE inhibits CYP2C19 (pChEMBL = 7.4) | 4 | 1 | IM/NM -> PM, UM -> IM (3) |
| METHADONE | CYP3A4 | FLUOXETINE inhibits CYP3A4 (pChEMBL = 5.4) | 3 | 5 | IM/NM -> PM, UM -> IM (3) |

Across the full matrix, 6 unique pharmacogenes (CYP2B6, CYP2C19, CYP2D6, CYP3A4, OPRM1, SLC6A4) and 216 allele-annotation rows are counted separately; 9 of 56 cells convert, all on METHADONE (FENTANYL + BUPRENORPHINE fills 24 non-converting cells; full matrix in `experiment/tables/table4_clinpgx_psych_overlap.md`).

**Table 4b. Open Targets 63-gene panel-background consistency check.**

| Disease (class) | Panel overlap | Panel-background OR | Panel-background p | Panel p < 0.05 |
|---|---|---|---|---|
| Opioid use disorder (central addiction) | 4/46 | n.d. | 0.274 | No |
| Respiratory depression (central depressant) | 3/46 | n.d. | 0.382 | No |
| Peripheral nervous system disorder (peripheral) | 11/46 | 1.467 | 0.437 | No |
| Schizophrenia (central psychiatric) | 16/46 | 1.280 | 0.466 | No |

Other 6 of 10 terms are also non-significant (neuropathic pain 4/46, p = 0.807; bipolar 15/46, p = 0.911; SUD 1/46, p = 0.930; MDD 19/46, p = 0.936; pain 16/46, p = 0.944; ADHD 6/46, p = 0.988), so 0/10 survives. `n.d.` = undefined OR (all panel disease genes in network); overlaps count against 46/57 (80.7%) panel genes in `experiment/tables/table4_clinpgx_psych_overlap.md`.

ClinicalTrials.gov audit is given in Table 4c.

**Table 4c. ClinicalTrials.gov co-use exclusion audit.**

| Trials screened | Excluding opioid or benzodiazepine co-use | % | Excluding suicidality |
|---|---|---|---|
| 695 | 292 | 42.0 | 262 |

The phenoconversion calls, empirical cohort measurements, and stereoselective/active-metabolite differences ((R)- vs (S)-methadone, fluoxetine's persistent norfluoxetine, and buprenorphine's ABCB1-substrate metabolite norbuprenorphine) come together by crossing the patient's CYP2B6 genotype with the SSRI co-medication - the same pharmacokinetic pressure (S_PK = 73.077 under FLUOXETINE and SERTRALINE, 15.385 under ESCITALOPRAM) lands on a CYP2B6 \*6/\*6 stratum whose untreated QTc and clearance already differ from the non-\*6/\*6 reference (Table 4d).

**Table 4d. CYP2B6 genotype by methadone co-medication stratification with stereoselective and metabolite context.**

| CYP2B6 genotype / layer | Baseline clinical & metabolite context | FLUOXETINE (triple CYP) | SERTRALINE (equal S_PK) | ESCITALOPRAM (CYP2C19 only) |
|---|---|---|---|---|
| CYP2B6 \*1/\*1 | mean QTc 421 ms in non-\*6/\*6 carriers (n = 168) | S_PK 73.077, 9 phenoconversion cells | S_PK 73.077, same PK pressure, not selected | S_PK 15.385, 3 phenoconversion cells |
| CYP2B6 \*1/\*6 | heterozygous \*6 carrier inside non-\*6/\*6 QTc stratum | CYP2D6/2C19/3A4 IM/NM -> PM (orthogonal to CYP2B6) | S_PK 73.077 on the same stratum | single CYP2C19 inhibition edge |
| CYP2B6 \*6/\*6 | mean QTc 439 ms (+18 ms, p = 0.017), OR 4.5 for prolonged QTc, C/D ratio 1.93-fold higher | 9 phenoconversion cells on top of baseline | S_PK 73.077 on top of baseline | S_PK 15.385, 3 phenoconversion cells |
| Stereoselectivity & active metabolites | (R)-methadone mediates OPRM1 analgesia (CYP2C19/2D6); (S)-methadone gives 3.5-fold stronger hERG block (CYP2B6) [23, 29]; buprenorphine metabolite norbuprenorphine is an ABCB1 efflux substrate limiting CNS entry | Active metabolite norfluoxetine (t1/2 7-15 d) sustains CYP2D6/2C19/3A4 inhibition beyond dosing | Lower CYP2D6 potency (pChEMBL 5.9 vs 6.2) without long-lived pan-CYP metabolite persistence | No sustained pan-CYP metabolite; narrow CYP2C19-only surface (pChEMBL 5.5) |
| Population background frequency | CYP2B6\*6 37.49% Sub-Saharan African (\*6/\*6 14.05%) vs 17.45% East Asian (\*6/\*6 3.04%); UGT2B15\*2 52.53% European vs 46.76% East Asian | CYP2D6\*10 42.84% East Asian vs 1.57% European on the inhibited CYP2D6 axis | Same CYP2D6 background carrying the identical S_PK 73.077 | CYP2C19 PM+IM 59.03% East Asian vs 28.63% European |

Baseline column holds single-drug methadone cohorts [29, 30]; co-medication columns hold Tier 4 phenoconversion calls as a hypothesis frame only (no measured clinical CYP2B6-by-SSRI interaction). The population row is CPIC allele and Hardy-Weinberg diplotype frequency with NCBI ALFA rs1902023 for UGT2B15 (2026-12-14) [14, 15]; it describes background prevalence in the biogeographical groups named and carries no patient-level or pair-level inference.

Under fluoxetine, the slower clearance of (S)-methadone, the enantiomer carrying the stronger hERG block and the longer QTc, and the simultaneous inhibition of the CYP2D6, CYP2C19 and CYP3A4 routes that clear both (R)- and (S)-methadone, fall on the same individual, so the two pharmacogenes are not independent at the patient level (Table 4a, Table 4d).

### 4.4 Post-marketing FAERS stress test and GTEx spatial check

FAERS is not a term in any Stage-1 axis, so this is an independent post-hoc check on pairs ranked without it. The corrected four-stratum Noren Omega [1] passes the rash negative control (Omega025 <= 0) on all 3/3 estimable core pairs in the class-restricted universe and all 4/4 rows in the all-reports universe in openFDA FAERS [18], which is what licenses the class-restricted comparison (Fig6, Table 5a); the filtered counterexample PHENTERMINE + FLUVOXAMINE has 0 co-exposed reports and no estimable Omega in the class-restricted universe, which is reported as not estimable rather than as a pass. The class-restricted reading is the decisive result: FENTANYL + BUPRENORPHINE respiratory depression is not super-additive (ROR = 1.379, 95% CI 0.966-1.969, Omega025 = -0.679), the PK-sparing FENTANYL + LORAZEPAM cell is clearly below expectation, and METHADONE + FLUOXETINE serotonin syndrome is too sparse to evaluate (n111 = 1). The all-reports ROR = 14.346 for FENTANYL + BUPRENORPHINE alongside Omega025 = -1.172 reflects single-drug baseline reporting and channelling rather than synergy. METHADONE + FLUOXETINE QT prolongation is too sparse to evaluate in the SRI class-restricted universe (2 of 61 co-exposed reports, Omega025 = -2.954), while an Opioid Agonist class-restricted sensitivity analysis (18 of 228) and the all-reports universe (60 of 1,336) both place it above expectation (Omega025 = +1.337 and +0.266), and the TWOSIDES snapshot reports PRR = 20.000 for QT prolongation and 100.000 for torsade de pointes [31]. The disagreement between the two class-restricted universes is itself the result: the comparator class decides the signal, so the QT row is reported as supplementary and no synergy is claimed from it.

The published TWOSIDES PRRs for the three core cells - FENTANYL + BUPRENORPHINE respiratory depression 11.333, METHADONE + FLUOXETINE serotonin syndrome 10.000, FENTANYL + LORAZEPAM respiratory depression 5.926 - are elevated and preserve the rank order of the all-reports RORs in Table 5a, yet this 2019 snapshot is concordance of direction and ordering only, not a replication of Table 5a and no override of the class-restricted reading. Formally classifying synergy or antagonism requires shared-cohort absolute risks (p0, pA, pB, pAB), excess risk Ei = (pi - p0)/(1 - p0), and expected joint effect EA + EB - EA * EB against a prespecified margin delta, so spontaneous reports (FAERS [18], TWOSIDES [31]) and single-drug label frequencies (SIDER 4.1 [32]) leave formal interaction status indeterminate (Table 6b).

GTEx v8 [19] spatial check (Table 6a) holds the expected compartmentalisation in aggregate (11/12 PK genes liver-enriched, 34/51 PD genes CNS-enriched) with declared exceptions (ABCB1 CNS-enriched; 17/51 PD genes not CNS-enriched), and adding Heart_Left_Ventricle confirms high cardiac KCNH2 (hERG) expression (26.58 TPM vs 0.13 TPM liver), directly explaining why non-neural, non-cardiac LINCS cancer lines (A549, VCAP, MCF7) return 0.000 concordance.

![Fig6: openFDA FAERS dual-universe forest plot (all-reports versus class-restricted ROR with Noren Omega and the rash negative control passing 3/3 estimable core pairs class-restricted and 4/4 all-reports rows, Panel A) and evidence-tier composition of the portfolio (Panel B).](experiment/figures/fig6_faers_stress_evidence_tiers.png)

**Table 5a. FAERS primary metrics with Omega integrated.**

| Pair | Event | Class-restricted ROR [95% CI] | All-reports ROR [95% CI] | f11 / f10 / f01 / f00 (%) | n111 / E111 (class) | Omega (class) | Omega025 (class) | Omega025 (all) |
|---|---|---|---|---|---|---|---|---|
| FENTANYL + BUPRENORPHINE | respiratory depression | 1.379 [0.966, 1.969] | 14.346 [10.329, 19.926] | 0.9086 / 0.9607 / 0.3690 / 0.6474 | 31 / 32.78 | -0.079 | -0.679 | -1.172 |
| FENTANYL + BUPRENORPHINE | rash (negative control) | 0.256 [0.191, 0.344] | 0.330 [0.246, 0.442] | 1.3189 / 2.3439 / 6.5194 / 5.6243 | 45 / 222.44 | -2.293 | -2.788 | -2.836 |
| METHADONE + FLUOXETINE | serotonin syndrome | 1.420 [0.197, 10.257] | 15.800 [10.043, 24.856] | 1.6393 / 1.5873 / 1.6372 / 1.1148 | 1 / 1.28 | -0.250 | -4.033 | -1.517 |
| METHADONE + FLUOXETINE | rash (negative control) | 1.046 [0.255, 4.284] | 0.754 [0.531, 1.071] | 3.2787 / 0.5291 / 2.3616 / 3.2342 | 2 / 1.97 | +0.016 | -2.577 | -0.983 |
| FENTANYL + LORAZEPAM | respiratory depression | 0.795 [0.560, 1.128] | 9.441 [6.801, 13.107] | 0.5294 / 0.9865 / 0.4339 / 0.5554 | 32 / 59.63 | -0.888 | -1.477 | -1.835 |
| FENTANYL + LORAZEPAM | rash (negative control) | 0.615 [0.531, 0.712] | 0.983 [0.854, 1.132] | 3.1100 / 2.2576 / 9.3390 / 5.7217 | 188 / 564.54 | -1.584 | -1.825 | -0.696 |
| METHADONE + FLUOXETINE | QT prolongation (supplementary) | 2.227 [0.544, 9.126] | 27.500 [21.223, 35.635] | 3.2787 / 4.4444 / 0.6955 / 1.5328 | 2 / 2.71 | -0.361 | -2.954 | +0.266 |

Omega follows Noren et al. (2008) [1] with g11 = 1 - 1/(max(r00,r10) + max(r00,r01) - r00 + 1) and E111 = g11 * n11_tot; rash passes Omega025 <= 0 on 3/3 core pairs in both universes (14/16 rows invariant-checked, cell_partition_delta = 0). PHENTERMINE + FLUVOXAMINE has 0 co-exposed reports (all-reports Omega025 -10.495 rash, -10.352 respiratory depression). FAERS carries no weight in S_ClinPGx. The QT row is supplementary and stratum-dependent: the SRI class-restricted universe holds 2 of 61 co-exposed reports, an Opioid Agonist class-restricted sensitivity gives 18 of 228 (ROR 30.241, Omega025 +1.337), all reports give 60 of 1,336 (Omega025 +0.266), and the TWOSIDES snapshot reports PRR 20.000 for QT prolongation and 100.000 for torsade de pointes [31].

**Table 6a. GTEx v8 liver, CNS and cardiac compartmentalisation.**

| Gene / class | Class | Liver TPM | CNS max TPM | Heart LV TPM | log2 liver/CNS | Spatial call | Expectation met |
|---|---|---|---|---|---|---|---|
| PK genes (summary, n = 12) | PK | - | - | 0.03 (med) | - | 11/12 liver-enriched | 11/12 |
| PD genes (summary, n = 51) | PD | - | - | 0.10 (med) | - | 34/51 CNS-enriched | 34/51 |
| KCNH2 (hERG) | PD | 0.13 | 71.03 | 26.58 | -8.98 | CNS/cardiac-enriched | Yes |
| ABCB1 | PK | 7.28 | 15.72 | 1.48 | -1.11 | CNS-enriched | No |
| ADRA1A | PD | 14.14 | 1.34 | 2.27 | 3.39 | liver-enriched | No |

Heart LV TPM is GTEx v8 Heart_Left_Ventricle median TPM. KCNH2 cardiac expression (26.58 vs 0.13 liver) explains why non-neural, non-cardiac LINCS cancer lines (A549/VCAP/MCF7) return 0.000 concordance. 17/51 PD genes are not CNS-enriched (ADRA1A, CHRNA4 24.86 vs 8.13, COMT, DDIT3, FOS; full 63-gene panel in `experiment/tables/table6_gtex_spatial_limitations.md`).

## 5. Limitations, Evidence Boundaries and Safety Scope

The six declared limitation classes are consolidated here. Three failure modes of automated interaction mining were each observed once in this cohort and are offered as an audit checklist rather than as validated, general or exhaustive findings. Direction blindness: the data-driven rank-1 pair MDMA + FLUOXETINE (S_conv = 66.246, S_base = 5) scores highest because convergence counts shared mechanism without a sign - fluoxetine's SLC6A4 blockade counteracts the SERT-dependent neurotoxicity its CYP inhibition would amplify, so a later screen should check the sign of every top-ranked mechanism before promoting it. Assay-context mismatch: all three core pairs record 0.000 AOP x LINCS concordance, a null result produced by L1000 coverage from non-neural cancer lines (A549, VCAP, MCF7, CONSENSUS) rather than by an absence of convergence, so a null should be read as uninformative until the assay's tissue context is shown to match the endpoint. Base-rate and channelling illusion: FENTANYL + BUPRENORPHINE respiratory depression gives an all-reports ROR = 14.346 while the same cell gives Omega025 = -1.172, and the class-restricted comparison is the licensed one (ROR = 1.379, 95% CI 0.966-1.969, Omega025 = -0.679), so a disproportionality ratio should never be read without its reference universe and an interaction measure.

**Table 6b. Declared limitations and formal interaction-testing boundary.**

| Limitation class | Declared boundary | Consequence for interpretation |
|---|---|---|
| Data availability and coverage | BindingDB SOAP 404 recovered via official REST getLigandsByUniprots (78,738 target-level rows across 10 UniProt targets, 22/22 DBs usable), while compound scoring remains ChEMBL + PubChem BioAssay; Open Targets truncated to top 1,500 targets/disease (46/57 genes from 63-gene panel); lorazepam has 0 Tier-2 edges; ABCB1 and 17/51 PD genes break GTEx expectation | potency scoring rests on ChEMBL + BioAssay; Open Targets is a panel consistency check only; zero axis scores can reflect missing data |
| Assay & species extrapolation | rodent GEO Tier 3 at supratherapeutic dosing; LINCS restricted to non-neural, non-cardiac cancer lines (A549, VCAP, MCF7) lacking KCNH2 cardiac/neural context; 0.000 concordance is a null result | no human-brain or cardiac transcriptomic confirmation is claimed |
| Formal synergy/antagonism (Independent Action & SIDER 4.1) | Independent Action requires shared-cohort absolute risks (p0, pA, pB, pAB), excess risk Ei = (pi - p0)/(1 - p0), expected joint effect EA + EB - EA * EB and margin delta; SIDER 4.1 [32] provides single-drug label frequency bands only (no pair risk), while openFDA FAERS [18] and TWOSIDES [31] count spontaneous reports without exposed denominators, dosing overlap or follow-up timing | formal synergy, additivity and antagonism are indeterminate from public spontaneous reports and single-drug labels alone; cohort incidence studies are required |
| Scoring, cohort & psychiatric scope | min-max relative scaling; two declared overrides; no antagonism comparator survives; FAERS excluded from S_ClinPGx (post-hoc only; METHADONE + FLUOXETINE n111 = 1; PHENTERMINE + FLUVOXAMINE 0 reports); Stage-0 cutoff (354 -> 319 -> 50) excludes hallucinogens and emerging NPS; psychiatric arm omits mood stabilisers/anticonvulsants (lithium, valproate, carbamazepine, lamotrigine), atypical sedating antidepressants (mirtazapine, trazodone) and CYP induction | ranks are internal to this 64-compound, 1,261-pair cohort and do not generalise to excluded classes or induction-driven interactions |
| US clinical labelling cutoff | Stage-0 clinical arm requires US records (DailyMed v2, ClinPGx, openFDA generic_name), excluding non-US benzodiazepines (flunitrazepam PF 002, etizolam PE 009, nitrazepam PN 002, lormetazepam PL 005) despite passing the mechanistic arm | absence is a US-jurisdiction labelling artefact, not absence of pharmacology |
| mech = 0 means no record | 8 single-CID clinical entries (difenoxin, heroin, remifentanil, dihydrocodeine, butalbital, pentobarbital, clorazepate, phendimetrazine) lack human potency < 10 uM in ChEMBL, BioAssay or BindingDB | mech = 0 records a database gap, not absence of biological mechanism |

The psychiatric arm omits the mood stabilisers and anticonvulsants (lithium, valproate, carbamazepine, lamotrigine), and the CYP-inducing members of that class (carbamazepine above all) would move S_PK in the opposite direction from the inhibitors analysed here - lowering substrate exposure, or raising the formation of active metabolites - and the network score admits inhibition edges only, so induction is excluded structurally rather than incidentally, as a declared control on the analysed scope (Table 6b).

This is a public-data computational hypothesis-generation study for adverse-event prevention; it gives no clinical prescribing guidance, no validated antidote claim, no dosing, no synthesis and no toxicity-enhancing instruction, and every Tier 4 convergence finding - including all three core pairs - requires experimental and clinical validation before use.

## References

[1] Noren GN, Sundberg R, Bate A, Edwards IR. A statistical methodology for drug-drug interaction surveillance. Stat Med. 2008;27(16):3057-3070. https://doi.org/10.1002/sim.3247

[2] International Narcotics Control Board. Yellow List: List of Narcotic Drugs under International Control. 65th ed. Vienna: INCB. https://www.incb.org/incb/en/narcotic-drugs/Yellowlist/yellow-list.html

[3] International Narcotics Control Board. Green List: List of Psychotropic Substances under International Control. 36th ed. Vienna: INCB. https://www.incb.org/incb/en/psychotropics/green-list.html

[4] UniProt Consortium. UniProt: the Universal Protein Knowledgebase in 2023. Nucleic Acids Res. 2023;51(D1):D523-D531. https://doi.org/10.1093/nar/gkac1052. Accessed 2026-12-14.

[5] Kim S, Chen J, Cheng T, et al. PubChem 2023 update. Nucleic Acids Res. 2023;51(D1):D1373-D1380. https://doi.org/10.1093/nar/gkac956. Accessed 2026-12-14.

[6] Zdrazil B, Felix E, Hunter F, et al. The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Res. 2024;52(D1):D1180-D1192. https://doi.org/10.1093/nar/gkad1004. Accessed 2026-12-14.

[7] BindingDB. Binding affinity database, official REST API (/rest/getLigandsByUniprots). https://bindingdb.org. Accessed 2026-12-14.

[8] Davis AP, Wiegers TC, Johnson RJ, Sciaky D, Wiegers J, Mattingly CJ. Comparative Toxicogenomics Database (CTD): update 2023. Nucleic Acids Res. 2023;51(D1):D1257-D1262. https://doi.org/10.1093/nar/gkac833. Accessed 2026-12-14.

[9] AOP-Wiki. Adverse Outcome Pathway knowledge base, OECD and US EPA. https://aopwiki.org. Accessed 2026-12-14.

[10] Subramanian A, Narayan R, Corsello SM, et al. A Next Generation Connectivity Map: L1000 Platform and the First 1,000,000 Profiles. Cell. 2017;171(6):1437-1452.e17. https://doi.org/10.1016/j.cell.2017.10.049

[11] Szklarczyk D, Kirsch R, Koutrouli M, et al. The STRING database in 2023: protein-protein association networks and functional enrichment analyses for any sequenced genome of interest. Nucleic Acids Res. 2023;51(D1):D638-D646. https://doi.org/10.1093/nar/gkac1000. Accessed 2026-12-14.

[12] Kanehisa M, Furumichi M, Sato Y, Ishiguro-Watanabe M, Tanabe M. KEGG: integrating viruses and cellular organisms. Nucleic Acids Res. 2021;49(D1):D545-D551. https://doi.org/10.1093/nar/gkaa970. Accessed 2026-12-14.

[13] Milacic M, Beavers D, Conley P, et al. The Reactome Pathway Knowledgebase 2024. Nucleic Acids Res. 2024;52(D1):D672-D678. https://doi.org/10.1093/nar/gkad1025. Accessed 2026-12-14.

[14] Whirl-Carrillo M, Huddart R, Gong L, et al. An Evidence-Based Framework for Evaluating Pharmacogenomics Knowledge for Personalized Medicine. Clin Pharmacol Ther. 2021;110(3):563-572. https://doi.org/10.1002/cpt.2350

[15] ClinPGx. Pharmacogenomics knowledge resource, successor to PharmGKB. https://www.clinpgx.org. Accessed 2026-12-14.

[16] Ochoa D, Hercules A, Carmona M, et al. The next-generation Open Targets Platform: reimagined, redesigned, rebuilt. Nucleic Acids Res. 2023;51(D1):D1353-D1359. https://doi.org/10.1093/nar/gkac1046. Accessed 2026-12-14.

[17] ClinicalTrials.gov. National Library of Medicine (US), API version 2. https://clinicaltrials.gov/data-api/api. Accessed 2026-12-14.

[18] openFDA. US Food and Drug Administration Adverse Event Reporting System, drug/event endpoint. https://open.fda.gov/apis/drug/event/. Accessed 2026-12-14.

[19] GTEx Consortium. The GTEx Consortium atlas of genetic regulatory effects across human tissues. Science. 2020;369(6509):1318-1330. https://doi.org/10.1126/science.aaz1776

[20] DailyMed. National Library of Medicine (US) structured product labels, REST API version 2. https://dailymed.nlm.nih.gov/dailymed/. Accessed 2026-12-14.

[21] Barrett T, Wilhite SE, Ledoux P, et al. NCBI GEO: archive for functional genomics data sets--update. Nucleic Acids Res. 2013;41(D1):D991-D995. https://doi.org/10.1093/nar/gks1193. Datasets GDS1608, GDS2815 and GDS5047 accessed 2026-12-14.

[22] Xin J, Mark A, Afrasiabi C, et al. High-performance web services for querying gene and variant annotation. Genome Biol. 2016;17(1):91. https://doi.org/10.1186/s13059-016-0953-9. MyGene.info accessed 2026-12-14.

[23] Eap CB, Bertschy G, Powell K, Baumann P. Fluvoxamine and fluoxetine do not interact in the same way with the metabolism of the enantiomers of methadone. J Clin Psychopharmacol. 1997;17(2):113-117. https://doi.org/10.1097/00004714-199704000-00010. PMID: 10950475.

[24] Girardin FR, Gex-Fabry M, Berney P, Shah D, Gaspoz JM, Dayer P. Drug-induced long QT in adult psychiatric inpatients: the 5-year cross-sectional ECG Screening Outcome in Psychiatry study. Am J Psychiatry. 2013;170(12):1468-1476. https://doi.org/10.1176/appi.ajp.2013.12060860. PMID: 24306340.

[25] Bailey PL, Pace NL, Ashburn MA, Moll JW, East KA, Stanley TH. Frequent hypoxemia and apnea after sedation with midazolam and fentanyl. Anesthesiology. 1990;73(5):826-830. https://doi.org/10.1097/00000542-199011000-00005. PMID: 2122773.

[26] Lo-Ciganic WH, Hincapie-Castillo J, Wang T, Ge Y, Jones BL, Huang JL, et al. Dosing profiles of concurrent opioid and benzodiazepine use associated with overdose risk among US Medicare beneficiaries: group-based multi-trajectory models. Addiction. 2022;117(7):1982-1997. https://doi.org/10.1111/add.15857. PMID: 35224799.

[27] Chung JY, Cho JY, Yu KS, Kim JR, Jung HR, Lim KS, et al. Effect of the UGT2B15 genotype on the pharmacokinetics, pharmacodynamics, and drug interactions of intravenous lorazepam in healthy volunteers. Clin Pharmacol Ther. 2005;77(6):486-494. https://doi.org/10.1016/j.clpt.2005.02.006. PMID: 15961980.

[28] Patwardhan RV, Yarborough GW, Desmond PV, Johnson RF, Schenker S, Speeg KV. Cimetidine spares the glucuronidation of lorazepam and oxazepam. Gastroenterology. 1980;79(5 Pt 1):912-916. https://pubmed.ncbi.nlm.nih.gov/6106621/. PMID: 6106621.

[29] Eap CB, Crettol S, Rougier JS, Schläpfer J, Sintra Grilo L, Déglon JJ, et al. Stereoselective block of hERG channel by (S)-methadone and QT interval prolongation in CYP2B6 slow metabolizers. Clin Pharmacol Ther. 2007;81(5):719-728. https://doi.org/10.1038/sj.clpt.6100120. PMID: 17329992.

[30] Kringen MK, Chalabianloo F, Bernard JP, Bramness JG, Molden E, Høiseth G. Combined Effect of CYP2B6 Genotype and Other Candidate Genes on a Steady-State Serum Concentration of Methadone in Opioid Maintenance Treatment. Ther Drug Monit. 2017;39(5):550-555. https://doi.org/10.1097/FTD.0000000000000437. PMID: 28723731.

[31] Tatonetti NP, Ye PP, Daneshjou R, Altman RB. Data-driven prediction of drug effects and interactions. Sci Transl Med. 2012;4(125):125ra31. https://doi.org/10.1126/scitranslmed.3003377. PMID: 22422992. TWOSIDES release effect_nsides-2019-11-13, https://nsides.io/, queried 2026-12-14.

[32] Kuhn M, Letunic I, Jensen LJ, Bork P. The SIDER database of drugs and side effects. Nucleic Acids Res. 2016;44(D1):D1075-D1079. https://doi.org/10.1093/nar/gkv1075. https://sideeffects.embl.de/
