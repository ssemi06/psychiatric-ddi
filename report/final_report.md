# Multi-Axis Network Convergence Prioritizes Drug-Drug Interactions Among INCB-Controlled Substances and Psychiatric Co-Medications

## Abstract

Multi-axis network convergence versus direct target overlap was evaluated to prioritize drug-drug interactions among INCB-controlled substances and psychiatric co-medications.

The pharmacokinetic, pharmacodynamic-AOP, transcriptomic, and clinical-pharmacogenomic axes drove the ranks. Excluding data-driven rank-1 MDMA + FLUOXETINE for a PK-PD conflict left three pairs: METHADONE + FLUOXETINE, FENTANYL + BUPRENORPHINE, and PK-sparing FENTANYL + LORAZEPAM. TWOSIDES, a published FAERS-derived DDI benchmark, showed higher AUROC for the four-axis score than for the direct-overlap baseline. Under the circularity-free S_indirect ablation, 0/215 baseline-zero cross-MIE pairs reached the Top-50 (0.0%). PK inhibition and ClinPGx carried the upper ranks. Non-neural LINCS concordance measured 0.000 across the three core pairs.

These results are Tier-4 computational hypotheses for adverse-event prevention, not clinical synergy proof, validated antidotes, or prescribing advice.

## 1. Introduction

INCB-controlled opioids, benzodiazepines, and stimulants combined with psychiatric co-medications can cause respiratory depression, serotonin toxicity, and QT prolongation. Overlapping clinical-trial exclusion criteria and genotype-dosing gaps leave these interactions undercharacterized [17, 29, 30].

The direct-target overlap baseline collapsed on non-overlapping mechanisms and missed pharmacokinetic amplification plus downstream pathway convergence. A naive shared-target count could not separate pairs that lack direct overlap, so a multi-axis cohort-relative score was required.

This two-stage study screened the full cohort and then performed a mechanistic, pharmacogenomic, and pharmacovigilance deep dive. A secondary audit cataloged automated interaction-mining failure modes.

## 2. Multi-Database Integration and Screening Pipeline

### 2.1 Registry, identity audit and database integration

The INCB Yellow List 65th edition [2] and Green List 36th edition [3] were screened (Fig1). These sources yielded 354 unique entries, which collapsed to 319 single PubChem CID entities [5] after non-entity exclusion. The Stage-0 objective funnel applied openfda.generic_name as the cutoff. Dual mechanistic and clinical criteria retained 50 INCB substances. 17 Yellow List and 33 Green List substances survived (Table 1b). Adding 14 psychiatric co-medications across SSRI, SNRI, NDRI, TCA, FGA, and SGA classes formed a 64-compound pool. A 63-gene CNS/PK panel produced 1,261 candidate pairs across the Yellow List x Green List and INCB x psychiatric tracks. The Stage-0 exclusion audit is documented in Table 1c.

![Fig1: Stage-0 INCB funnel from 354 unique entries to 50 surviving substances paired with 14 psychiatric drugs; right boxes tally 35 non-entity and 269 cutoff exclusions.](experiment/figures/fig8_incb_selection_funnel.png)

All 22 queried databases linked through shared PubChem CID, UniProt [4], MeSH, and rsID identifiers to support four FAERS-free scoring axes and post-hoc validation (Fig2, Table 1a [2-22, 31]). The official BindingDB REST API (getLigandsByUniprot) supplied target-level affinity across 10 UniProt targets [7], while compound-level scoring used ChEMBL [6] and PubChem BioAssay [5]. UniProt P31645 (SLC6A4) and FLUOXETINE shared a primary source via ChEMBL and BindingDB REST, with identical Kd = 0.81 nM. Per-compound record coverage is shown in Fig3.

![Fig2: Integration map of 22 databases, four shared identifiers, and four scoring axes over 249,554 integrated rows plus 27 TWOSIDES rows (249,581 total); solid lines mark database-recorded links and dashed lines mark analytical links, excluding FAERS from scoring.](experiment/figures/fig7_db_integration_architecture.png)

![Fig3: Per-compound record counts normalized by column across seven databases (Panel A; blue shading) and raw versus experimentally filtered CTD row and pair counts (Panel B).](experiment/figures/fig1_pipeline_coverage.png)

Table 1a lists the databases by functional group, with their representative sources and retained rows.

**Table 1a. Database provenance by functional group (22/22 usable).**

| Functional group | DBs | Representative sources | Rows retained | Status |
|---|---|---|---|---|
| Identity and registry | 3 | INCB Y65/G36, PubChem, UniProtKB | 141 | ok |
| Human bioactivity | 2 | ChEMBL REST, PubChem BioAssay | 5,471 | ok |
| Toxicogenomics and mechanism | 3 | CTD, AOP-Wiki, LINCS L1000 | 45,128 | ok |
| Interactome and pathways | 3 | STRING v12, KEGG, Reactome | 1,259 | ok |
| Clinical, PGx, expression, PV | 10 | ClinPGx, Open Targets, FAERS, TWOSIDES, GTEx, GEO | 118,844 | ok |
| Quantitative binding affinity | 1 | BindingDB REST getLigandsByUniprot, 10 targets | 78,738 | ok |
| Total (22/22 usable) | 22 | All functional groups (scoring 0-100) | 249,554 integrated + 27 TWOSIDES (249,581 total) | ok |

Table 1b records the registry identifiers behind each analyzed substance.

**Table 1b. Verified INCB registry metadata for analyzed substances.**

| IDS code | Schedule | INN | PDF p. | CID |
|---|---|---|---|---|
| NM 002 | Schedule I | METHADONE | p. 5 | CID 4095 |
| NF 001 | Schedule I | FENTANYL | p. 5 | CID 3345 |
| PM 011 | Schedule I | MDMA | p. 5 | CID 1615 |
| PB 006 | Schedule III | BUPRENORPHINE | p. 9 | CID 644073 |
| PM 016 | Schedule IV | MIDAZOLAM | p. 11 | CID 4192 |
| PL 004 | Schedule IV | LORAZEPAM | p. 11 | CID 3958 |

Table 1c sets out which registry entries were excluded and which identifier traps were corrected.

**Table 1c. Stage-0 INCB exclusion and identifier-trap audit.**

| Audit category | INCB entries | n | Decision | Basis |
|---|---|---|---|---|
| Structural ambiguity | PM 017 4-methylaminorex, PT 002 THC | 2 | EXCLUDED | Unresolved stereochemistry or isomer set |
| Plant/process mixtures | NC 001 cannabis, NC 003 coca, NO 001 opium | 5 | EXCLUDED | Not single chemical entities |
| Statistical codes | NC 020-NC 065 (CPS), NX 010-NX 040 | 28 | EXCLUDED | INCB reporting codes (35 total excluded) |
| Name/ID traps | DMA/DOC/PMA, clonazolam CAS, duloxetine MeSH | 6 | CORRECTED | Full-name lookup, CAS fix, MeSH query |

### 2.2 Evidence tiers and edge filtering

Four pre-declared evidence tiers defined the source strength and interpretive scope of each edge (Table 2a). Tier 1 carried clinical labels, while the weakest tier reserved computational links for hypothesis generation. The tiered design prevented high-scoring computational pairs from being mistaken for clinically documented interactions.

Table 2a pairs each edge type with its evidence tier and its role in the portfolio.

**Table 2a. Edge definitions, evidence tiers, and portfolio roles.**

| Edge type | Tier | Pre-declared rule | Portfolio use |
|---|---|---|---|
| Clinical label and PGx | Tier 1 | DailyMed FDA label, ClinPGx 1A/1B, PubMed | Clinical anchor |
| Chemical to human target | Tier 2 | ChEMBL/BindingDB < 10 uM or Active BioAssay | Measured edges |
| Curated chemical-gene | Tier 2/4 | CTD rows filtered to experimental support | Measured or literature |
| Rodent DEG to human | Tier 3 | GEO abs(log2FC) >= 1.0, MyGene orthologs | Extrapolated edges |
| PPI, pathway, and AOP | Tier 4 | STRING >= 700 (2 hops), KEGG/Reactome, AOP-Wiki | Computational hypothesis |

CTD literature-to-experimental noise filtering [8] and GEO primary versus sensitivity cuts [21] shaped the edge set (Table 2b). A rodent-to-human ortholog bridge via MyGene.info [22] mapped GEO signals, with human GDS5047 contrasted against rodent GDS1608 and GDS2815. The primary set used a stricter fold-change cutoff than the sensitivity set, which was reserved for the Axis-3 overlap term.

Table 2b tracks how many records survive each filtering step.

**Table 2b. CTD noise filtering and GEO ortholog-bridge summary.**

| Filter step | Input | Output | Key metric | Tier use |
|---|---|---|---|---|
| CTD experimental filter | 34,623 rows / 21,389 pairs | 1,177 rows / 236 pairs | 96.6% noise reduction | Tier 2/4 edges |
| GEO primary (abs(log2FC) >= 1.0) | 95,184 probes | 18 probes -> 11 human orthologs | 6 probes BH-FDR < 0.05 | Tier 3 + 4 Tier-2 GDS5047 |
| GEO sensitivity (abs(log2FC) >= 0.5) | 95,184 probes | 504 probes -> 352 human orthologs | Spearman 0.9378; Jaccard 0.6129 | Axis-3 sensitivity check |

### 2.3 Four-axis convergence scoring and circularity-free ablation

The integer S_base counted direct shared targets on a 0-6 scale, while S_conv used four cohort-relative 0-100 axes (Fig2). Each axis scored cohort-relative evidence rather than absolute risk, with the highest-evidence pair at 100 and evidence-lacking pairs at 0 (Table 2c). Metabolic inhibition, pathway convergence, transcriptomic concordance, and pharmacogenomic network linkage combined by weighted average into S_conv. S_PD_AOP carried the largest weight at 0.30, and S_TX the smallest at 0.20. S_PK and S_ClinPGx each received 0.25, with FAERS excluded from S_ClinPGx.

The circularity-free S_indirect ablation removed direct overlap from the second axis and redistributed its weight across cross-MIE, STRING, and pathways. Open Targets supplied 10 nervous-system, pain, and respiratory terms for a consistency check [16]. OLS residuals controlled for target-degree product and annotation density, with percentiles and degree-preserving null permutations testing excess convergence.

Table 2c breaks down how each axis converts raw evidence into a cohort-relative score.

**Table 2c. Plain-language scoring and cohort max-normalization rules for the four convergence axes.**

| Axis (Weight) | What it captures | Raw evidence rule | Scaling to 0-100 |
|---|---|---|---|
| S_PK (0.25) | Bidirectional metabolic enzyme inhibition | pChEMBL>=6 (+1.0), >=5 (+0.6), weak (+0.3); liver TPM>10 (+0.2) | Divide by cohort max, times 100 (0 stays 0) |
| S_PD_AOP (0.30) | Direct targets and downstream pathway convergence | Targets 30%, KE+5x cross-MIE 30%, 2-hop PPI 20%, pathways 20% | Normalize each term to 0-100, weight-sum, rescale by max |
| S_TX (0.20) | Transcriptomic expression pattern concordance | LINCS concordance (0-1) + GEO human ortholog overlap (0-0.5) | Divide combined sum by cohort max, times 100 |
| S_ClinPGx (0.25) | Pharmacogenomic and nervous-system network linkage | PGx genes (40/75) + nervous-system score (35/75); FAERS removed | Normalize both terms, reweight over 0.75, rescale by max |
| S_conv (Composite) | Overall four-axis interaction convergence | 0.25(S_PK) + 0.30(S_PD_AOP) + 0.20(S_TX) + 0.25(S_ClinPGx) | Automatically stays 0-100 because weights sum to 1.0 |

## 3. Cohort-Wide Screening and Selection of Three Core Pairs

S_base tied 57.6% of pairs at zero and could not rank them, whereas S_conv produced a continuous ranking (Fig4). Circularity-free S_indirect ablation left upper ranks to PK inhibition and ClinPGx, not cross-MIE alone. TWOSIDES, a published FAERS-derived DDI benchmark from a 2019 snapshot, showed higher AUROC for S_conv than for S_base (Fig5, Table 3b). S_conv reached AUROC 0.7017 against S_base at 0.6504. DeLong p = 4.015e-05 confirmed the difference.

![Fig4: Candidate-pair count distributions for discrete direct-overlap score S_base (Panel A; orange marks zero ties) and continuous score S_conv (Panel B; the gray dashed line marks the Top-50 (40.0) cutoff, solid lines mark core pairs and dotted lines mark excluded pairs).](experiment/figures/fig9_score_distribution_histogram.png)

![Fig5: Pairwise scatter of S_base versus S_indirect colored by interaction class (Panel A) and GEO probe log2 fold-change versus negative log10 p-value with primary and sensitivity cutoffs (Panel B).](experiment/figures/fig2_discovery_ablation_volcano.png)

GEO sensitivity cuts and weight perturbations preserved global rank stability while reshuffling the local Top-50 (Fig6). Excluding FAERS from S_ClinPGx moved FENTANYL + MIDAZOLAM from rank 117 to 256 (Table 3c). The untransformed target-degree product correlated with S_conv at Spearman 0.7342. OLS residuals and null permutations showed excess convergence for METHADONE + FLUOXETINE and FENTANYL + BUPRENORPHINE above expectations. Bipartite rewiring revealed PD specificity for FENTANYL + BUPRENORPHINE versus multi-axis amplification for METHADONE + FLUOXETINE. FENTANYL + LORAZEPAM sat in the 355-pair zero-target stratum with no mapped Tier-2 GABRA assays, and that stratum placed all but one pair outside the Top-50.

![Fig6: Cohort rank trajectories (inverted log scale) of the three core pairs across shipped weights, four leave-one-axis-out models, the 16-model weight grid range, percentile rescaling, and target-degree residuals.](experiment/figures/fig11_sensitivity_rank_bump.png)

![Fig7: Scatter of S_conv against target-degree product log10((deg_A+1)(deg_B+1)) (Panel A) and total multi-database annotation density (Panel B) across 1,261 pairs; black lines mark OLS trends with 95% confidence bands, light shading marks +/-1 SD envelopes, and vertical bars trace excess residuals for core, excluded, and reference pairs.](experiment/figures/fig14_annotation_bias_control.png)

A descriptive S_PK versus S_PD_AOP map showed the score landscape (Fig8). Dual-positive pairs filled 43 of the Top-50 ranks. FENTANYL + LORAZEPAM showed both scores at zero from no Tier-2 edges, while FENTANYL + BUPRENORPHINE had S_PK at 0.0 from absent CYP and transporter inhibition.

![Fig8: Scatter of S_PK versus S_PD_AOP across 1,261 pairs; shaded bands separate exact-zero values, vermillion marks Top-50 pairs, blue marks remaining pairs, and corner boxes list quadrant counts (220, 684, 68, 289).](experiment/figures/fig10_pk_pd_quadrant_scatter.png)

Rank-1 MDMA + FLUOXETINE was excluded for a PK-PD conflict: fluoxetine SERT blockade opposes MDMA neurotoxicity. PHENTERMINE + FLUVOXAMINE collapsed after the experimental CTD filter left zero edges and no mechanistic support. MIDAZOLAM + RISPERIDONE showed non-neural LINCS concordance of -0.1667, with no validated antagonism comparator.

METHADONE + FLUOXETINE was selected over FENTANYL + FLUOXETINE to avoid over-representing fentanyl, since triple-CYP inhibition links to QT-prolongation and serotonin-toxicity cohorts. The three retained core pairs were METHADONE + FLUOXETINE, FENTANYL + BUPRENORPHINE, and PK-sparing FENTANYL + LORAZEPAM (Table 3a).

Table 3a compares the retained and excluded pairs axis by axis.

**Table 3a. Stage-1 screening outcome for retained and excluded pairs.**

| Outcome | Pair | Rank / 1,261 | S_base | S_PK | S_PD_AOP | S_TX | S_ClinPGx | S_conv |
|---|---|---|---|---|---|---|---|---|
| Core 1 (cross-MIE, bidirectional) | FENTANYL + BUPRENORPHINE | 127 | 4 | 0.0 | 49.018 | 0.0 | 69.975 | 32.199 |
| Core 2 (PK + 5-HT hub) | METHADONE + FLUOXETINE | 3 | 2 | 73.077 | 39.156 | 52.310 | 78.797 | 60.178 |
| Core 3 (PK-sparing contrast) | FENTANYL + LORAZEPAM | 1033 | 0 | 0.0 | 0.0 | 0.0 | 18.393 | 4.598 |
| Excluded (PK-PD conflict) | MDMA + FLUOXETINE | 1 | 5 | 76.923 | 94.612 | 52.310 | 32.678 | 66.246 |
| Excluded (CTD 3 -> 0) | PHENTERMINE + FLUVOXAMINE | 512 | 0 | 0.0 | 2.358 | 62.274 | 14.037 | 16.671 |
| Excluded (non-neural LINCS) | MIDAZOLAM + RISPERIDONE | 434 | 1 | 0.0 | 23.289 | 7.473 | 40.130 | 18.514 |

Table 3b gives the ablation metrics beside the published TWOSIDES benchmark.

**Table 3b. Circularity-free ablation metrics and TWOSIDES benchmark.**

| Metric | Value |
|---|---|
| Spearman (base,conv) / (base,ind) / (conv,ind) | 0.6513 / 0.5861 / 0.9936 |
| Pairs tied at zero by S_base | 726 of 1,261 (57.6%) |
| Top-50 S_conv outside S_base Top-50 | 32 (median gain 42.5, max 491) |
| S_base = 0 cross-MIE in S_indirect Top-50/100 | 0/215 (0.0%) / 5/215 (2.3%) |
| TWOSIDES AUROC (1,261 pairs; 706 pos) | S_conv 0.7017 vs S_base 0.6504 (+0.0513, p=4.015e-05) |

Table 3c contrasts the rank of each core pair across the sensitivity models.

**Table 3c. Sensitivity, leakage-ablation, and annotation-bias rank stability.**

| Model | Spearman / R2 | Top-50 / Null | Fen+Bup | Met+Flu | Fen+Lor |
|---|---|---|---|---|---|
| Drop S_PK (0 / 0.40 / 0.27 / 0.33) | 0.9745 | 33/50 | 83 | 17 | 1025 |
| Drop S_PD_AOP (0.36 / 0 / 0.29 / 0.36) | 0.8672 | 28/50 | 259 | 1 | 952 |
| Drop S_TX (0.31 / 0.38 / 0 / 0.31) | 0.9103 | 36/50 | 79 | 11 | 954 |
| Drop S_ClinPGx (0.33 / 0.40 / 0.27 / 0) | 0.9439 | 39/50 | 294 | 8 | 1191 |
| 16-model +/-0.10 weight grid | 0.9782 to 0.9989 | - | 88-204 | 1-13 | 1015-1055 |
| FAERS restored (12/1,261 pairs) | 0.9985 | 49/50 | 127 | 3 | 1033 |
| Percentile axis rescaling | 0.9624 | - | 294 | 3 | 1095 |
| Degree-only OLS, log1p terms (R2 57.75%) | 0.4829 | 30/50 | rank 85 | rank 5 | rank 335 |
| Joint deg+ann OLS, log10 product (R2 = 0.5557) | 0.5066 | 1D R2 = 0.5422 | +10.096 (#141) | +31.762 (#3) | -5.091 (#901) |
| Degree-stratum null (10,000 perms) | Q3 93.2% / Q4 99.1% | S0 43.1% | p = 0.0170 (trk) | p = 0.0137 | p = 0.5836 |

## 4. Deep-Dive Mechanistic and Clinical Validation of the Three Core Pairs

### 4.1 METHADONE + FLUOXETINE

A four-layer node-edge network showed core drugs, PK enzymes and transporters, PD/AOP targets, and convergent outcomes (Fig9). Solid Tier 1-2 edges weighted by pChEMBL connected fluoxetine to CYP2D6, CYP2C19, and CYP3A4 [6]. Dashed methadone substrate edges included the CYP2B6 S-methadone bottleneck. Fluoxetine elevated (R)-methadone in 7 maintained patients, consistent with CYP2D6 inhibition [23]. Both drugs were over-represented in long-QT cases among 6,790 psychiatric inpatients [24].

![Fig9: Four-layer network linking five drugs (blue squares), six PK enzymes/transporters including CYP2B6 (orange diamonds), seven PD/AOP targets (green circles), and three outcomes (vermillion hexagons); solid lines mark Tier 1-2 pChEMBL-weighted edges, blue dashed marks lorazepam UGT2B15 sparing, orange dashed includes METHADONE-CYP2B6, purple dashed marks METHADONE-SLC6A4 CTD, and gray dashed arcs mark STRING PPIs.](experiment/figures/fig3_integrated_aop_ppi_network.png)

Methadone ABCB1 inhibition at pChEMBL = 5.1 targeted a CNS-enriched efflux transporter, distinct from metabolic phenoconversion. Shared KCNH2 and OPRK1 Tier 1-2 edges, SLC6A4 and HTR2A, AOP key events [9], KEGG and Reactome pathways [12, 13], and dashed STRING PPI arcs [11] converged on QT prolongation and serotonin toxicity (Fig9).

Simultaneous fluoxetine inhibition of CYP2D6, CYP2C19, and CYP3A4 shifted oxidative clearance load onto CYP2B6, where fluoxetine showed no inhibition below 10 uM in ChEMBL (Fig10 Panel A). None of the 14 psychiatric partners lacked a PK edge. Across those partners, 11 showed CYP inhibition and 3 showed ABCB1 efflux only. ESCITALOPRAM at rank 168 reached S_conv = 29.934. ESCITALOPRAM carried S_PK = 15.385, whereas SERTRALINE carried a fluoxetine-level PK burden. METHADONE + ESCITALOPRAM had 396 all-reports FAERS co-exposures [18], too sparse to evaluate safety.

![Fig10: Maximum human pChEMBL (<10 uM) across 14 psychiatric partners and five targets on a sequential orange scale, with the three outlined fluoxetine CYP cells labeled CYP2D6 (6.2), CYP2C19 (7.4), and CYP3A4 (5.4) (Panel A; gray marks absent edges), beside methadone-pair S_PK and S_conv bars with ClinPGx levels (Panel B).](experiment/figures/fig12_psych_partner_potency_heatmap.png)

### 4.2 FENTANYL + BUPRENORPHINE versus FENTANYL + LORAZEPAM

FENTANYL + BUPRENORPHINE showed dense Tier 1-2 solid edges on OPRM1, OPRK1, OPRD1, and KCNH2, with S_PK at 0.0. These edges pointed toward respiratory depression and QT prolongation in a full agonist and partial agonist/antagonist combination. The direction was undetermined due to absent shared L1000 profiles. Observational data linked opioid-benzodiazepine co-use to hypoxemia and apnea [25]. Overdose risk reached HR = 6.98 in 37,879 Medicare beneficiaries [26].

FENTANYL + MIDAZOLAM involved CYP3A4 inhibition at pChEMBL = 7.3 [6]. LORAZEPAM underwent UGT2B15-mediated glucuronidation, with UGT2B15\*2/\*2 homozygotes showing 0.58-fold clearance reduction [27]. Cimetidine did not inhibit lorazepam glucuronidation via UGT2B15, leaving lorazepam clearance unchanged [28]. Replacing midazolam with lorazepam removed CYP PK-amplification, while Core Pair 1 (FENTANYL + BUPRENORPHINE) carried a zero baseline PK term. A lorazepam GABRA1 link rested on a Tier-4 CTD-only edge, absent Tier-2 human binding assays.

The opioid-benzodiazepine receptor-level respiratory depression remained intact, making this a mechanistic contrast rather than a safe alternative. Null AOP-by-LINCS concordance across all three core pairs appeared in Fig11 Panel B [10], reflecting non-neural cancer lines (A549, VCAP, MCF7).

![Fig11: Human pKi/pIC50 distributions for portfolio drugs colored by PD target versus PK enzyme (Panel A) and log-scaled Cross-MIE, key event, pathway, PPI, and GEO evidence counts across five pairs, where the five count columns share one logarithmic color scale and a vertical rule separates the unitless LINCS concordance column (Panel B).](experiment/figures/fig4_assays_lincs_concordance.png)

### 4.3 Psychiatric linkage, trial gap and pharmacogenomic phenoconversion

Open Targets provided a 63-gene panel-background consistency check (Fig12 [16]). Zero of 10 terms were significant due to pre-declared network genes. Eight finite panel ORs ranged from 0.275 to 1.467, with the lowest for ADHD and the highest for peripheral nervous system disorder, while opioid use disorder and respiratory depression were not determinable. DailyMed labels [20], CTD [8], and ClinicalTrials.gov exclusions [17] documented psychiatric linkage, while the trial-exclusion gap and phenoconversion matrix created two independent evidence blind spots on the same co-exposed patients (Table 4a).

![Fig12: Horizontal bar chart of negative log10 Fisher p-values and gene overlaps across 10 nervous-system terms evaluated on the 63-gene panel background (46/57 pre-declared network genes; 0/10 significant); dashed vermillion line marks p = 0.05.](experiment/figures/fig5_psych_clinpgx_gtex.png)

Nine phenoconversion cells converted metabolic phenotypes under fluoxetine co-exposure, three each in CYP2D6, CYP2C19, and CYP3A4, with the shifts IM/NM -> PM and UM -> IM shown in Fig13 Panel B [14, 15]. 6 unique pharmacogenes and 216 allele-annotation rows supported the ClinPGx matrix across CYP2B6, OPRM1, and SLC6A4 [14, 15]. ClinPGx assigned Level 3 to CYP2D6 and CYP3A4, and Level 4 to CYP2C19. These Tier 4 phenoconversion hypotheses carry no measured clinical CYP2B6-by-SSRI interaction, so they require experimental validation. Phenoconversion matrices model expected shifts but do not measure clinical outcomes. CYP2B6\*6/\*6 methadone monotherapy involved 179 patients with QTc prolongation at OR = 4.5, reflecting stronger (S)-methadone hERG block [29]. Mean QTc measured 439 ms in CYP2B6\*6/\*6 carriers versus 421 ms in non-\*6/\*6 carriers (Panel A). An independent study found a 1.93-fold higher concentration-to-dose ratio [30].

![Fig13: Measured baseline methadone QTc by CYP2B6 genotype (Panel A) beside the modeled phenotype-shift arrows, where one arrow marks each metabolizer transition that fluoxetine inhibition of CYP2D6, CYP2C19 and CYP3A4 is modeled to cause (Panel B). Panel B holds Tier 4 phenoconversion hypotheses only, with no measured clinical CYP2B6-by-SSRI interaction.](experiment/figures/fig13_cyp2b6_genotype_comed_grid.png)

Table 4a tabulates the trial exclusions that remove co-exposed patients.

**Table 4a. ClinicalTrials.gov psychiatric and SUD co-use exclusion audit.**

| Trials screened | Opioid/BZD co-use excluded | % | Suicidality excluded |
|---|---|---|---|
| 695 | 292 | 42.0 | 262 |

(R)-methadone activated OPRM1 analgesia via CYP2C19 and CYP2D6, while (S)-methadone showed 3.5-fold stronger hERG block via CYP2B6 [23, 29]. The fluoxetine active metabolite norfluoxetine had a 7-15-day half-life, sustaining post-discontinuation pan-CYP inhibition. The buprenorphine metabolite norbuprenorphine was an ABCB1 efflux substrate with expected limited CNS entry, avoiding permeability or concentration claims.

Four common pharmacogenetic variants rather than rare ones notably supported population-level inter-individual adverse-event variation, as shown in Table 4b. These variants included CYP2B6\*6, UGT2B15\*2, CYP2D6\*10, and CYP2C19 poor and intermediate metabolizer alleles with notable population frequencies across multiple ancestries.

Table 4b contrasts the highest and lowest population prevalence of each variant.

**Table 4b. Background population prevalence of the four pharmacogenetic variants carrying the phenoconversion argument, contrasting the highest and lowest biogeographical groups curated by CPIC and by NCBI ALFA. The CYP2C19 row combines poor and intermediate metabolizer prevalence.**

| Variant | Clinical function | Highest group | Lowest group |
|---|---|---|---|
| CYP2B6\*6 | Decreased function | Sub-Saharan African 37.49% | East Asian 17.45% |
| UGT2B15\*2 | Decreased glucuronidation | European 52.53% | East Asian 46.76% |
| CYP2D6\*10 | Decreased function | East Asian 42.84% | European 1.57% |
| CYP2C19 PM+IM | Reduced metabolism | East Asian 59.03% | European 28.63% |

### 4.4 Post-marketing FAERS stress test and GTEx spatial check

FAERS exclusion from Stage 1 enabled an independent openFDA FAERS stress test via Noren Omega [1], with results shown in Fig14 and Table 5a. This post-hoc design prevented the same source from ranking and validating the pairs. The rash negative control passed on 3 of 3 estimable class-restricted core pairs. It also passed on 4 of 4 all-reports rows, bounding the false-positive rate of the disproportionality estimates. PHENTERMINE + FLUVOXAMINE had zero class-restricted co-exposed reports and was non-estimable. No super-additivity appeared in spontaneous reports for FENTANYL + BUPRENORPHINE respiratory depression, consistent with the absence of a clinical safety claim. FENTANYL + LORAZEPAM showed lower reporting without an unmeasured partner comparison. Sparse serotonin-syndrome reports and comparator-dependent QT prolongation appeared for METHADONE + FLUOXETINE, though comparator-dependent signaling was not confirmed. The SRI-restricted Omega025 was -2.954 for METHADONE + FLUOXETINE. The opioid-agonist Omega025 was +1.337 and the all-reports Omega025 was +0.266. TWOSIDES QT prolongation reached PRR = 20.0 and torsade de pointes reached PRR = 100.0 [31]. TWOSIDES direction and order aligned with the class-restricted Omega results. The Independent Action model, combining EA plus EB minus their product, was indeterminate, leaving absent shared-cohort absolute risks beyond spontaneous reports and SIDER 4.1 [32] (Table 6b).

![Fig14: Log-scale openFDA FAERS ROR with 95% confidence intervals across all-reports (circles) and class-restricted (squares) universes for adverse events and rash control (Panel A), and Tier 1-4 item counts per pair (Panel B).](experiment/figures/fig6_faers_stress_evidence_tiers.png)

Table 5a separates the class-restricted estimates from the all-reports estimates for each pair and event.

**Table 5a. openFDA FAERS dual-universe ROR and Noren Omega metrics, with the rash negative control estimable on 3/3 core pairs.**

| Pair | Event | Class ROR [95% CI] | All ROR [95% CI] | f11/f10/f01/f00 (%) | n111/E111 | Omega | Omega025 (cl) | Omega025 (all) |
|---|---|---|---|---|---|---|---|---|
| FENTANYL + BUPRENORPHINE | respiratory depression | 1.379 [0.966, 1.969] | 14.346 [10.329, 19.926] | 0.91/0.96/0.37/0.65 | 31 / 32.78 | -0.079 | -0.679 | -1.172 |
| FENTANYL + BUPRENORPHINE | rash (control) | 0.256 [0.191, 0.344] | 0.330 [0.246, 0.442] | 1.32/2.34/6.52/5.62 | 45 / 222.44 | -2.293 | -2.788 | -2.836 |
| METHADONE + FLUOXETINE | serotonin syndrome | 1.420 [0.197, 10.257] | 15.800 [10.043, 24.856] | 1.64/1.59/1.64/1.11 | 1 / 1.28 | -0.250 | -4.033 | -1.517 |
| METHADONE + FLUOXETINE | rash (control) | 1.046 [0.255, 4.284] | 0.754 [0.531, 1.071] | 3.28/0.53/2.36/3.23 | 2 / 1.97 | +0.016 | -2.577 | -0.983 |
| FENTANYL + LORAZEPAM | respiratory depression | 0.795 [0.560, 1.128] | 9.441 [6.801, 13.107] | 0.53/0.99/0.43/0.56 | 32 / 59.63 | -0.888 | -1.477 | -1.835 |
| FENTANYL + LORAZEPAM | rash (control) | 0.615 [0.531, 0.712] | 0.983 [0.854, 1.132] | 3.11/2.26/9.34/5.72 | 188 / 564.54 | -1.584 | -1.825 | -0.696 |
| METHADONE + FLUOXETINE | QT prolongation (supp.) | 2.227 [0.544, 9.126] | 27.500 [21.223, 35.635] | 3.28/4.44/0.70/1.53 | 2 / 2.71 | -0.361 | -2.954 | +0.266 |

GTEx v8 showed aggregate hepatic PK and neural PD compartmentalization, with ABCB1 as a CNS-enriched exception and 17 of 51 PD genes non-CNS-enriched, confirming spatial separation of metabolic and target genes (Table 6a). High KCNH2 expression in Heart_Left_Ventricle versus liver supported the null LINCS concordance in non-neural and non-cardiac cancer lines, since these lines lack the relevant tissue contexts (Table 6a).

Table 6a compares liver, brain and heart expression, so the exceptions can be read against the panel summary.

**Table 6a. GTEx v8 liver, CNS, and Heart_Left_Ventricle median TPM.**

| Gene / class | Class | Liver TPM | CNS max | Heart LV | log2 L/CNS | Spatial call | Met |
|---|---|---|---|---|---|---|---|
| PK panel (n = 12) | PK | - | - | 0.03 (med) | - | 11/12 liver-enriched | 11/12 |
| PD panel (n = 51) | PD | - | - | 0.10 (med) | - | 34/51 CNS-enriched | 34/51 |
| KCNH2 (hERG) | PD | 0.13 | 71.03 | 26.58 | -8.98 | CNS/cardiac-enriched | Yes |
| ABCB1 | PK | 7.28 | 15.72 | 1.48 | -1.11 | CNS-enriched | No |
| ADRA1A | PD | 14.14 | 1.34 | 2.27 | 3.39 | Liver-enriched | No |

## 5. Limitations, Evidence Boundaries and Safety Scope

Direction blindness ranked MDMA + FLUOXETINE highest despite counteracting SERT blockade, requiring mechanism-sign verification before prioritizing similar pairs. Assay-context mismatch produced null LINCS concordance from non-neural cancer lines, requiring tissue-matched validation of transcriptomic claims. Base-rate and channeling illusions inflated all-reports FAERS ROR relative to class-restricted Omega, requiring reference-universe controls in future analysis. These three failure modes are summarized in Table 6b.

Table 6b collects each limitation with its effect on interpretation and its resolution.

**Table 6b. Consolidated study limitations, interpretive impact, and resolutions.**

| Limitation | Impact on interpretation | Resolution |
|---|---|---|
| BindingDB REST returns target-level records | Compound scoring rests on ChEMBL and BioAssay | Use BindingDB for target-level cross-checks |
| Open Targets 63-gene panel bias | Zero terms significant on panel background | Anchor psychiatric linkage to DailyMed and CTD |
| Non-neural non-cardiac LINCS lines | Null concordance reflects assay tissue mismatch | Profile neural and cardiomyocyte cell models |
| Rodent GEO supratherapeutic dosing | Cross-species orthologs stay Tier-3 extrapolation | Validate expression shifts in human tissue |
| Spontaneous FAERS and SIDER reports | Lacks denominators for Independent Action synergy | Measure incidence in shared-cohort EHR data |
| US FDA clinical labeling cutoff | Excludes non-US benzodiazepines by jurisdiction | Integrate EMA and PMDA product labels |
| Missing potency (mech = 0; lorazepam) | Zero scores reflect absent assay records | Run targeted human in vitro potency assays |
| Excluded hallucinogens, NPS, CYP induction | Ranks do not cover omitted classes or induction | Extend panel with signed induction edges |

These public-data Tier-4 computational hypotheses serve adverse-event prevention only and do not constitute clinical synergy proof or prescribing recommendations. They do not constitute clinical prescribing advice, dosing guidance, or validated antidotes for any combination. Targeted experimental and clinical cohort validation is a prerequisite before any clinical application of these findings.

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
