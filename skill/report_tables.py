#!/usr/bin/env python
"""Canonical, pre-validated Markdown for every table of `report/final_report.md`.

Why this module exists
----------------------
Up to version 10 the model was asked to copy 16 Markdown tables out of the
specification by hand. It did so correctly in prose terms but failed the
mechanical gates: a 9-column header followed by a 10-group delimiter row
(gate C7) was the single dominant blocker, costing 7 of 10 attempts in the
three-run reproducibility check. Counting nine `---` groups is simply at the
edge of what the model does reliably, and another WRONG/RIGHT example in the
prompt could not fix it.

So the tables are no longer written by the model at all. Solar Pro 4 emits a
placeholder line (`<<TABLE_4a>>`) where each table belongs, and
`skill/run_solar_report.py` substitutes the verified block below. Column
counts, delimiter widths, cell alignment, footnotes and star-allele escaping
are therefore structurally correct in every run, and the model's remaining job
is the prose - which is what it is good at.

Every number here comes from `experiment/verified_facts.json`,
`experiment/sensitivity_and_audit_analyses.json`, `data/data_provenance.json` and the six
source tables under `experiment/tables/`; nothing is invented.

Row budget (hard gate <= 125 pipe rows, 17 tables):
    87 data rows + 17 header rows + 17 delimiter rows = 121 pipe rows.
"""
from __future__ import annotations

import re

#: placeholder written by the model, one per table, each on its own line
PLACEHOLDER = "<<TABLE_{}>>"
PLACEHOLDER_RE = re.compile(r"<<TABLE_([0-9][a-z])>>")

#: table id -> (section it belongs to, caption, header cells, data rows,
#:              footnote or None)
#: the section field is documentation for the schema, not used at injection
_SPEC: dict[str, dict] = {}


def _t(tid, section, caption, header, rows, footnote=None):
    _SPEC[tid] = {"section": section, "caption": caption, "header": header,
                  "rows": rows, "footnote": footnote}


# --------------------------------------------------------------------- 2.1 --
_t("1a", "2.1", "Table 1a. Database provenance by functional group.",
   ["Functional group", "Databases", "Representative sources (version)",
    "Rows retained", "Status"],
   [["Chemical identity and registry", "3",
     "PubChem PUG REST (INCB Yellow 65th / Green 36th), INCB exclusion audit, "
     "UniProtKB (reviewed, 9606)", "141", "ok"],
    ["Human bioactivity and potency", "2", "ChEMBL REST, PubChem BioAssay",
     "5,471", "ok"],
    ["Toxicogenomics and mechanism", "3",
     "CTD batch query, AOP-Wiki TSV snapshot, LINCS L1000 Chem Pert",
     "45,128", "ok"],
    ["Interactome and pathways", "3",
     "STRING v12, KEGG REST (hsa), Reactome ContentService", "1,259", "ok"],
    ["Clinical, PGx, expression, pharmacovigilance and literature", "10",
     "ClinPGx, Open Targets v4, ClinicalTrials.gov v2, openFDA FAERS, "
     "TWOSIDES (nSIDES 2019-11-13, post-hoc), GTEx v8, DailyMed v2, "
     "PubMed E-utilities, GEO curated GDS, MyGene.info v3",
     "118,817 (+27 TWOSIDES)", "ok"],
    ["BindingDB (official REST getLigandsByUniprots)", "1",
     "Recovered across 10 UniProt targets (cutoff <= 10,000 nM) after "
     "legacy axis2 SOAP 404", "78,738", "ok"]],
   "All 22 databases were queried on 2026-12-14 (22/22 usable), retaining "
   "249,554 rows across the 21 integrated pipeline sources plus 27 "
   "core-endpoint rows from TWOSIDES (4,971 core-pair matches from "
   "42,920,391 records). The 249,554-row sum aggregates heterogeneous record "
   "units across sources; all scoring operates on normalized 0-100 axis units.")

_t("1b", "2.1", "Table 1b. Verified INCB registry (substances analysed).",
   ["IDS code", "Schedule", "INN", "PDF p.", "CID", "Query date"],
   [["NM 002", "Schedule I", "METHADONE", "p. 5", "CID 4095", "2026-12-14"],
    ["NF 001", "Schedule I", "FENTANYL", "p. 5", "CID 3345", "2026-12-14"],
    ["PM 011", "Schedule I", "MDMA", "p. 5", "CID 1615", "2026-12-14"],
    ["PB 006", "Schedule III", "BUPRENORPHINE", "p. 9", "CID 644073",
     "2026-12-14"],
    ["PM 016", "Schedule IV", "MIDAZOLAM", "p. 11", "CID 4192", "2026-12-14"],
    ["PL 004", "Schedule IV", "LORAZEPAM", "p. 11", "CID 3958", "2026-12-14"],
    ["PZ 002", "Schedule IV", "ZOLPIDEM", "p. 12", "CID 5732",
     "2026-12-14"]],
   "Stage 0 retains 50 INCB substances (17 Yellow, 33 Green) from 354 unique "
   "entries (remaining 43 rows in `experiment/tables/table1_incb_database_provenance.md`); MDMA (PM 011) "
   "carries no INCB CAS number (Medium, name-grade).")

_t("1c", "2.1", "Table 1c. INCB exclusion and trap audit.",
   ["Audit type", "INCB entries", "n", "Decision", "Basis"],
   [["Structural ambiguity",
     "PM 017 4-methylaminorex, PT 002 tetrahydrocannabinol", "2", "EXCLUDED",
     "stereochemistry or isomer set not uniquely resolvable to one structure"],
    ["Plant material and process mixtures",
     "NC 001 cannabis, NC 008 resin, NC 003 coca leaf, NO 001 opium, "
     "NC 020 poppy straw", "5", "EXCLUDED", "not single chemical entities"],
    ["Statistical reporting codes", "NC 020-NC 065 (CPS), NX 010-NX 040", "28",
     "EXCLUDED",
     "INCB reporting codes, not chemical substances (35 total Stage-0 "
     "exclusions)"],
    ["Name traps and identifier corrections",
     "DMA, DOC, PMA; PC 016 clonazolam CAS 33887-0-4 -> 33887-02-4; "
     "duloxetine MeSH D000068736; PubMed in-silico RCT trap", "6",
     "NAME-TRAP / TYPO-CORRECTED / QUERY-RULE",
     "abbreviations resolved by full chemical name; CAS typo corrected; CTD "
     "queried by MeSH not raw name; simulated trials excluded from RCT "
     "counts"]])

# --------------------------------------------------------------------- 2.2 --
# Tier 1 was previously carried by a separate evidence-tier table in Section 5. That table
# duplicated the tier ladder defined here, so it was folded into this one as a
# fourth column plus the Tier-1 row, paying for the new Table 4d inside the
# 100-row budget.
_t("2a", "2.2", "Table 2a. Edge definition, evidence tier and portfolio use.",
   ["Edge type", "Evidence tier", "Pre-declared rule", "Portfolio use"],
   [["Clinical label and pharmacogenomic annotation", "Tier 1",
     "FDA label (DailyMed), ClinPGx level 1A or 1B, PubMed clinical "
     "literature", "clinical anchor"],
    ["Chemical to human target", "Tier 2",
     "ChEMBL / BindingDB human Ki, IC50, EC50 or Kd below 10 uM, or PubChem "
     "BioAssay outcome Active on a human target", "measured edges"],
    ["Chemical to gene from literature", "Tier 2/4",
     "CTD curated chemical-gene rows, then filtered to experimentally "
     "supported chemical-gene pairs", "measured or literature edges"],
    ["Rodent DEG to human network", "Tier 3",
     "GEO abs(log2FC) >= 1.0 and -log10(p) > 1.3, mapped by MyGene.info "
     "homologene to human HGNC symbol", "extrapolated edges"],
    ["Protein-protein plus pathway and AOP membership", "Tier 4",
     "STRING v12 combined_score >= 700 within 2 hops, and KEGG / Reactome or "
     "AOP-Wiki key-event membership", "computational hypothesis"]])

_t("2b", "2.2", "Table 2b. Filtering and ortholog bridge.",
   ["Filter step", "Input", "Output", "Key metric", "Tier use"],
   [["CTD literature to experimentally supported",
     "34,623 rows / 21,389 unique chemical-gene",
     "1,177 rows / 236 unique", "96.6% noise reduction", "Tier 2/4 edges"],
    ["GEO primary cut (abs(log2FC) >= 1.0, -log10 p > 1.3)", "95,184 probes",
     "18 probes -> 17 native genes -> 11 human orthologs (5 unmapped)",
     "6 probes BH-FDR < 0.05",
     "Tier 3 rodent orthologs (plus 4 Tier-2 human GDS5047 probes)"],
    ["GEO sensitivity cut (abs(log2FC) >= 0.5)", "95,184 probes",
     "504 probes -> 473 native genes -> 352 human orthologs (123 unmapped)",
     "Spearman 0.9378; Top-50 Jaccard 0.6129; 1,071 pairs shifting > 10 ranks",
     "Axis-3 overlap term"]])

# ----------------------------------------------------------------------- 3 --
_t("3a", "3", "Table 3a. Cohort screening outcome and the three core pairs.",
   ["Screening outcome", "Pair", "Rank / 1,261", "S_base", "S_PK", "S_PD_AOP",
    "S_TX", "S_ClinPGx", "S_conv"],
   [["Core pair 1, selected for deep dive (cross-MIE AOP convergence, "
     "direction-agnostic)", "FENTANYL + BUPRENORPHINE", "127", "4", "0.0",
     "49.018", "0.0", "69.975", "32.199"],
    ["Core pair 2, selected for deep dive (opioid PK amplification plus "
     "serotonergic hub)", "METHADONE + FLUOXETINE", "3", "2", "73.077",
     "39.156", "52.310", "78.797", "60.178"],
    ["Core pair 3, selected as the PK-sparing contrast",
     "FENTANYL + LORAZEPAM", "1033", "0", "0.0", "0.0", "0.0", "18.393",
     "4.598"],
    ["Filtered: data-driven rank 1, excluded for PK-PD self-contradiction",
     "MDMA + FLUOXETINE", "1", "5", "76.923", "94.612", "52.310", "32.678",
     "66.246"],
    ["Filtered: raw co-occurrence collapses under experimental filtering",
     "PHENTERMINE + FLUVOXAMINE", "512", "0", "0.0", "2.358", "62.274",
     "14.037", "16.671"],
    ["Filtered: discarded on non-neural LINCS evidence",
     "MIDAZOLAM + RISPERIDONE", "434", "1", "0.0", "23.289", "7.473",
     "40.130", "18.514"]],
   "FENTANYL + LORAZEPAM is reported at its shipped rank 1033; it is tied "
   "with 6 pairs at S_conv = 4.598 (ranks 1032-1038, mean rank 1035), so the "
   "contrast rests on its zero PK, PD and TX axes rather than on the exact "
   "ordinal position.")

_t("3b", "3", "Table 3b. Ablation key metrics.",
   ["Ablation metric", "Value"],
   [["Spearman(S_base, S_conv) / (S_base, S_indirect) / (S_conv, S_indirect)",
     "0.6513 / 0.5861 / 0.9936"],
    ["Pairs tied at zero by S_base", "726 of 1,261"],
    ["Top-50 S_conv pairs outside the S_base Top-50 (Top-100)",
     "32 (20); median rank gain 42.5, max 491"],
    ["S_base = 0 cross-MIE pairs entering S_indirect Top-50 (Top-100)",
     "0/215 = 0.0% (5/215 = 2.3%); best ZOLPIDEM + DULOXETINE, "
     "S_indirect = 38.883"],
    ["TWOSIDES cohort benchmark, 1,261 pairs (AUROC [95% CI] / AUPRC / P@50)",
     "S_conv 0.7017 [0.6728, 0.7306] / 0.7218 / 0.8000 vs S_base 0.6504 "
     "[0.6235, 0.6773] / 0.6524 / 0.6571; DeLong AUROC gain +0.0513, "
     "p = 4.015e-05"]],
   "S_conv and S_indirect are both scored on the FAERS-free S_ClinPGx: Axis 4 "
   "is 0.40/0.75 * norm(shared_pgx_genes) + 0.35/0.75 * norm(psych network), "
   "with no 0.25 * norm(faers_log_couse) term, so FAERS is reserved for the "
   "post-hoc validation of Section 4.4 and never scores the cohort. The "
   "TWOSIDES benchmark is an external post-hoc label (nSIDES 2019-11-13, "
   "42,920,391 rows scanned on 2026-12-14; positive = at least one condition "
   "at PRR >= 2.0 with 5 or more co-exposed reports, 706 of 1,261 positive), "
   "and on the CNS, cardiac, respiratory, serotonergic, QT and overdose "
   "target endpoints alone the same comparison gives +0.0724, "
   "p = 1.753e-08.")

_t("3c", "3", "Table 3c. Weight sensitivity, leave-one-axis-out.",
   ["Model", "Spearman vs shipped rank", "Top-50 kept (of 50)",
    "FENTANYL + BUPRENORPHINE", "METHADONE + FLUOXETINE",
    "FENTANYL + LORAZEPAM"],
   [["Drop S_PK (0.00 / 0.40 / 0.2667 / 0.3333)", "0.9745", "33", "83", "17",
     "1025"],
    ["Drop S_PD_AOP (0.3571 / 0.00 / 0.2857 / 0.3571)", "0.8672", "28", "259",
     "1", "952"],
    ["Drop S_TX (0.3125 / 0.375 / 0.00 / 0.3125)", "0.9103", "36", "79", "11",
     "954"],
    ["Drop S_ClinPGx (0.3333 / 0.40 / 0.2667 / 0.00)", "0.9439", "39", "294",
     "8", "1191"]],
   "All models use FAERS-free S_ClinPGx (0.40/0.75 and 0.35/0.75 sub-weights). "
   "Shipped ranks reproduce at Spearman 0.999978; the 16-model +/-0.05/+/-0.10 "
   "grid stays within 0.9782-0.9989 (all 20 models under "
   "`A1_weight_sensitivity` in `experiment/sensitivity_and_audit_analyses.json`).")

_t("3d", "3", "Table 3d. S_PK by S_PD_AOP quadrant map.",
   ["S_PD_AOP", "S_PK > 0", "S_PK = 0"],
   [["> 0", "220 pairs, mean S_conv 30.629, 43 of Top-50",
     "684 pairs, mean 15.652, 6 of Top-50"],
    ["= 0", "68 pairs, mean 17.370, 1 of Top-50",
     "289 pairs, mean 5.893, 0 of Top-50"]],
   "Median split (S_PD_AOP = 6.935) yields 182 / 447 / 106 / 526 across all "
   "1,261 pairs (FAERS-free S_ClinPGx); descriptive only, licensing no "
   "antagonism or PD-sparing claim.")

# --------------------------------------------------------------------- 4.1 --
_t("3e", "4.1",
   "Table 3e. Quantitative mitigation matrix across all 14 psychiatric "
   "co-medications paired with METHADONE.",
   ["Partner", "CYP2D6", "CYP2C19", "CYP3A4", "hERG", "SERT", "S_PK",
    "S_conv", "ClinPGx"],
   [["FLUOXETINE", "6.2", "7.4", "5.4", "8.0", "9.6", "73.077", "60.178", "3"],
    ["SERTRALINE", "5.9", "6.5", "6.1", "5.7", "10.1", "73.077", "59.280", "1A"],
    ["FLUVOXAMINE", "6.0", "6.4", "5.5", "5.5", "8.5", "96.154", "50.044", "1A"],
    ["HALOPERIDOL", "5.5", "5.5", "5.5", "8.0", "5.7", "65.385", "49.020", "1A"],
    ["PAROXETINE", "7.4", "-", "-", "5.5", "10.4", "34.615", "46.871", "1A"],
    ["AMITRIPTYLINE", "5.1", "-", "-", "5.7", "9.1", "26.923", "44.869", "1A"],
    ["RISPERIDONE", "5.8", "-", "-", "6.8", "6.0", "26.923", "43.120", "1A"],
    ["DULOXETINE", "6.0", "5.4", "6.4", "6.5", "9.6", "76.923", "42.287", "-"],
    ["CLOZAPINE", "-", "-", "-", "6.7", "6.5", "11.539", "38.608", "3"],
    ["QUETIAPINE", "-", "-", "5.1", "5.2", "6.0", "15.385", "38.469", "1A"],
    ["CITALOPRAM", "-", "-", "-", "8.0", "9.3", "11.539", "37.318", "1A"],
    ["BUPROPION", "-", "5.7", "-", "-", "7.0", "15.385", "31.007", "2A"],
    ["ESCITALOPRAM", "-", "5.5", "-", "5.8", "9.0", "15.385", "29.934", "1A"],
    ["VENLAFAXINE", "-", "-", "-", "-", "8.4", "11.539", "28.665", "1A"]],
   "Potencies are max human pChEMBL (< 10 uM, ChEMBL/BioAssay; '-' = no "
   "measured edge < 10 uM); ClinPGx lists best annotation level. CLOZAPINE, "
   "CITALOPRAM and VENLAFAXINE carry ABCB1 efflux only (S_PK = 11.539).")

# --------------------------------------------------------------------- 4.3 --
# The redundant 'Pair' column of versions 1-10 was dropped: the substrate and
# the inhibitor name the pair already, and the freed width stops 'METHADONE'
# from being hyphen-split across three lines in the compiled PDF.
_t("4a", "4.3", "Table 4a. ClinPGx phenoconversion, by drug x pharmacogene.",
   ["Substrate", "Pharmacogene", "Inhibitor and direction", "Evidence level",
    "Allele rows", "Phenotype shift (cells)"],
   [["METHADONE", "CYP2D6", "FLUOXETINE inhibits CYP2D6 (pChEMBL = 6.2)", "3",
     "4", "IM/NM -> PM, UM -> IM (3)"],
    ["METHADONE", "CYP2C19", "FLUOXETINE inhibits CYP2C19 (pChEMBL = 7.4)",
     "4", "1", "IM/NM -> PM, UM -> IM (3)"],
    ["METHADONE", "CYP3A4", "FLUOXETINE inhibits CYP3A4 (pChEMBL = 5.4)", "3",
     "5", "IM/NM -> PM, UM -> IM (3)"]],
   "Across the full matrix, 6 unique pharmacogenes (CYP2B6, CYP2C19, CYP2D6, "
   "CYP3A4, OPRM1, SLC6A4) and 216 allele-annotation rows are counted "
   "separately; 9 of 56 cells convert, all on METHADONE (FENTANYL + "
   "BUPRENORPHINE fills 24 non-converting cells; full matrix in "
   "`experiment/tables/table4_clinpgx_psych_overlap.md`).")

_t("4b", "4.3",
   "Table 4b. Open Targets 63-gene panel-background consistency check.",
   ["Disease (class)", "Panel overlap", "Panel-background OR",
    "Panel-background p", "Panel p < 0.05"],
   [["Opioid use disorder (central addiction)", "4/46", "n.d.", "0.274", "No"],
    ["Respiratory depression (central depressant)", "3/46", "n.d.", "0.382",
     "No"],
    ["Peripheral nervous system disorder (peripheral)", "11/46", "1.467",
     "0.437", "No"],
    ["Schizophrenia (central psychiatric)", "16/46", "1.280", "0.466", "No"]],
   "Other 6 of 10 terms are also non-significant (neuropathic pain 4/46, "
   "p = 0.807; bipolar 15/46, p = 0.911; SUD 1/46, p = 0.930; MDD 19/46, "
   "p = 0.936; pain 16/46, p = 0.944; ADHD 6/46, p = 0.988), so 0/10 "
   "survives. `n.d.` = undefined OR (all panel disease genes in network); "
   "overlaps count against 46/57 (80.7%) panel genes in `experiment/tables/table4_clinpgx_psych_overlap.md`.")

_t("4c", "4.3", "Table 4c. ClinicalTrials.gov co-use exclusion audit.",
   ["Trials screened", "Excluding opioid or benzodiazepine co-use", "%",
    "Excluding suicidality"],
   [["695", "292", "42.0", "262"]])

_t("4d", "4.3",
   "Table 4d. CYP2B6 genotype by methadone co-medication stratification "
   "with stereoselective and metabolite context.",
   ["CYP2B6 genotype / layer", "Baseline clinical & metabolite context",
    "FLUOXETINE (triple CYP)", "SERTRALINE (equal S_PK)",
    "ESCITALOPRAM (CYP2C19 only)"],
   [[r"CYP2B6 \*1/\*1",
     r"mean QTc 421 ms in non-\*6/\*6 carriers (n = 168)",
     "S_PK 73.077, 9 phenoconversion cells",
     "S_PK 73.077, same PK pressure, not selected",
     "S_PK 15.385, 3 phenoconversion cells"],
    [r"CYP2B6 \*1/\*6",
     r"heterozygous \*6 carrier inside non-\*6/\*6 QTc stratum",
     "CYP2D6/2C19/3A4 IM/NM -> PM (orthogonal to CYP2B6)",
     "S_PK 73.077 on the same stratum",
     "single CYP2C19 inhibition edge"],
    [r"CYP2B6 \*6/\*6",
     "mean QTc 439 ms (+18 ms, p = 0.017), OR 4.5 for prolonged QTc, C/D "
     "ratio 1.93-fold higher",
     "9 phenoconversion cells on top of baseline",
     "S_PK 73.077 on top of baseline",
     "S_PK 15.385, 3 phenoconversion cells"],
    ["Stereoselectivity & active metabolites",
     "(R)-methadone mediates OPRM1 analgesia (CYP2C19/2D6); (S)-methadone "
     "gives 3.5-fold stronger hERG block (CYP2B6) [23, 29]; buprenorphine "
     "metabolite norbuprenorphine is an ABCB1 efflux substrate limiting CNS "
     "entry",
     "Active metabolite norfluoxetine (t1/2 7-15 d) sustains CYP2D6/2C19/3A4 "
     "inhibition beyond dosing",
     "Lower CYP2D6 potency (pChEMBL 5.9 vs 6.2) without long-lived pan-CYP "
     "metabolite persistence",
     "No sustained pan-CYP metabolite; narrow CYP2C19-only surface "
     "(pChEMBL 5.5)"],
    ["Population background frequency",
     r"CYP2B6\*6 37.49% Sub-Saharan African (\*6/\*6 14.05%) vs 17.45% "
     r"East Asian (\*6/\*6 3.04%); UGT2B15\*2 52.53% European vs 46.76% "
     r"East Asian",
     r"CYP2D6\*10 42.84% East Asian vs 1.57% European on the inhibited "
     r"CYP2D6 axis",
     "Same CYP2D6 background carrying the identical S_PK 73.077",
     "CYP2C19 PM+IM 59.03% East Asian vs 28.63% European"]],
   "Baseline column holds single-drug methadone cohorts [29, 30]; "
   "co-medication columns hold Tier 4 phenoconversion calls as a hypothesis "
   "frame only (no measured clinical CYP2B6-by-SSRI interaction). The "
   "population row is CPIC allele and Hardy-Weinberg diplotype frequency "
   "with NCBI ALFA rs1902023 for UGT2B15 (2026-12-14) [14, 15]; it describes "
   "background prevalence in the biogeographical groups named and carries no "
   "patient-level or pair-level inference.")

# --------------------------------------------------------------------- 4.4 --
_t("5a", "4.4", "Table 5a. FAERS primary metrics with Omega integrated.",
   ["Pair", "Event", "Class-restricted ROR [95% CI]",
    "All-reports ROR [95% CI]", "f11 / f10 / f01 / f00 (%)",
    "n111 / E111 (class)", "Omega (class)", "Omega025 (class)",
    "Omega025 (all)"],
   [["FENTANYL + BUPRENORPHINE", "respiratory depression",
     "1.379 [0.966, 1.969]", "14.346 [10.329, 19.926]",
     "0.9086 / 0.9607 / 0.3690 / 0.6474", "31 / 32.78", "-0.079", "-0.679",
     "-1.172"],
    ["FENTANYL + BUPRENORPHINE", "rash (negative control)",
     "0.256 [0.191, 0.344]", "0.330 [0.246, 0.442]",
     "1.3189 / 2.3439 / 6.5194 / 5.6243", "45 / 222.44", "-2.293", "-2.788",
     "-2.836"],
    ["METHADONE + FLUOXETINE", "serotonin syndrome",
     "1.420 [0.197, 10.257]", "15.800 [10.043, 24.856]",
     "1.6393 / 1.5873 / 1.6372 / 1.1148", "1 / 1.28", "-0.250", "-4.033",
     "-1.517"],
    ["METHADONE + FLUOXETINE", "rash (negative control)",
     "1.046 [0.255, 4.284]", "0.754 [0.531, 1.071]",
     "3.2787 / 0.5291 / 2.3616 / 3.2342", "2 / 1.97", "+0.016", "-2.577",
     "-0.983"],
    ["FENTANYL + LORAZEPAM", "respiratory depression", "0.795 [0.560, 1.128]",
     "9.441 [6.801, 13.107]", "0.5294 / 0.9865 / 0.4339 / 0.5554",
     "32 / 59.63", "-0.888", "-1.477", "-1.835"],
    ["FENTANYL + LORAZEPAM", "rash (negative control)",
     "0.615 [0.531, 0.712]", "0.983 [0.854, 1.132]",
     "3.1100 / 2.2576 / 9.3390 / 5.7217", "188 / 564.54", "-1.584", "-1.825",
     "-0.696"],
    ["METHADONE + FLUOXETINE", "QT prolongation (supplementary)",
     "2.227 [0.544, 9.126]", "27.500 [21.223, 35.635]",
     "3.2787 / 4.4444 / 0.6955 / 1.5328", "2 / 2.71", "-0.361", "-2.954",
     "+0.266"]],
   "Omega follows Noren et al. (2008) [1] with g11 = 1 - 1/(max(r00,r10) + "
   "max(r00,r01) - r00 + 1) and E111 = g11 * n11_tot; rash passes "
   "Omega025 <= 0 on 3/3 core pairs in both universes (14/16 rows "
   "invariant-checked, cell_partition_delta = 0). PHENTERMINE + FLUVOXAMINE "
   "has 0 co-exposed reports (all-reports Omega025 -10.495 rash, -10.352 "
   "respiratory depression). FAERS carries no weight in S_ClinPGx. The QT row "
   "is supplementary and stratum-dependent: the SRI class-restricted universe "
   "holds 2 of 61 co-exposed reports, an Opioid Agonist class-restricted "
   "sensitivity gives 18 of 228 (ROR 30.241, Omega025 +1.337), all reports "
   "give 60 of 1,336 (Omega025 +0.266), and the TWOSIDES snapshot reports PRR "
   "20.000 for QT prolongation and 100.000 for torsade de pointes [31].")

_t("6a", "4.4", "Table 6a. GTEx v8 liver, CNS and cardiac compartmentalisation.",
   ["Gene / class", "Class", "Liver TPM", "CNS max TPM", "Heart LV TPM",
    "log2 liver/CNS", "Spatial call", "Expectation met"],
   [["PK genes (summary, n = 12)", "PK", "-", "-", "0.03 (med)", "-",
     "11/12 liver-enriched", "11/12"],
    ["PD genes (summary, n = 51)", "PD", "-", "-", "0.10 (med)", "-",
     "34/51 CNS-enriched", "34/51"],
    ["KCNH2 (hERG)", "PD", "0.13", "71.03", "26.58", "-8.98",
     "CNS/cardiac-enriched", "Yes"],
    ["ABCB1", "PK", "7.28", "15.72", "1.48", "-1.11", "CNS-enriched", "No"],
    ["ADRA1A", "PD", "14.14", "1.34", "2.27", "3.39", "liver-enriched", "No"]],
   "Heart LV TPM is GTEx v8 Heart_Left_Ventricle median TPM. KCNH2 cardiac "
   "expression (26.58 vs 0.13 liver) explains why non-neural, non-cardiac "
   "LINCS cancer lines (A549/VCAP/MCF7) return 0.000 concordance. 17/51 PD "
   "genes are not CNS-enriched (ADRA1A, CHRNA4 24.86 vs 8.13, COMT, DDIT3, "
   "FOS; full 63-gene panel in `experiment/tables/table6_gtex_spatial_limitations.md`).")

# ----------------------------------------------------------------------- 5 --
_t("6b", "5", "Table 6b. Declared limitations and formal interaction-testing boundary.",
   ["Limitation class", "Declared boundary",
    "Consequence for interpretation"],
   [["Data availability and coverage",
     "BindingDB SOAP 404 recovered via official REST getLigandsByUniprots "
     "(78,738 target-level rows across 10 UniProt targets, 22/22 DBs usable), "
     "while compound scoring remains ChEMBL + PubChem BioAssay; Open Targets "
     "truncated to top 1,500 targets/disease (46/57 genes from 63-gene panel); "
     "lorazepam has 0 Tier-2 edges; ABCB1 and 17/51 PD genes break GTEx "
     "expectation",
     "potency scoring rests on ChEMBL + BioAssay; Open Targets is a panel "
     "consistency check only; zero axis scores can reflect missing data"],
    ["Assay & species extrapolation",
     "rodent GEO Tier 3 at supratherapeutic dosing; LINCS restricted to "
     "non-neural, non-cardiac cancer lines (A549, VCAP, MCF7) lacking KCNH2 "
     "cardiac/neural context; 0.000 concordance is a null result",
     "no human-brain or cardiac transcriptomic confirmation is claimed"],
    ["Formal synergy/antagonism (Independent Action & SIDER 4.1)",
     "Independent Action requires shared-cohort absolute risks (p0, pA, pB, "
     "pAB), excess risk Ei = (pi - p0)/(1 - p0), expected joint effect "
     "EA + EB - EA * EB and margin delta; SIDER 4.1 [32] provides single-drug "
     "label frequency bands only (no pair risk), while openFDA FAERS [18] and "
     "TWOSIDES [31] count spontaneous reports without exposed denominators, "
     "dosing overlap or follow-up timing",
     "formal synergy, additivity and antagonism are indeterminate from public "
     "spontaneous reports and single-drug labels alone; cohort incidence "
     "studies are required"],
    ["Scoring, cohort & psychiatric scope",
     "min-max relative scaling; two declared overrides; no antagonism "
     "comparator survives; FAERS excluded from S_ClinPGx (post-hoc only; "
     "METHADONE + FLUOXETINE n111 = 1; PHENTERMINE + FLUVOXAMINE 0 reports); "
     "Stage-0 cutoff (354 -> 319 -> 50) excludes hallucinogens and emerging "
     "NPS; psychiatric arm omits mood stabilisers/anticonvulsants (lithium, "
     "valproate, carbamazepine, lamotrigine), atypical sedating "
     "antidepressants (mirtazapine, trazodone) and CYP induction",
     "ranks are internal to this 64-compound, 1,261-pair cohort and do not "
     "generalise to excluded classes or induction-driven interactions"],
    ["US clinical labelling cutoff",
     "Stage-0 clinical arm requires US records (DailyMed v2, ClinPGx, openFDA "
     "generic_name), excluding non-US benzodiazepines (flunitrazepam PF 002, "
     "etizolam PE 009, nitrazepam PN 002, lormetazepam PL 005) despite "
     "passing the mechanistic arm",
     "absence is a US-jurisdiction labelling artefact, not absence of "
     "pharmacology"],
    ["mech = 0 means no record",
     "8 single-CID clinical entries (difenoxin, heroin, remifentanil, "
     "dihydrocodeine, butalbital, pentobarbital, clorazepate, phendimetrazine) "
     "lack human potency < 10 uM in ChEMBL, BioAssay or BindingDB",
     "mech = 0 records a database gap, not absence of biological mechanism"]])


def render(tid: str) -> str:
    """The full Markdown block for one table: caption, pipe table, footnote."""
    s = _SPEC[tid]
    n = len(s["header"])
    out = [f"**{s['caption']}**", "",
           "| " + " | ".join(s["header"]) + " |",
           "|" + "---|" * n]
    for row in s["rows"]:
        if len(row) != n:
            raise ValueError(f"Table {tid}: row has {len(row)} cells, "
                             f"header has {n}: {row}")
        if any("|" in c for c in row):
            raise ValueError(f"Table {tid}: a cell contains a pipe: {row}")
        out.append("| " + " | ".join(row) + " |")
    if s["footnote"]:
        out += ["", s["footnote"]]
    return "\n".join(out)


TABLE_IDS = list(_SPEC)


#: a Markdown heading, with the section number the manifest uses
_HEADING_RE = re.compile(r"^#{2,3}\s+(\d(?:\.\d)?)[.\s]", re.M)


def _drop_misplaced_duplicates(md: str) -> str:
    """When a placeholder is written twice, keep the copy in its own section.

    `inject` keeps the first occurrence and drops the rest, which is wrong when
    the model prints `<<TABLE_5a>>` early in Section 4.1 and again, correctly,
    in Section 4.4: the surviving copy is then the misplaced one and the table
    order gate fails on a document whose second copy was right. The copy that
    sits in the section the manifest assigns is kept instead.
    """
    lines = md.splitlines()
    sec_of = []
    cur = ""
    for line in lines:
        m = _HEADING_RE.match(line + "\n")
        if m:
            cur = m.group(1)
        sec_of.append(cur)

    hits: dict[str, list[int]] = {}
    for n, line in enumerate(lines):
        for m in PLACEHOLDER_RE.finditer(line):
            hits.setdefault(m.group(1), []).append(n)

    drop: set[int] = set()
    for tid, idxs in hits.items():
        if len(idxs) < 2 or tid not in _SPEC:
            continue
        want = _SPEC[tid]["section"]
        # a table of 4.3 is at home under '4.3'; '4' alone is not its section
        keep = next((n for n in idxs if sec_of[n] == want), idxs[0])
        drop.update(n for n in idxs if n != keep)

    if not drop:
        return md
    out = []
    for n, line in enumerate(lines):
        if n in drop:
            stripped = PLACEHOLDER_RE.sub("", line).strip()
            if not stripped:
                continue
            out.append(stripped)
        else:
            out.append(line)
    return "\n".join(out)


def inject(md: str) -> tuple[str, list[str], list[str]]:
    """Replace every `<<TABLE_xx>>` placeholder with its verified block.

    Returns (markdown, missing, unknown): `missing` are table ids the draft
    never placed, `unknown` are placeholders that name no known table.
    """
    md = _drop_misplaced_duplicates(md)
    seen, unknown, repeated = set(), [], []

    def sub(m):
        tid = m.group(1)
        if tid not in _SPEC:
            unknown.append(tid)
            return ""
        if tid in seen:
            # the model wrote the same placeholder twice; the second copy is
            # dropped rather than rendered, which is what the "each table
            # appears exactly once" gate would otherwise catch after the fact
            repeated.append(tid)
            return ""
        seen.add(tid)
        return render(tid)

    # a placeholder is expected on a line of its own; tolerate stray
    # surrounding whitespace or an accidental bold wrapper
    md = re.sub(r"^[ \t]*\*{0,2}(<<TABLE_[0-9][a-z]>>)\*{0,2}[ \t]*$",
                r"\1", md, flags=re.M)
    md = PLACEHOLDER_RE.sub(sub, md)
    # a dropped duplicate leaves a blank line behind
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md, [t for t in _SPEC if t not in seen], unknown + repeated


def place_missing(md: str) -> tuple[str, list[str]]:
    """Add a placeholder the draft never wrote, at the end of its own section.

    A draft that omits one of the 16 placeholders is otherwise correct prose,
    and the manifest already fixes which section each table belongs to, so the
    placeholder is appended to that section rather than the draft being thrown
    away. Returns (markdown, ids placed).
    """
    present = set(PLACEHOLDER_RE.findall(md))
    missing = [t for t in _SPEC if t not in present]
    if not missing:
        return md, []

    # section number -> (start, end) line indices of its own body
    lines = md.splitlines()
    heads = [(i, m.group(1)) for i, line in enumerate(lines)
             if (m := _HEADING_RE.match(line + "\n"))]
    spans = {}
    for n, (i, num) in enumerate(heads):
        end = heads[n + 1][0] if n + 1 < len(heads) else len(lines)
        # a section's own body stops where its first subsection starts
        spans[num] = (i + 1, end)

    order = list(_SPEC)
    placed = []
    for tid in missing:
        sec = _SPEC[tid]["section"]
        if sec not in spans:
            continue
        start, end = spans[sec]
        # insert in manifest order, not at the end of the section: appending
        # <<TABLE_1a>> after 1b and 1c satisfies the "all 16 present" check and
        # then fails the table-order gate instead
        at = None
        for n in range(start, end):
            m = PLACEHOLDER_RE.search(lines[n])
            if m and m.group(1) in order and order.index(m.group(1)) > order.index(tid):
                at = n
                break
        if at is None:
            at = end
            while at > start and not lines[at - 1].strip():
                at -= 1
            lines[at:at] = ["", f"<<TABLE_{tid}>>"]
        else:
            lines[at:at] = [f"<<TABLE_{tid}>>", ""]
        placed.append(tid)
        # every later span shifts by the two inserted lines
        spans = {k: (s + 2 if s > at else s, e + 2 if e >= at else e)
                 for k, (s, e) in spans.items()}
    return "\n".join(lines), placed


def stats() -> dict:
    """Row accounting, so the budget is checkable without building a draft."""
    data_rows = sum(len(s["rows"]) for s in _SPEC.values())
    return {"tables": len(_SPEC), "data_rows": data_rows,
            "pipe_rows": data_rows + 2 * len(_SPEC),
            "footnotes": sum(1 for s in _SPEC.values() if s["footnote"]),
            "max_columns": max(len(s["header"]) for s in _SPEC.values())}


if __name__ == "__main__":
    import json
    for tid in TABLE_IDS:
        render(tid)
    print(json.dumps(stats(), indent=1))
