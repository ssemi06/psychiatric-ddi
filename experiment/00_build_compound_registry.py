"""Phase 0 - Build the objective Stage-0 cutoff screening pool (50 INCB + 14 psychiatric co-meds = 64 compounds, 1,261 pairs).

- Reads experiment/incb_full_funnel_audit.csv (all 354 unique INCB Yellow 65th + Green 36th entries).
- Applies the objective Stage-0 cutoff (Option 2, openFDA generic_name criterion):
    1) Exclude non-1:1 / mixture / statistical-code entries (354 -> 319 PubChem single CID; Y145 / G174).
    2) Require Mechanistic DB (ChEMBL human <10 uM OR PubChem BioAssay human Active OR BindingDB >= 1)
       AND Clinical DB (DailyMed v2 OR ClinPGx OR openFDA FAERS generic_name >= 1)
       -> 50 INCB substances (17 Yellow / 33 Green).
- Re-verifies every surviving INCB row directly against data/raw/incb_pubchem_crosswalk.xlsx
  (IDS code, Schedule, CAS, PDF page, CID, InChIKey, lookup-confidence grade).
- Queries PubChem PUG REST for the 14 clinical psychiatric co-medications.
- Writes data/processed/compound_registry.csv, excluded_incb_audit.csv, and incb_funnel_summary.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import EXP, PROC, QUERY_DATE, RAW, REPORT, banner, fetch, save_df  # noqa: E402

XLSX = RAW / "incb_pubchem_crosswalk.xlsx"
FUNNEL_CSV = EXP / "incb_full_funnel_audit.csv"

CORE5 = ["METHADONE", "FENTANYL", "MIDAZOLAM", "LORAZEPAM", "MDMA"]

# Canonical INN override for multi-word INCB workbook phrasing (PD 010 = Dronabinol, CAS 1972-08-3)
INN_CANONICAL = {
    "PD 010": "DRONABINOL",
    # Four entries whose INCB source strings carry a footnote marker, a
    # co-listed second name or a source-document misspelling; the canonical
    # INN/USAN is used downstream.
    "NL 007": "LEVORPHANOL",            # printed "LEVORPHANOL2" (footnote 2)
    "PP 024": "PHENAZEPAM",             # printed "phenazepam, fenazepam"
    "PG 002": "SODIUM OXYBATE",         # printed "gamma-HYDROXYBUTIRIC ACID"
}

# Optional curated pharmacology / clinical-salt annotations (for display metadata only; NEVER used for selection)
KNOWN_META = {
    "NA 014": ("High-potency fentanyl-class opioid (OPRM1 + CYP3A4)",
               "free base registered; clinical salt: hydrochloride (ChEMBL CHEMBL1200531 / PubChem CID 64761)"),
    "NL 007": ("Opioid analgesic (OPRM1/OPRK1 + NMDA)", "clinical salt: tartrate"),
    "PP 024": ("Benzodiazepine (GABRA)", "free base"),
    "PG 002": ("GHB / GABA-B and GHB-receptor agonist (CNS depressant)",
               "registered as the free acid; clinical product is the sodium salt (sodium oxybate)"),
    "NM 002": ("Opioid (OPRM1 + SERT/NET + hERG + CYP2B6/3A4)", "clinical salt: hydrochloride"),
    "NO 002": ("Opioid (OPRM1 + CYP3A4/CYP2D6)", "clinical salt: hydrochloride"),
    "NC 005": ("Opioid prodrug (CYP2D6 CPIC 1A)", "clinical salt: phosphate/sulfate"),
    "NM 009": ("Opioid (OPRM1 + UGT2B7 + ABCB1)", "clinical salt: sulfate/hydrochloride"),
    "NF 001": ("High-potency opioid (OPRM1 + CYP3A4 + SERT/HTR1A)", "clinical salt: citrate"),
    "NH 002": ("Opioid (OPRM1 + CYP2D6/CYP3A4)", "clinical salt: bitartrate"),
    "NH 004": ("Active opioid (UGT2B7, non-CYP comparator)", "clinical salt: hydrochloride"),
    "NP 001": ("Opioid + SERT/NET inhibitor (serotonin/seizure risk)", "clinical salt: hydrochloride (meperidine)"),
    "NC 004": ("Triple monoamine reuptake inhibitor (DAT/SERT/NET)", "free base registered; clinical salt: hydrochloride"),
    "NO 003": ("Active opioid (UGT2B7 comparator)", "clinical salt: hydrochloride"),
    "ND 016": ("Opioid antidiarrheal (OPRM1)", "clinical salt: hydrochloride (co-formulated with atropine)"),
    "NE 007": ("High-potency opioid agonist (OPRM1)", "clinical salt: hydrochloride"),
    "NS 001": ("High-potency fentanyl-class opioid (OPRM1 + CYP3A4)", "clinical salt: citrate"),
    "ND 004": ("Opioid analgesic (propoxyphene; OPRM1 + CYP3A4/hERG)", "clinical salt: napsylate/hydrochloride"),
    "NE 005": ("Opioid prodrug (OPRM1 + CYP2D6)", "clinical salt: hydrochloride"),
    "PA 004": ("Benzodiazepine (GABRA + CYP3A4)", "free base"),
    "PD 006": ("Benzodiazepine (GABRA + CYP2C19/CYP3A4)", "free base"),
    "PM 016": ("Benzodiazepine (GABRA + CYP3A4 probe)", "clinical salt: hydrochloride/maleate"),
    "PL 004": ("Benzodiazepine (GABRA + UGT only, non-CYP comparator)", "free base"),
    "PC 005": ("Benzodiazepine (GABRA + CYP3A4)", "free base"),
    "PZ 002": ("Z-drug (GABRA1-selective + CYP3A4)", "clinical salt: tartrate"),
    "PB 006": ("Partial OPRM1 agonist (CYP3A4/UGT1A1, ceiling comparator)", "clinical salt: hydrochloride"),
    "PA 003": ("Stimulant (DAT/NET/VMAT2 + CYP2D6)", "clinical salt: sulfate"),
    "PD 002": ("Enantiopure stimulant (DAT/NET + CYP2D6)", "clinical salt: sulfate"),
    "PM 005": ("Neurotoxic stimulant (DAT/NET/SERT/VMAT2 + CYP2D6 + GEO rich)", "clinical salt: hydrochloride"),
    "PM 007": ("ADHD stimulant (DAT/NET + CES1, non-CYP2D6 comparator)", "clinical salt: hydrochloride"),
    "PM 011": ("Entactogen (SERT/DAT/HTR2A + CYP2D6 mechanism-based inhibitor)", "free base; INCB lists no CAS -> name-grade lookup"),
    "PD 010": ("Cannabinoid receptor agonist (CNR1; delta-9-THC)", "INCB entry: delta-9-tetrahydrocannabinol and its stereochemical variants; CAS 1972-08-3"),
    "PL 007": ("Stimulant enantiomer (levmetamfetamine)", "free base / clinical nasal decongestant"),
    "PM 015": ("Racemic stimulant (metamfetamine racemate)", "free base / racemate"),
    "PS 001": ("Barbiturate (GABRA + CYP inducer)", "clinical salt: sodium"),
    "PP 014": ("Mixed opioid agonist-antagonist (OPRK1/OPRM1)", "clinical salt: hydrochloride/lactate"),
    "PA 001": ("Cathinone-class stimulant (amfepramone / diethylpropion)", "clinical salt: hydrochloride"),
    "PB 002": ("Sympathomimetic stimulant (benzfetamine / benzphetamine)", "clinical salt: hydrochloride"),
    "PC 018": ("Carbamate sedative / muscle relaxant (CYP2C19 -> meprobamate)", "free base"),
    "PC 003": ("Benzodiazepine (GABRA + CYP3A4)", "clinical salt: hydrochloride"),
    "PC 004": ("1,5-Benzodiazepine (GABRA + CYP2C19/CYP3A4)", "free base"),
    "PE 003": ("Triazolobenzodiazepine (GABRA + CYP3A4)", "free base"),
    "PF 003": ("Benzodiazepine (GABRA + CYP3A4)", "clinical salt: dihydrochloride"),
    "PM 003": ("Carbamate anxiolytic (GABRA)", "free base"),
    "PM 008": ("Barbiturate (GABRA + CYP2C19)", "free base"),
    "PO 001": ("Benzodiazepine (GABRA + UGT glucuronidation)", "free base"),
    "PP 008": ("Barbiturate (GABRA + CYP2C19/CYP3A4 inducer)", "free base / sodium salt"),
    "PP 009": ("Sympathomimetic stimulant (DAT/NET)", "clinical salt: hydrochloride"),
    "PT 003": ("Benzodiazepine (GABRA + UGT glucuronidation)", "free base"),
    "PT 005": ("Triazolobenzodiazepine (GABRA + CYP3A4)", "free base"),
}

PSYCH = [
    ("Paroxetine", "SSRI", "CYP2D6 strong inhibitor"),
    ("Fluoxetine", "SSRI", "CYP2D6 strong inhibitor"),
    ("Sertraline", "SSRI", "CYP2D6 weak-moderate inhibitor"),
    ("Citalopram", "SSRI", "QT; minimal CYP inhibition"),
    ("Escitalopram", "SSRI", "QT; minimal CYP inhibition"),
    ("Venlafaxine", "SNRI", "CYP2D6 substrate"),
    ("Duloxetine", "SNRI", "CYP2D6 moderate inhibitor"),
    ("Bupropion", "NDRI", "CYP2D6 strong inhibitor; seizure risk"),
    ("Amitriptyline", "TCA", "CYP2D6/2C19 substrate"),
    ("Fluvoxamine", "SSRI", "CYP1A2/2C19 strong inhibitor"),
    ("Haloperidol", "Antipsychotic", "DRD2; CYP2D6 substrate/inhibitor"),
    ("Quetiapine", "Antipsychotic", "CYP3A4 substrate; sedation"),
    ("Clozapine", "Antipsychotic", "CYP1A2 substrate; seizure/agranulocytosis"),
    ("Risperidone", "Antipsychotic", "CYP2D6 substrate"),
]

# ---- mandatory exclusion / trap audit ----
EXCLUSIONS = [
    ("PM 017", "Green", "4-METHYLAMINOREX", "provisional CID 92196", "EXCLUDED",
     "cis stereochemistry not confirmed in INCB entry; 1:1 structural mapping unsafe"),
    ("PT 002", "Green", "TETRAHYDROCANNABINOL", "provisional CID 16078", "EXCLUDED",
     "entry covers multiple isomers; no unique structure"),
    ("NC 001", "Yellow", "CANNABIS / CANNABIS RESIN (NC 001, NC 008)", "n/a", "EXCLUDED",
     "plant material / mixture, not a single chemical entity"),
    ("NC 003", "Yellow", "COCA LEAF", "n/a", "EXCLUDED", "plant material / mixture"),
    ("NO 001", "Yellow", "OPIUM", "n/a", "EXCLUDED", "plant-derived mixture"),
    ("NC 020", "Yellow", "CONCENTRATE OF POPPY STRAW", "n/a", "EXCLUDED", "process mixture"),
    ("NC 020-NC 065", "Yellow", "CPS statistical codes", "n/a", "EXCLUDED",
     "INCB statistical reporting codes, not chemical entities"),
    ("NX 010-NX 040", "Yellow", "NX statistical codes", "n/a", "EXCLUDED",
     "INCB statistical reporting codes, not chemical entities"),
    ("abbrev", "Green", "DMA", "CID 62787", "NAME-TRAP",
     "abbreviation; resolve by full chemical name only (2,5-dimethoxyamfetamine)"),
    ("abbrev", "Green", "DOC", "CID 542036", "NAME-TRAP",
     "abbreviation; resolve by full chemical name only"),
    ("abbrev", "Green", "PMA", "CID 31721", "NAME-TRAP",
     "abbreviation; resolve by full chemical name only (p-methoxyamfetamine)"),
    ("PC 016", "Green", "CLONAZOLAM", "CAS typo", "TYPO-CORRECTED",
     "INCB PDF prints CAS 33887-0-4; correct CAS is 33887-02-4"),
    ("CTD-trap", "n/a", "Duloxetine", "MeSH D000068736", "QUERY-RULE",
     "CTD stores salt names (Duloxetine Hydrochloride); query by MeSH/CAS, never raw name"),
    ("PubMed-trap", "n/a", "clinical trial counting", "n/a", "QUERY-RULE",
     "inspect abstracts; exclude in-silico simulations mis-indexed as RCTs"),
]


def load_incb():
    xl = pd.ExcelFile(XLSX)
    y = xl.parse("Yellow List (마약)")
    g = xl.parse("Green List (향정신)")
    y["list"] = "Yellow"
    g["list"] = "Green"
    df = pd.concat([y, g], ignore_index=True)
    df["IDS 코드"] = df["IDS 코드"].astype(str).str.strip()
    return df


def select_from_funnel():
    """Apply objective Stage-0 Option 2 (openfda.generic_name) cutoff to incb_full_funnel_audit.csv."""
    f = pd.read_csv(FUNNEL_CSV, encoding="utf-8-sig")
    mech = (
        f["db03_chembl_human_lt10uM"].fillna(0).astype(int)
        + f["db04_pubchem_bioassay_human_active"].fillna(0).astype(int)
        + f["db05_bindingdb"].fillna(0).astype(int)
    ) >= 1
    clin = (
        f["db09_dailymed_v2"].fillna(0).astype(int)
        + f["db08_clinpgx"].fillna(0).astype(int)
        + f["db10_openfda_faers_generic"].fillna(0).astype(int)
    ) >= 1
    single_cid = f["db02_pubchem_single_cid"].fillna(0).astype(int) == 1
    passed_mask = single_cid & mech & clin
    assert (passed_mask.astype(int) == f["pass_option2_generic_only"].astype(int)).all(), (
        "Calculated Option-2 generic_name cutoff disagrees with pass_option2_generic_only column"
    )

    passed = f[passed_mask].copy()
    summary = {
        "source_csv": "experiment/incb_full_funnel_audit.csv",
        "cutoff_rule": (
            "Option 2 (openfda.generic_name): PubChem single CID (excluding mixtures, "
            "statistical codes and structural ambiguities) AND mechanistic DB "
            "(ChEMBL human <10 uM OR PubChem BioAssay human Active OR BindingDB >= 1) "
            "AND clinical DB (DailyMed v2 OR ClinPGx OR openFDA FAERS generic_name >= 1)"
        ),
        "n_incb_unique_total": int(len(f)),
        "n_incb_unique_yellow": int((f["list"] == "Yellow").sum()),
        "n_incb_unique_green": int((f["list"] == "Green").sum()),
        "n_excluded_stage0": int((~single_cid).sum()),
        "n_excluded_breakdown": {
            "statistical_reporting_codes": int(
                f.loc[~single_cid, "exclusion_reason"].astype(str).str.contains("statistical_reporting_code").sum()
            ),
            "plant_and_process_mixtures": int(
                f.loc[~single_cid, "exclusion_reason"].astype(str).str.contains("mixture").sum()
            ),
            "structural_ambiguity": int(
                f.loc[~single_cid, "exclusion_reason"].astype(str).str.contains("structural_ambiguity").sum()
            ),
        },
        "n_pubchem_single_cid_total": int(single_cid.sum()),
        "n_pubchem_single_cid_yellow": int((single_cid & (f["list"] == "Yellow")).sum()),
        "n_pubchem_single_cid_green": int((single_cid & (f["list"] == "Green")).sum()),
        "n_mech_only_pass": int((single_cid & mech).sum()),
        "n_clin_only_pass": int((single_cid & clin).sum()),
        "n_incb_survived_total": int(len(passed)),
        "n_incb_survived_yellow": int((passed["list"] == "Yellow").sum()),
        "n_incb_survived_green": int((passed["list"] == "Green").sum()),
        "n_psychiatric_comeds": len(PSYCH),
        "n_total_pool": int(len(passed)) + len(PSYCH),
        "n_pairs_yellow_x_green": int((passed["list"] == "Yellow").sum()) * int((passed["list"] == "Green").sum()),
        "n_pairs_incb_x_psych": int(len(passed)) * len(PSYCH),
        "n_candidate_pairs": (
            int((passed["list"] == "Yellow").sum()) * int((passed["list"] == "Green").sum())
            + int(len(passed)) * len(PSYCH)
        ),
        "query_date": QUERY_DATE,
    }
    return passed, summary


def verify_from_funnel(wb: pd.DataFrame, passed: pd.DataFrame):
    rows, problems = [], []
    # Sort Yellow first, then Green, preserving audit order within each list
    ordered = pd.concat([
        passed[passed["list"] == "Yellow"],
        passed[passed["list"] == "Green"],
    ], ignore_index=True)

    for fr in ordered.itertuples():
        ids = str(fr.ids_code).strip()
        listname = str(fr.list).strip()
        sub = wb[(wb["IDS 코드"] == ids) & (wb["list"] == listname)]
        if sub.empty:
            problems.append((ids, fr.inn, "IDS code not found in Excel"))
            continue
        r = sub.iloc[0]
        raw_inn = str(r["약물명(일반명/INN)"]).strip().upper()
        inn = INN_CANONICAL.get(ids, raw_inn)
        cid = int(r["CID"]) if not pd.isna(r["CID"]) else -1
        if cid != int(fr.pubchem_cid):
            problems.append((ids, inn, f"CID mismatch: excel={cid} vs funnel={fr.pubchem_cid}"))
        axis, salt = KNOWN_META.get(
            ids,
            (f"INCB {listname} ({str(r['스케줄']).strip()}); Stage-0 objective cutoff",
             "free base / clinical salt form"),
        )
        rows.append({
            "pool_group": f"INCB {listname}",
            "ids_code": ids,
            "schedule": str(r["스케줄"]).strip(),
            "inn": inn,
            "query_name": str(fr.query_name).strip() if pd.notna(fr.query_name) else inn.lower(),
            "cas_incb": "" if pd.isna(r["CAS Number (INCB 기재)"]) else str(r["CAS Number (INCB 기재)"]).strip(),
            "pdf_page": int(r["원본 PDF 페이지"]) if not pd.isna(r["원본 PDF 페이지"]) else -1,
            "pubchem_cid": cid,
            "inchikey": "" if pd.isna(r["InChIKey"]) else str(r["InChIKey"]).strip(),
            "smiles": "" if pd.isna(r["SMILES (Isomeric)"]) else str(r["SMILES (Isomeric)"]).strip(),
            "formula": "" if pd.isna(r["분자식"]) else str(r["분자식"]).strip(),
            "mw": r["분자량"],
            "lookup_grade": str(r["조회 방법 (참고 등급)"]).strip(),
            "pharmacological_axis": axis,
            "salt_note": salt,
            "source": "incb_full_funnel_audit.csv (Stage-0 Option 2 generic_name) + incb_pubchem_crosswalk.xlsx",
            "query_date": QUERY_DATE,
        })
    return rows, problems


def pubchem_psych():
    rows = []
    for name, cls, note in PSYCH:
        url = ("https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/name/"
               f"{name}/property/InChIKey,CanonicalSMILES,MolecularFormula,"
               "MolecularWeight,IUPACName/JSON")
        js, st = fetch(url, cache_name=f"pubchem_name_{name.lower()}")
        cid, ik, smi, form, mw = -1, "", "", "", None
        if js and "PropertyTable" in js:
            p = js["PropertyTable"]["Properties"][0]
            cid = int(p.get("CID", -1))
            ik = p.get("InChIKey", "")
            smi = p.get("CanonicalSMILES", p.get("SMILES", ""))
            form = p.get("MolecularFormula", "")
            mw = p.get("MolecularWeight")
        rows.append({
            "pool_group": "Clinical psychiatric co-medication",
            "ids_code": "", "schedule": "Non-scheduled (Rx)",
            "inn": name.upper(), "query_name": name.lower(),
            "cas_incb": "", "pdf_page": -1,
            "pubchem_cid": cid, "inchikey": ik, "smiles": smi,
            "formula": form, "mw": mw,
            "lookup_grade": f"PubChem PUG REST name lookup ({st})",
            "pharmacological_axis": f"{cls}; {note}",
            "salt_note": "free base queried; clinical products are salts",
            "source": "PubChem PUG REST /compound/name/{name}/property",
            "query_date": QUERY_DATE,
        })
    return rows


def main():
    banner("Phase 0 | Objective Stage-0 Funnel Compound Registry (50 INCB + 14 Psych = 64)")
    PROC.mkdir(parents=True, exist_ok=True)
    REPORT.mkdir(parents=True, exist_ok=True)

    incb = load_incb()
    print(f"INCB workbook rows: Yellow+Green = {len(incb)}")

    passed, summary = select_from_funnel()
    print(
        f"Stage-0 funnel: {summary['n_incb_unique_total']} unique "
        f"(Y{summary['n_incb_unique_yellow']}/G{summary['n_incb_unique_green']}) "
        f"-> -{summary['n_excluded_stage0']} excluded "
        f"-> {summary['n_pubchem_single_cid_total']} single CID "
        f"(Y{summary['n_pubchem_single_cid_yellow']}/G{summary['n_pubchem_single_cid_green']}) "
        f"-> {summary['n_incb_survived_total']} survived "
        f"(Y{summary['n_incb_survived_yellow']}/G{summary['n_incb_survived_green']})"
    )

    incb_rows, problems = verify_from_funnel(incb, passed)
    prows = pubchem_psych()
    reg = pd.DataFrame(incb_rows + prows)

    print(f"verification problems: {len(problems)}")
    for p in problems:
        print("  !", p)
    assert len(problems) == 0, f"Verification problems found: {problems}"

    # Verify all 5 core substances are retained
    present_core5 = [c for c in CORE5 if c in set(reg["inn"])]
    print(f"Core-5 check: {len(present_core5)}/5 -> {present_core5}")
    assert len(present_core5) == 5, f"Missing core substances: {set(CORE5) - set(present_core5)}"
    summary["core5_present"] = present_core5
    summary["core5_count"] = len(present_core5)

    (PROC / "incb_funnel_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    save_df(reg, "compound_registry.csv",
            db="PubChem (PUG REST) + INCB Yellow/Green List",
            url="https://pubchem.ncbi.nlm.nih.gov/rest/pug/",
            version="INCB Yellow 65th / Green 36th; Stage-0 Option 2 generic_name; PubChem live",
            filter_rule=(
                f"{summary['n_incb_unique_total']} unique INCB -> "
                f"{summary['n_pubchem_single_cid_total']} single CID -> "
                f"{summary['n_incb_survived_total']} INCB "
                f"(Y{summary['n_incb_survived_yellow']}/G{summary['n_incb_survived_green']}) "
                f"passing mech>=1 & clin(generic_name)>=1, re-verified against Excel "
                f"by IDS code; {len(PSYCH)} psychiatric co-meds resolved by PubChem "
                "name lookup"),
            note=f"{len(problems)} mismatches; core5={len(present_core5)}/5")

    aud = pd.DataFrame(EXCLUSIONS, columns=[
        "ids_code", "list", "entry", "provisional_identifier",
        "decision", "reason"])
    aud["query_date"] = QUERY_DATE
    save_df(aud, "excluded_incb_audit.csv",
            db="INCB exclusion & identity audit",
            url="local workbook + INCB PDFs",
            version="Yellow 65th / Green 36th",
            filter_rule="35 Stage-0 exclusions (28 statistical codes, 5 mixtures, 2 structural ambiguities) "
                        "+ 6 name-trap/CAS-typo/query-rule audit records")

    counts = reg.groupby("pool_group").size().to_dict()
    ny = int((reg.pool_group == "INCB Yellow").sum())
    ng = int((reg.pool_group == "INCB Green").sum())
    np_ = int((reg.pool_group == "Clinical psychiatric co-medication").sum())
    total_pairs = ny * ng + (ny + ng) * np_
    print(f"pool composition: {counts} | total pairs = {ny}*{ng} + {ny+ng}*{np_} = {total_pairs}")
    assert len(reg) == 64, f"expected 64 compounds, got {len(reg)}"
    assert ny == 17 and ng == 33 and np_ == 14, f"unexpected split: Y={ny}, G={ng}, P={np_}"
    assert total_pairs == 1261, f"expected 1261 pairs, got {total_pairs}"
    print("OK: 64-compound (50 INCB + 14 psychiatric), 1,261-pair screening pool locked.")


if __name__ == "__main__":
    main()
