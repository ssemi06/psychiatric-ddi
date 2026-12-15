"""Stage 7: METHADONE + ESCITALOPRAM as the symmetric low-burden contrast of
the METHADONE track (the counterpart of FENTANYL + LORAZEPAM in the FENTANYL
track).

Reads the frozen 1,261-pair score table, the Tier-2 edge table and the ClinPGx
annotations already on disk, and runs one new openFDA FAERS query block for
METHADONE + ESCITALOPRAM under exactly the conditions used for
METHADONE + FLUOXETINE in 04_pgx_psych_faers_audit.py (serotonin syndrome as
the primary event, `rash` as the negative control, all-reports and
SSRI-class-restricted universes, ROR + Noren 2008 Omega/Omega025). The
METHADONE + FLUOXETINE block is re-queried in the same session as a drift
check against the shipped faers_stress_tests.csv.

Writes key A4 into experiment/sensitivity_and_audit_analyses.json and locks the adopted
numbers into experiment/verified_facts.json under
robustness.methadone_escitalopram_contrast. Within-cohort database
comparison only; nothing here is prescribing guidance.
"""
from __future__ import annotations

import importlib.util
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import EXP, PROC, QUERY_DATE  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "pgx04", HERE / "04_pgx_psych_faers_audit.py")
pgx04 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pgx04)

SSRI_CLASS = ('patient.drug.openfda.pharm_class_epc:'
              '"Serotonin Reuptake Inhibitor"')
PAIRS = {"FLUOXETINE": "reference", "ESCITALOPRAM": "contrast",
         "SERTRALINE": "within-class substitution (scores only)"}
AXES = ["S_PK", "S_PD_AOP", "S_TX", "S_ClinPGx", "S_conv"]
EDGE_RE = re.compile(r"(?P<perp>[A-Z0-9]+)-\|(?P<gene>[A-Z0-9]+)->(?P<victim>[A-Z0-9]+)"
                     r"\(p=(?P<p>[0-9.]+)\)")


def pair_row(df, a, b):
    m = (df.drug_a == a) & (df.drug_b == b)
    if not m.any():
        m = (df.drug_a == b) & (df.drug_b == a)
    return df[m].iloc[0]


def parse_edges(detail):
    if not isinstance(detail, str):
        return []
    out = []
    for m in EDGE_RE.finditer(detail):
        g = m["gene"]
        out.append({"inhibitor": m["perp"], "enzyme_or_transporter": g,
                    "victim": m["victim"], "pIC50_like": float(m["p"]),
                    "kind": "CYP" if g.startswith("CYP") else "transporter"})
    return out


def scores(df, partner):
    r = pair_row(df, "METHADONE", partner)
    edges = parse_edges(r.pk_detail)
    return {
        "pair": f"METHADONE + {partner}",
        "role": PAIRS[partner],
        "rank": int(r["rank"]),
        **{a: round(float(r[a]), 3) for a in AXES},
        "interaction_class": r.interaction_class,
        "shared_pd_targets": r.shared_pd_targets,
        "shared_pgx_gene_list": r.shared_pgx_gene_list,
        "n_pk_edges": len(edges),
        "n_cyp_inhibition_edges": sum(e["kind"] == "CYP" for e in edges),
        "cyp_edges_into_methadone": [
            f"{e['inhibitor']} -| {e['enzyme_or_transporter']} (p={e['pIC50_like']})"
            for e in edges if e["kind"] == "CYP" and e["victim"] == "METHADONE"],
        "pk_edges": edges,
    }


def inhibitor_map_from_edges(edges):
    """Identical construction to 04_pgx_psych_faers_audit.main()."""
    imap = defaultdict(dict)
    pk = ["CYP2D6", "CYP3A4", "CYP3A5", "CYP2B6", "CYP2C19", "CYP2C9",
          "CYP1A2", "UGT2B7", "UGT1A1", "ABCB1", "CES1", "SLC22A1"]
    e = edges[edges.gene_symbol.isin(pk) & edges.passes_10uM]
    for r in e.itertuples():
        if r.inn and r.value_nM == r.value_nM and r.value_nM > 0:
            p = 9 - math.log10(r.value_nM)
            if p > imap[r.inn].get(r.gene_symbol, -9):
                imap[r.inn][r.gene_symbol] = round(p, 2)
    return imap


def clinpgx(pgx, imap, partner):
    pair = {"drug_a": "METHADONE", "drug_b": partner}
    mat, _ = pgx04.clinpgx_matrix(pgx, {"focus_pair_1": pair,
                                        "focus_pair_2": pair}, imap)
    mat = mat[mat.pair_key == "focus_pair_1"]
    conv = mat[mat.phenoconversion]
    return {
        "pharmacogenes_annotated": sorted(mat.pharmacogene.unique().tolist()),
        "n_unique_pharmacogenes": int(mat.pharmacogene.nunique()),
        "n_phenoconversion_cells": int(len(conv)),
        "phenoconversion_cells": [
            f"{r.drug} {r.pharmacogene} {r.genetic_phenotype}->"
            f"{r.functional_phenotype_after_co_exposure}"
            for r in conv.itertuples()],
        "phenoconverted_genes": sorted(conv.pharmacogene.unique().tolist()),
        "best_evidence_level_by_gene": {
            g: str(s.clinpgx_best_evidence_level.iloc[0])
            for g, s in mat.groupby("pharmacogene")},
    }


def faers_block(partner, n_all):
    rows = pgx04.faers_pair_rows(
        f"methadone_{partner.lower()}",
        {"drug_a": "METHADONE", "drug_b": partner},
        "serotonin syndrome", SSRI_CLASS, n_all)
    keep = ["pair", "adverse_event", "is_negative_control", "universe",
            "n111", "n11_tot", "n10_tot", "n01_tot", "n00_tot",
            "n101", "n011", "n001", "estimable", "ROR", "ROR_lo95", "ROR_hi95",
            "f11", "f10", "f01", "f00", "expected_E111", "omega", "omega_025",
            "omega_estimable", "omega_note", "signal_omega025_gt0",
            "neg_control_passes_omega025_le0", "query_date"]
    return [{k: r[k] for k in keep} for r in rows]


def cell(rows, ae, universe):
    return next(r for r in rows if r["adverse_event"] == ae
                and r["universe"] == universe)


def main():
    df = pd.read_csv(PROC / "pair_convergence_scores.csv", encoding="utf-8-sig")
    assert len(df) > 0
    edges = pd.read_csv(PROC / "chem_target_edges.csv")
    pgx = pd.read_csv(PROC / "clinpgx_annotations.csv")
    imap = inhibitor_map_from_edges(edges)

    sc = {p: scores(df, p) for p in PAIRS}
    pg = {p: clinpgx(pgx, imap, p) for p in ("FLUOXETINE", "ESCITALOPRAM")}

    n_all = pgx04.faers_count("_exists_:patient")
    fz = {p: faers_block(p, n_all) for p in ("FLUOXETINE", "ESCITALOPRAM")}

    # drift check of the re-queried FLUOXETINE block against the shipped CSV
    shipped = pd.read_csv(PROC / "faers_stress_tests.csv", encoding="utf-8-sig")
    shipped = shipped[shipped.pair == "METHADONE + FLUOXETINE"]
    drift = []
    for r in shipped.itertuples():
        new = cell(fz["FLUOXETINE"], r.adverse_event, r.universe)
        drift.append({"adverse_event": r.adverse_event, "universe": r.universe,
                      "shipped_n111": int(r.n111), "requery_n111": new["n111"],
                      "shipped_n11_tot": int(r.n11_tot),
                      "requery_n11_tot": new["n11_tot"],
                      "shipped_omega_025": r.omega_025,
                      "requery_omega_025": new["omega_025"]})

    flx, esc = sc["FLUOXETINE"], sc["ESCITALOPRAM"]
    ss_all = cell(fz["ESCITALOPRAM"], "serotonin syndrome", "all reports")
    ss_cls = cell(fz["ESCITALOPRAM"], "serotonin syndrome", "class-restricted")
    rs_all = cell(fz["ESCITALOPRAM"], "rash", "all reports")
    rs_cls = cell(fz["ESCITALOPRAM"], "rash", "class-restricted")
    f_ss_all = cell(fz["FLUOXETINE"], "serotonin syndrome", "all reports")
    f_ss_cls = cell(fz["FLUOXETINE"], "serotonin syndrome", "class-restricted")

    def sparse(r):
        return r["n111"] < 3

    a4 = {
        "design": ("METHADONE + ESCITALOPRAM, the only METHADONE partner below "
                   "FLUOXETINE on S_PK, S_PD_AOP and S_ClinPGx at once (A3), "
                   "profiled as the METHADONE-track contrast symmetric to "
                   "FENTANYL + LORAZEPAM; FAERS under the identical "
                   "METHADONE + FLUOXETINE conditions"),
        "query_date": QUERY_DATE,
        "scores": sc,
        "delta_fluoxetine_minus_escitalopram": {
            a: round(flx[a] - esc[a], 3) for a in AXES},
        "clinpgx": pg,
        "faers": fz,
        "faers_fluoxetine_requery_drift": drift,
        "faers_summary": {
            "ESCITALOPRAM_serotonin_all": {k: ss_all[k] for k in (
                "n111", "n11_tot", "ROR", "ROR_lo95", "ROR_hi95", "omega",
                "omega_025")},
            "ESCITALOPRAM_serotonin_class": {k: ss_cls[k] for k in (
                "n111", "n11_tot", "ROR", "ROR_lo95", "ROR_hi95", "omega",
                "omega_025")},
            "ESCITALOPRAM_rash_all": {k: rs_all[k] for k in (
                "n111", "n11_tot", "omega_025", "neg_control_passes_omega025_le0")},
            "ESCITALOPRAM_rash_class": {k: rs_cls[k] for k in (
                "n111", "n11_tot", "omega_025", "neg_control_passes_omega025_le0")},
            "FLUOXETINE_serotonin_all_requery": {k: f_ss_all[k] for k in (
                "n111", "n11_tot", "ROR", "omega_025")},
            "FLUOXETINE_serotonin_class_requery": {k: f_ss_cls[k] for k in (
                "n111", "n11_tot", "ROR", "omega_025")},
            "class_restricted_serotonin_sparse": sparse(ss_cls),
            "all_reports_serotonin_sparse": sparse(ss_all),
        },
    }

    ex_p = EXP / "sensitivity_and_audit_analyses.json"
    ex = json.loads(ex_p.read_text(encoding="utf-8"))
    ex["A4_methadone_escitalopram_contrast"] = a4
    ex_p.write_text(json.dumps(ex, indent=2, ensure_ascii=False), encoding="utf-8")

    # ---- lock into verified_facts.json ---------------------------------- #
    vf_p = EXP / "verified_facts.json"
    vf = json.loads(vf_p.read_text(encoding="utf-8"))

    def slim(s):
        return {k: s[k] for k in ("rank", "S_PK", "S_PD_AOP", "S_TX",
                                  "S_ClinPGx", "S_conv", "interaction_class",
                                  "shared_pgx_gene_list", "n_pk_edges",
                                  "n_cyp_inhibition_edges",
                                  "cyp_edges_into_methadone")}

    sig_word = ("an Omega025 above 0" if ss_cls["signal_omega025_gt0"]
                else "no Omega025 above 0")
    vf.setdefault("robustness", {})
    vf["robustness"]["methadone_escitalopram_contrast"] = {
        "source": (f"experiment/07_methadone_escitalopram_contrast.py; scores from "
                   f"the frozen {len(df)}-pair table, edges from chem_target_edges.csv, "
                   f"ClinPGx from clinpgx_annotations.csv, FAERS re-queried on "
                   + QUERY_DATE),
        "role": ("METHADONE-track low-burden contrast, symmetric to "
                 "FENTANYL + LORAZEPAM in the FENTANYL track"),
        "fluoxetine": slim(flx),
        "escitalopram": slim(esc),
        "sertraline": slim(sc["SERTRALINE"]),
        "delta_fluoxetine_minus_escitalopram": a4["delta_fluoxetine_minus_escitalopram"],
        "clinpgx_fluoxetine": {k: pg["FLUOXETINE"][k] for k in (
            "pharmacogenes_annotated", "n_phenoconversion_cells",
            "phenoconversion_cells", "phenoconverted_genes")},
        "clinpgx_escitalopram": {k: pg["ESCITALOPRAM"][k] for k in (
            "pharmacogenes_annotated", "n_phenoconversion_cells",
            "phenoconversion_cells", "phenoconverted_genes")},
        "faers_query_date": QUERY_DATE,
        "faers_escitalopram": a4["faers_summary"],
        "faers_escitalopram_rows": [
            {k: r[k] for k in ("adverse_event", "universe", "n111", "n11_tot",
                               "ROR", "ROR_lo95", "ROR_hi95", "omega",
                               "omega_025")}
            for r in fz["ESCITALOPRAM"]],
        "faers_fluoxetine_requery_drift": drift,
        "reading": (
            f"METHADONE + ESCITALOPRAM (rank {esc['rank']}, S_conv {esc['S_conv']}) "
            f"carries {esc['n_cyp_inhibition_edges']} CYP inhibition edge "
            f"({'; '.join(esc['cyp_edges_into_methadone'])}) against "
            f"{flx['n_cyp_inhibition_edges']} for FLUOXETINE, and "
            f"{pg['ESCITALOPRAM']['n_phenoconversion_cells']} ClinPGx "
            f"phenoconversion cells against "
            f"{pg['FLUOXETINE']['n_phenoconversion_cells']}; in FAERS the "
            f"class-restricted serotonin-syndrome cell holds "
            f"{ss_cls['n111']} co-exposed reports with {sig_word}. It is a "
            "relatively lower-burden contrast inside the cohort, not a "
            "recommended substitution and not evidence of safety"),
    }
    vf_p.write_text(json.dumps(vf, indent=2, ensure_ascii=False), encoding="utf-8")

    for p, s in sc.items():
        print(f"{s['pair']:28s} rank {s['rank']:3d} PK {s['S_PK']} PD {s['S_PD_AOP']} "
              f"TX {s['S_TX']} PGx {s['S_ClinPGx']} conv {s['S_conv']} | "
              f"CYP edges {s['n_cyp_inhibition_edges']} {s['cyp_edges_into_methadone']}")
    for p, g in pg.items():
        print(f"ClinPGx {p}: genes {g['pharmacogenes_annotated']} | "
              f"phenoconv {g['n_phenoconversion_cells']} {g['phenoconversion_cells']}")
    for p, rows in fz.items():
        for r in rows:
            print(f"FAERS {p:12s} {r['adverse_event']:18s} {r['universe']:16s} "
                  f"n111={r['n111']:5d} n11={r['n11_tot']:6d} ROR={r['ROR']} "
                  f"[{r['ROR_lo95']},{r['ROR_hi95']}] Om={r['omega']} "
                  f"Om025={r['omega_025']}")
    for d in drift:
        print("drift", d)


if __name__ == "__main__":
    main()
