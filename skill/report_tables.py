#!/usr/bin/env python
"""Canonical, pre-validated Markdown for every table of `report/final_report.md`.

Visual-refactor edition (14 compact tables; includes plain-language Table 2c for
Section 2.3; the retired ClinPGx phenoconversion and Open Targets tables of
Section 4.3 are replaced by Fig13 Panel B and Fig12, as Tables 3d and 3e are by
Fig8 and Fig10; the two surviving Section 4.3 tables are numbered Table 4a and
Table 4b, and Table 4b carries the population-prevalence matrix that Fig13
Panel B does not encode):
  - Every table cell is strictly <= 10 words (values, labels, or compact phrases;
    no full sentences).
  - Every table caption is strictly descriptive and <= 60 words.
  - Verbose multi-sentence footnotes are removed so no injected prose violates
    the <= 40-word / <= 2-number / zero-repeated-numeric hard gates.
  - Table 6b consolidates all limitations into a 3-column matrix:
    `Limitation | Impact on interpretation | Resolution`.

Row budget (14 tables):
    76 data rows + 14 header rows + 14 delimiter rows = 104 pipe rows.
    `stats()` recomputes this from `_SPEC`, so it is the figure to trust
    after any row is added or removed.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

#: data/data_provenance.json is the ledger of record: one entry per database,
#: each with its own row_count. Table 1a restates it in aggregate form, so the
#: aggregates are derived here rather than typed in. They were typed in once,
#: and when TWOSIDES was added as the 22nd database the table kept the old
#: total and annotated the gap as "(+27)", which told a reader nothing.
_PROV_PATH = Path(__file__).resolve().parent.parent / "data" / "data_provenance.json"
_FACTS_PATH = Path(__file__).resolve().parent.parent / "experiment" / "verified_facts.json"

#: Table 1a groups the 22 databases into 6 functional rows. Every database in
#: the ledger must appear in exactly one group, and _provenance_rows() fails
#: loudly if the ledger gains or loses one.
_DB_GROUPS: list[tuple[str, str, list[str]]] = [
    ("Identity and registry", "INCB Y65/G36, PubChem, UniProtKB",
     ["PubChem (PUG REST) + INCB Yellow/Green List", "UniProt",
      "INCB exclusion & identity audit"]),
    ("Human bioactivity", "ChEMBL REST, PubChem BioAssay",
     ["ChEMBL", "PubChem BioAssay"]),
    ("Toxicogenomics and mechanism", "CTD, AOP-Wiki, LINCS L1000",
     ["CTD (Comparative Toxicogenomics Database)", "AOP-Wiki",
      "LINCS L1000 (CD signatures)"]),
    ("Interactome and pathways", "STRING v12, KEGG, Reactome",
     ["STRING", "KEGG", "Reactome"]),
    ("Clinical, PGx, expression, PV",
     "ClinPGx, Open Targets, FAERS, TWOSIDES, GTEx, GEO",
     ["ClinPGx (PharmGKB)", "Open Targets Platform", "openFDA FAERS",
      "TWOSIDES (nSIDES)", "GTEx v8", "GEO (NCBI Gene Expression Omnibus)",
      "DailyMed", "ClinicalTrials.gov", "MyGene.info",
      "PubMed (NCBI E-utilities)"]),
    ("Quantitative binding affinity", "BindingDB REST getLigandsByUniprot, 10 targets",
     ["BindingDB"]),
]

#: TWOSIDES is the one database whose rows are post-hoc validation endpoints
#: rather than integrated scoring input. Table 1a and the Fig2 caption both
#: state the split the same way, so a reader never has to reconcile two
#: different totals.
_TWOSIDES_KEY = "TWOSIDES (nSIDES)"


def _provenance_rows() -> tuple[list[list[str]], int, int]:
    """Build Table 1a's body straight from the provenance ledger."""
    dbs = json.loads(_PROV_PATH.read_text(encoding="utf-8"))["databases"]
    grouped = {name for _l, _s, names in _DB_GROUPS for name in names}
    missing = set(dbs) - grouped
    unknown = grouped - set(dbs)
    if missing or unknown:
        raise RuntimeError(
            f"Table 1a groups are out of step with {_PROV_PATH.name}: "
            f"ungrouped={sorted(missing)} absent-from-ledger={sorted(unknown)}. "
            f"Add the database to _DB_GROUPS, then rebuild.")
    rows, total = [], 0
    for label, sources, names in _DB_GROUPS:
        n = sum(int(dbs[k]["row_count"]) for k in names)
        total += n
        rows.append([label, str(len(names)), sources, f"{n:,}",
                     "ok" if all(dbs[k]["status"] == "ok" for k in names)
                     else "partial"])
    n_ok = sum(1 for v in dbs.values() if v["status"] == "ok")
    tw = int(dbs[_TWOSIDES_KEY]["row_count"])
    rows.append([f"Total ({n_ok}/{len(dbs)} usable)", str(len(dbs)),
                 "All functional groups (scoring 0-100)",
                 f"{total - tw:,} integrated + {tw} TWOSIDES ({total:,} total)",
                 "ok"])
    return rows, n_ok, len(dbs)


_T1A_ROWS, _T1A_OK, _T1A_N = _provenance_rows()


def _annotation_bias_rows() -> list[list[str]]:
    """Build the two annotation-bias control rows of Table 3c from verified_facts.json."""
    facts = json.loads(_FACTS_PATH.read_text(encoding="utf-8"))
    abc = facts["robustness"]["annotation_bias_control"]
    ols_j = abc["ols_models"]["joint_degree_and_annotation"]
    ols_d = abc["ols_models"]["target_degree_product"]
    corr_j = abc["correlations"]["spearman_shipped_vs_residual_joint"]
    kp = abc["key_pairs"]
    fb = kp["FENTANYL + BUPRENORPHINE"]
    mf = kp["METHADONE + FLUOXETINE"]
    fl = kp["FENTANYL + LORAZEPAM"]
    return [
        [f"Joint deg+ann OLS, log10 product (R2 = {ols_j['r_squared']:.4f})",
         f"{corr_j:.4f}",
         f"1D R2 = {ols_d['r_squared']:.4f}",
         f"{fb['S_conv_residual_deg']:+.3f} (#{fb['residual_deg_rank']})",
         f"{mf['S_conv_residual_deg']:+.3f} (#{mf['residual_deg_rank']})",
         f"{fl['S_conv_residual_deg']:+.3f} (#{fl['residual_deg_rank']})"],
        [f"Degree-stratum null ({abc['n_permutations_stratum']:,} perms)",
         f"Q3 {fb['deg_stratum_pct']:.1f}% / Q4 {mf['deg_stratum_pct']:.1f}%",
         f"S0 {fl['deg_stratum_pct']:.1f}%",
         f"p = {fb['perm_track_stratum_p']:.4f} (trk)",
         f"p = {mf['perm_stratum_p']:.4f}",
         f"p = {fl['perm_stratum_p']:.4f}"],
    ]


_T3C_BIAS_ROWS = _annotation_bias_rows()

#: placeholder written by the model, one per table, each on its own line
PLACEHOLDER = "<<TABLE_{}>>"
PLACEHOLDER_RE = re.compile(r"<<TABLE_([0-9][a-z])>>")

#: table id -> (section it belongs to, caption, header cells, data rows,
#:              footnote or None)
_SPEC: dict[str, dict] = {}


def _t(tid, section, caption, header, rows, footnote=None):
    _SPEC[tid] = {"section": section, "caption": caption, "header": header,
                  "rows": rows, "footnote": footnote}


# --------------------------------------------------------------------- 2.1 --
_t("1a", "2.1", f"Table 1a. Database provenance by functional group ({_T1A_OK}/{_T1A_N} usable).",
   ["Functional group", "DBs", "Representative sources", "Rows retained", "Status"],
   _T1A_ROWS)

#: Table 1b lists only substances the manuscript actually discusses. ZOLPIDEM
#: (PZ 002) was carried in the screening pool but appears in no prose sentence,
#: no figure and no other table, so a reader met a registry row that nothing in
#: the report ever used. It is dropped here rather than annotated: a row whose
#: only purpose is to be explained away is noise.
#: The retrieval date used to sit in a sixth column, repeating one identical
#: value down every row. It told a reader nothing the ledger does not hold, so
#: the retrieval timestamps stay in data/data_provenance.json and the table
#: keeps only the identifiers it exists to verify.
_t("1b", "2.1", "Table 1b. Verified INCB registry metadata for analyzed substances.",
   ["IDS code", "Schedule", "INN", "PDF p.", "CID"],
   [["NM 002", "Schedule I", "METHADONE", "p. 5", "CID 4095"],
    ["NF 001", "Schedule I", "FENTANYL", "p. 5", "CID 3345"],
    ["PM 011", "Schedule I", "MDMA", "p. 5", "CID 1615"],
    ["PB 006", "Schedule III", "BUPRENORPHINE", "p. 9", "CID 644073"],
    ["PM 016", "Schedule IV", "MIDAZOLAM", "p. 11", "CID 4192"],
    ["PL 004", "Schedule IV", "LORAZEPAM", "p. 11", "CID 3958"]])

_t("1c", "2.1", "Table 1c. Stage-0 INCB exclusion and identifier-trap audit.",
   ["Audit category", "INCB entries", "n", "Decision", "Basis"],
   [["Structural ambiguity", "PM 017 4-methylaminorex, PT 002 THC", "2",
     "EXCLUDED", "Unresolved stereochemistry or isomer set"],
    ["Plant/process mixtures", "NC 001 cannabis, NC 003 coca, NO 001 opium", "5",
     "EXCLUDED", "Not single chemical entities"],
    ["Statistical codes", "NC 020-NC 065 (CPS), NX 010-NX 040", "28",
     "EXCLUDED", "INCB reporting codes (35 total excluded)"],
    ["Name/ID traps", "DMA/DOC/PMA, clonazolam CAS, duloxetine MeSH", "6",
     "CORRECTED", "Full-name lookup, CAS fix, MeSH query"]])

# --------------------------------------------------------------------- 2.2 --
_t("2a", "2.2", "Table 2a. Edge definitions, evidence tiers, and portfolio roles.",
   ["Edge type", "Tier", "Pre-declared rule", "Portfolio use"],
   [["Clinical label and PGx", "Tier 1", "DailyMed FDA label, ClinPGx 1A/1B, PubMed",
     "Clinical anchor"],
    ["Chemical to human target", "Tier 2", "ChEMBL/BindingDB < 10 uM or Active BioAssay",
     "Measured edges"],
    ["Curated chemical-gene", "Tier 2/4", "CTD rows filtered to experimental support",
     "Measured or literature"],
    ["Rodent DEG to human", "Tier 3", "GEO abs(log2FC) >= 1.0, MyGene orthologs",
     "Extrapolated edges"],
    ["PPI, pathway, and AOP", "Tier 4", "STRING >= 700 (2 hops), KEGG/Reactome, AOP-Wiki",
     "Computational hypothesis"]])

_t("2b", "2.2", "Table 2b. CTD noise filtering and GEO ortholog-bridge summary.",
   ["Filter step", "Input", "Output", "Key metric", "Tier use"],
   [["CTD experimental filter", "34,623 rows / 21,389 pairs",
     "1,177 rows / 236 pairs", "96.6% noise reduction", "Tier 2/4 edges"],
    ["GEO primary (abs(log2FC) >= 1.0)", "95,184 probes",
     "18 probes -> 11 human orthologs", "6 probes BH-FDR < 0.05",
     "Tier 3 + 4 Tier-2 GDS5047"],
    ["GEO sensitivity (abs(log2FC) >= 0.5)", "95,184 probes",
     "504 probes -> 352 human orthologs", "Spearman 0.9378; Jaccard 0.6129",
     "Axis-3 sensitivity check"]])

# --------------------------------------------------------------------- 2.3 --
_t("2c", "2.3",
   "Table 2c. Plain-language scoring and cohort max-normalization rules for the four convergence axes.",
   ["Axis (Weight)", "What it captures", "Raw evidence rule", "Scaling to 0-100"],
   [["S_PK (0.25)", "Bidirectional metabolic enzyme inhibition",
     "pChEMBL>=6 (+1.0), >=5 (+0.6), weak (+0.3); liver TPM>10 (+0.2)",
     "Divide by cohort max, times 100 (0 stays 0)"],
    ["S_PD_AOP (0.30)", "Direct targets and downstream pathway convergence",
     "Targets 30%, KE+5x cross-MIE 30%, 2-hop PPI 20%, pathways 20%",
     "Normalize each term to 0-100, weight-sum, rescale by max"],
    ["S_TX (0.20)", "Transcriptomic expression pattern concordance",
     "LINCS concordance (0-1) + GEO human ortholog overlap (0-0.5)",
     "Divide combined sum by cohort max, times 100"],
    ["S_ClinPGx (0.25)", "Pharmacogenomic and nervous-system network linkage",
     "PGx genes (40/75) + nervous-system score (35/75); FAERS removed",
     "Normalize both terms, reweight over 0.75, rescale by max"],
    ["S_conv (Composite)", "Overall four-axis interaction convergence",
     "0.25(S_PK) + 0.30(S_PD_AOP) + 0.20(S_TX) + 0.25(S_ClinPGx)",
     "Automatically stays 0-100 because weights sum to 1.0"]])

# ----------------------------------------------------------------------- 3 --
_t("3a", "3", "Table 3a. Stage-1 screening outcome for retained and excluded pairs.",
   ["Outcome", "Pair", "Rank / 1,261", "S_base", "S_PK", "S_PD_AOP",
    "S_TX", "S_ClinPGx", "S_conv"],
   [["Core 1 (cross-MIE, bidirectional)", "FENTANYL + BUPRENORPHINE", "127",
     "4", "0.0", "49.018", "0.0", "69.975", "32.199"],
    ["Core 2 (PK + 5-HT hub)", "METHADONE + FLUOXETINE", "3",
     "2", "73.077", "39.156", "52.310", "78.797", "60.178"],
    ["Core 3 (PK-sparing contrast)", "FENTANYL + LORAZEPAM", "1033",
     "0", "0.0", "0.0", "0.0", "18.393", "4.598"],
    ["Excluded (PK-PD conflict)", "MDMA + FLUOXETINE", "1",
     "5", "76.923", "94.612", "52.310", "32.678", "66.246"],
    ["Excluded (CTD 3 -> 0)", "PHENTERMINE + FLUVOXAMINE", "512",
     "0", "0.0", "2.358", "62.274", "14.037", "16.671"],
    ["Excluded (non-neural LINCS)", "MIDAZOLAM + RISPERIDONE", "434",
     "1", "0.0", "23.289", "7.473", "40.130", "18.514"]])

_t("3b", "3", "Table 3b. Circularity-free ablation metrics and TWOSIDES benchmark.",
   ["Metric", "Value"],
   [["Spearman (base,conv) / (base,ind) / (conv,ind)", "0.6513 / 0.5861 / 0.9936"],
    ["Pairs tied at zero by S_base", "726 of 1,261 (57.6%)"],
    ["Top-50 S_conv outside S_base Top-50", "32 (median gain 42.5, max 491)"],
    ["S_base = 0 cross-MIE in S_indirect Top-50/100", "0/215 (0.0%) / 5/215 (2.3%)"],
    ["TWOSIDES AUROC (1,261 pairs; 706 pos)", "S_conv 0.7017 vs S_base 0.6504 (+0.0513, p=4.015e-05)"]])

_t("3c", "3", "Table 3c. Sensitivity, leakage-ablation, and annotation-bias rank stability.",
   ["Model", "Spearman / R2", "Top-50 / Null", "Fen+Bup", "Met+Flu", "Fen+Lor"],
   [["Drop S_PK (0 / 0.40 / 0.27 / 0.33)", "0.9745", "33/50", "83", "17", "1025"],
    ["Drop S_PD_AOP (0.36 / 0 / 0.29 / 0.36)", "0.8672", "28/50", "259", "1", "952"],
    ["Drop S_TX (0.31 / 0.38 / 0 / 0.31)", "0.9103", "36/50", "79", "11", "954"],
    ["Drop S_ClinPGx (0.33 / 0.40 / 0.27 / 0)", "0.9439", "39/50", "294", "8", "1191"],
    ["16-model +/-0.10 weight grid", "0.9782 to 0.9989", "-", "88-204", "1-13", "1015-1055"],
    ["FAERS restored (12/1,261 pairs)", "0.9985", "49/50", "127", "3", "1033"],
    ["Percentile axis rescaling", "0.9624", "-", "294", "3", "1095"],
    ["Degree-only OLS, log1p terms (R2 57.75%)", "0.4829", "30/50", "rank 85", "rank 5", "rank 335"]]
   + _T3C_BIAS_ROWS)

# --------------------------------------------------------------------- 4.3 --
# The ClinPGx phenoconversion matrix and the Open Targets 63-gene panel check
# were retired as tables to eliminate figure-table redundancy: Fig13 Panel B +
# Fig10 Panel A already display all phenoconversion shifts, row counts, and CYP
# pChEMBL values, and Fig12 already labels every Open Targets overlap and Fisher
# p-value. The two tables that survive in Section 4.3 therefore carry the
# sequential numbers 4a and 4b: no table number is skipped.
_t("4a", "4.3", "Table 4a. ClinicalTrials.gov psychiatric and SUD co-use exclusion audit.",
   ["Trials screened", "Opioid/BZD co-use excluded", "%", "Suicidality excluded"],
   [["695", "292", "42.0", "262"]])

# Background prevalence of the four pharmacogenetic variants that carry this
# study's phenoconversion argument. Without it the genotype grid reads as a
# rare-variant curiosity; these are the frequencies that make inter-individual
# adverse-event variation a population-level expectation.
# Sources: CPIC allele/diplotype API (CYP2B6, CYP2D6, CYP2C19) and NCBI dbSNP
# ALFA rs1902023 (UGT2B15), as recorded in
# experiment/sensitivity_and_audit_analyses.json (A9).
_t("4b", "4.3", "Table 4b. Background population prevalence of the four pharmacogenetic variants carrying the phenoconversion argument, contrasting the highest and lowest biogeographical groups curated by CPIC and by NCBI ALFA. The CYP2C19 row combines poor and intermediate metabolizer prevalence.",
   ["Variant", "Clinical function", "Highest group", "Lowest group"],
   [["CYP2B6\\*6", "Decreased function", "Sub-Saharan African 37.49%", "East Asian 17.45%"],
    ["UGT2B15\\*2", "Decreased glucuronidation", "European 52.53%", "East Asian 46.76%"],
    ["CYP2D6\\*10", "Decreased function", "East Asian 42.84%", "European 1.57%"],
    ["CYP2C19 PM+IM", "Reduced metabolism", "East Asian 59.03%", "European 28.63%"]])

# --------------------------------------------------------------------- 4.4 --
_t("5a", "4.4", "Table 5a. openFDA FAERS dual-universe ROR and Noren Omega metrics, with the rash negative control estimable on 3/3 core pairs.",
   ["Pair", "Event", "Class ROR [95% CI]", "All ROR [95% CI]",
    "f11/f10/f01/f00 (%)", "n111/E111", "Omega", "Omega025 (cl)", "Omega025 (all)"],
   [["FENTANYL + BUPRENORPHINE", "respiratory depression", "1.379 [0.966, 1.969]",
     "14.346 [10.329, 19.926]", "0.91/0.96/0.37/0.65", "31 / 32.78",
     "-0.079", "-0.679", "-1.172"],
    ["FENTANYL + BUPRENORPHINE", "rash (control)", "0.256 [0.191, 0.344]",
     "0.330 [0.246, 0.442]", "1.32/2.34/6.52/5.62", "45 / 222.44",
     "-2.293", "-2.788", "-2.836"],
    ["METHADONE + FLUOXETINE", "serotonin syndrome", "1.420 [0.197, 10.257]",
     "15.800 [10.043, 24.856]", "1.64/1.59/1.64/1.11", "1 / 1.28",
     "-0.250", "-4.033", "-1.517"],
    ["METHADONE + FLUOXETINE", "rash (control)", "1.046 [0.255, 4.284]",
     "0.754 [0.531, 1.071]", "3.28/0.53/2.36/3.23", "2 / 1.97",
     "+0.016", "-2.577", "-0.983"],
    ["FENTANYL + LORAZEPAM", "respiratory depression", "0.795 [0.560, 1.128]",
     "9.441 [6.801, 13.107]", "0.53/0.99/0.43/0.56", "32 / 59.63",
     "-0.888", "-1.477", "-1.835"],
    ["FENTANYL + LORAZEPAM", "rash (control)", "0.615 [0.531, 0.712]",
     "0.983 [0.854, 1.132]", "3.11/2.26/9.34/5.72", "188 / 564.54",
     "-1.584", "-1.825", "-0.696"],
    ["METHADONE + FLUOXETINE", "QT prolongation (supp.)", "2.227 [0.544, 9.126]",
     "27.500 [21.223, 35.635]", "3.28/4.44/0.70/1.53", "2 / 2.71",
     "-0.361", "-2.954", "+0.266"]])

_t("6a", "4.4", "Table 6a. GTEx v8 liver, CNS, and Heart_Left_Ventricle median TPM.",
   ["Gene / class", "Class", "Liver TPM", "CNS max", "Heart LV",
    "log2 L/CNS", "Spatial call", "Met"],
   [["PK panel (n = 12)", "PK", "-", "-", "0.03 (med)", "-",
     "11/12 liver-enriched", "11/12"],
    ["PD panel (n = 51)", "PD", "-", "-", "0.10 (med)", "-",
     "34/51 CNS-enriched", "34/51"],
    ["KCNH2 (hERG)", "PD", "0.13", "71.03", "26.58", "-8.98",
     "CNS/cardiac-enriched", "Yes"],
    ["ABCB1", "PK", "7.28", "15.72", "1.48", "-1.11", "CNS-enriched", "No"],
    ["ADRA1A", "PD", "14.14", "1.34", "2.27", "3.39", "Liver-enriched", "No"]])

# ----------------------------------------------------------------------- 5 --
_t("6b", "5", "Table 6b. Consolidated study limitations, interpretive impact, and resolutions.",
   ["Limitation", "Impact on interpretation", "Resolution"],
   [["BindingDB REST returns target-level records",
     "Compound scoring rests on ChEMBL and BioAssay",
     "Use BindingDB for target-level cross-checks"],
    ["Open Targets 63-gene panel bias",
     "Zero terms significant on panel background",
     "Anchor psychiatric linkage to DailyMed and CTD"],
    ["Non-neural non-cardiac LINCS lines",
     "Null concordance reflects assay tissue mismatch",
     "Profile neural and cardiomyocyte cell models"],
    ["Rodent GEO supratherapeutic dosing",
     "Cross-species orthologs stay Tier-3 extrapolation",
     "Validate expression shifts in human tissue"],
    ["Spontaneous FAERS and SIDER reports",
     "Lacks denominators for Independent Action synergy",
     "Measure incidence in shared-cohort EHR data"],
    ["US FDA clinical labeling cutoff",
     "Excludes non-US benzodiazepines by jurisdiction",
     "Integrate EMA and PMDA product labels"],
    ["Missing potency (mech = 0; lorazepam)",
     "Zero scores reflect absent assay records",
     "Run targeted human in vitro potency assays"],
    ["Excluded hallucinogens, NPS, CYP induction",
     "Ranks do not cover omitted classes or induction",
     "Extend panel with signed induction edges"]])


def render(tid: str) -> str:
    """The full Markdown block for one table: caption, pipe table, optional footnote."""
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


#: The reading-guide sentence printed directly above each table, and the prose
#: paragraph of its section the table follows (None = after the last one).
#: The guides are fixed text. They describe what a table holds, which does not
#: change between generations, and asking the model to write and place them was
#: the most frequent cause of a failed draft (Gates C8, C14, C15).
GUIDES: dict[str, tuple[str, int | None]] = {
    "1a": ("Table 1a lists the databases by functional group, with their "
           "representative sources and retained rows.", None),
    "1b": ("Table 1b records the registry identifiers behind each analyzed "
           "substance.", None),
    "1c": ("Table 1c sets out which registry entries were excluded and which "
           "identifier traps were corrected.", None),
    "2a": ("Table 2a pairs each edge type with its evidence tier and its role "
           "in the portfolio.", 1),
    "2b": ("Table 2b tracks how many records survive each filtering step.", None),
    "2c": ("Table 2c breaks down how each axis converts raw evidence into a "
           "cohort-relative score.", None),
    "3a": ("Table 3a compares the retained and excluded pairs axis by axis.", None),
    "3b": ("Table 3b gives the ablation metrics beside the published TWOSIDES "
           "benchmark.", None),
    "3c": ("Table 3c contrasts the rank of each core pair across the "
           "sensitivity models.", None),
    "4a": ("Table 4a tabulates the trial exclusions that remove co-exposed "
           "patients.", 2),
    "4b": ("Table 4b contrasts the highest and lowest population prevalence of "
           "each variant.", None),
    "5a": ("Table 5a separates the class-restricted estimates from the "
           "all-reports estimates for each pair and event.", 1),
    "6a": ("Table 6a compares liver, brain and heart expression, so the "
           "exceptions can be read against the panel summary.", None),
    "6b": ("Table 6b collects each limitation with its effect on "
           "interpretation and its resolution.", 1),
}
if list(GUIDES) != TABLE_IDS:
    raise RuntimeError("GUIDES and _SPEC must list the same tables in the same order")


def assemble(md: str, figures: list[tuple[str, str, str]]) -> tuple[str, list[str]]:
    """Place every figure line, table guide and table into pure prose.

    `figures` is [(label, section, image line), ...] in display order. A figure
    follows the first paragraph of its section that cites it, never before the
    figure that precedes it; an uncited one joins its predecessor. A table
    follows the paragraph GUIDES names. Returns the text and whatever could
    not be placed because its section is missing.
    """
    chunks = [c.strip() for c in
              re.split(r"\n\s*\n", re.sub(r"(?m)^(#{1,6} .*)$", r"\n\1\n", md))
              if c.strip()]
    paras: dict[str, list[int]] = {}
    cur = ""
    for n, c in enumerate(chunks):
        if c.startswith("#"):
            m = _HEADING_RE.match(c + "\n")
            cur = m.group(1) if m else ""
        elif cur:
            paras.setdefault(cur, []).append(n)

    after: dict[int, list[str]] = {}
    unplaced: list[str] = []
    last: dict[str, int] = {}
    for label, sec, line in figures:
        own = paras.get(sec)
        if not own:
            unplaced.append(label)
            continue
        cited = next((n for n in own
                      if re.search(rf"\b{label}\b", chunks[n])), own[0])
        last[sec] = max(cited, last.get(sec, own[0]))
        after.setdefault(last[sec], []).append(line)
    last = {}
    for tid, (guide, pos) in GUIDES.items():
        sec = _SPEC[tid]["section"]
        own = paras.get(sec)
        if not own:
            unplaced.append(f"Table {tid}")
            continue
        at = own[-1] if pos is None else own[min(pos, len(own)) - 1]
        last[sec] = max(at, last.get(sec, at))
        after.setdefault(last[sec], []).extend([guide, render(tid)])

    out: list[str] = []
    for n, c in enumerate(chunks):
        out += [c, *after.get(n, [])]
    return "\n\n".join(out) + "\n", unplaced


def stats() -> dict:
    """Row and cell-length accounting."""
    data_rows = sum(len(s["rows"]) for s in _SPEC.values())
    max_cell_words = 0
    over_10 = []
    for tid, s in _SPEC.items():
        for ri, row in enumerate([s["header"]] + s["rows"]):
            for ci, cell in enumerate(row):
                w = len(cell.split())
                if w > max_cell_words:
                    max_cell_words = w
                if w > 10:
                    over_10.append((tid, ri, ci, w, cell))
    return {"tables": len(_SPEC), "data_rows": data_rows,
            "pipe_rows": data_rows + 2 * len(_SPEC),
            "footnotes": sum(1 for s in _SPEC.values() if s["footnote"]),
            "max_columns": max(len(s["header"]) for s in _SPEC.values()),
            "max_cell_words": max_cell_words,
            "cells_over_10_words": over_10}


if __name__ == "__main__":
    import json
    for tid in TABLE_IDS:
        render(tid)
    print(json.dumps(stats(), indent=1))
