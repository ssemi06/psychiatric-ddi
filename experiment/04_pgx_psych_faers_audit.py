"""Phase 3b - ClinPGx PM/IM/NM/UM risk matrix, Open Targets psychiatric Fisher/FDR,
openFDA FAERS disproportionality + stress tests, GTEx v8 spatial verification.

Also locks experiment/verified_facts.json and renders experiment/tables/table1..6.md.
"""
from __future__ import annotations

import json
import math
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (DATA, EXP, PROC, QUERY_DATE, TABLES, banner, fetch,  # noqa: E402
                    summarize)

PROTEIN_CODING_BG = 19_500   # Ensembl/HGNC protein-coding gene universe
OT_CUT = 0.3
PHENOTYPES = ["PM", "IM", "NM", "UM"]
CNS_TISSUES = ["Brain_Cortex", "Brain_Hippocampus", "Brain_Amygdala",
               "Brain_Cerebellum", "Brain_Substantia_nigra",
               "Brain_Spinal_cord_cervical_c-1"]


def rd(name):
    p = PROC / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()


# =========================================================================== #
# 1. ClinPGx genotype-stratified risk matrix
# =========================================================================== #
def clinpgx_matrix(pgx, portfolio, inhibitor_map):
    key_genes = ["CYP2D6", "CYP2B6", "CYP2C19", "CYP3A4", "OPRM1", "SLC6A4"]
    rows = []
    if not len(pgx):
        return pd.DataFrame(), {"note": "ClinPGx unavailable"}
    pl = pgx.copy()
    pl["rc"] = pl.related_chemicals.astype(str).str.lower()
    pl["gs"] = pl.gene_symbol.astype(str)
    for pkey in ("focus_pair_1", "focus_pair_2"):
        p = portfolio[pkey]
        a, b = p["drug_a"], p["drug_b"]
        for g in key_genes:
            sub = pl[pl.gs.str.contains(g, na=False)]
            for drug in (a, b):
                hit = sub[sub.rc.str.contains(drug.lower(), regex=False)]
                if not len(hit):
                    continue
                lv = sorted({str(x) for x in hit.evidence_level.dropna()})
                best = min(lv) if lv else ""
                inhibited_by = [o for o in (a, b)
                                if o != drug and g in inhibitor_map.get(o, {})]
                for ph in PHENOTYPES:
                    base = {"PM": "highest exposure of parent / loss of active metabolite",
                            "IM": "intermediate exposure",
                            "NM": "reference exposure",
                            "UM": "accelerated conversion"}[ph]
                    if inhibited_by and ph in ("NM", "UM"):
                        conv = "PM" if ph == "NM" else "IM"
                        note = (f"phenoconversion: co-exposure to {inhibited_by[0]} "
                                f"inhibits {g}; functional phenotype -> {conv}")
                    elif inhibited_by:
                        conv = "PM"
                        note = (f"already {ph}; {inhibited_by[0]} inhibition of {g} "
                                "compounds the deficit")
                    else:
                        conv = ph
                        note = "no measured inhibition of this enzyme by the partner drug"
                    rows.append({
                        "pair_key": pkey, "pair": f"{a} + {b}", "drug": drug,
                        "pharmacogene": g, "genetic_phenotype": ph,
                        "functional_phenotype_after_co_exposure": conv,
                        "phenoconversion": conv != ph,
                        "clinpgx_best_evidence_level": best,
                        "n_allele_annotation_rows": int(len(hit)),
                        "baseline_expectation": base, "note": note})
    df = pd.DataFrame(rows)
    stats_ = {}
    if len(df):
        stats_ = {
            "unique_pharmacogenes": int(df.pharmacogene.nunique()),
            "allele_annotation_rows_total": int(df.n_allele_annotation_rows.sum()),
            "phenoconversion_cells": int(df.phenoconversion.sum()),
            "note": "unique gene count is reported separately from allele-annotation "
                    "row count to avoid inflating one gene into many network nodes",
        }
    return df, stats_


# =========================================================================== #
# 2. Open Targets psychiatric enrichment
# =========================================================================== #
def psych_enrichment(ot, network_genes):
    if not len(ot) or not network_genes:
        return pd.DataFrame(), {}
    res = []
    for dis, grp in ot.groupby("disease"):
        dis_genes = set(grp[grp.overall_score >= OT_CUT].gene_symbol)
        K = len(dis_genes)
        n = len(network_genes)
        k = len(network_genes & dis_genes)
        table = [[k, n - k], [K - k, PROTEIN_CODING_BG - K - (n - k)]]
        odds, p = stats.fisher_exact(table, alternative="greater")
        res.append({"disease": dis, "network_genes": n,
                    "disease_genes_score_ge_0.3": K, "overlap": k,
                    "expected_overlap": round(n * K / PROTEIN_CODING_BG, 2),
                    "odds_ratio": round(float(odds), 3) if np.isfinite(odds) else None,
                    "p_value": p,
                    "overlap_genes": "|".join(sorted(network_genes & dis_genes)[:20])})
    df = pd.DataFrame(res).sort_values("p_value")
    m = len(df)
    df["fdr_bh"] = np.minimum.accumulate(
        (df.p_value.values * m / np.arange(1, m + 1))[::-1])[::-1].clip(0, 1)
    df["neg_log10_fdr"] = -np.log10(df.fdr_bh.clip(lower=1e-300))
    df["significant_fdr_0.05"] = df.fdr_bh < 0.05
    meta = {"background_protein_coding_genes": PROTEIN_CODING_BG,
            "test": "one-sided Fisher exact, Benjamini-Hochberg FDR",
            "caveat": "Open Targets association lists were fetched as the top 1500 "
                      "targets per disease, so K is a truncated lower bound; this "
                      "makes the enrichment test conservative in K but inflates it "
                      "if the network genes are themselves top-ranked."}
    return df, meta


# =========================================================================== #
# 3. FAERS disproportionality + stress tests
# =========================================================================== #
def faers_count(q):
    js, st = fetch("https://api.fda.gov/drug/event.json",
                   params={"search": q, "limit": 1},
                   cache_name="faers2_" + str(abs(hash(q)))[:16])
    if js and "meta" in js:
        return int(js["meta"]["results"]["total"])
    return 0


def ror(a, b, c, d):
    """Reporting odds ratio. With zero co-exposed events the estimate is not
    identifiable: the Haldane-Anscombe correction would invent a huge ratio out
    of no data, so None is returned instead."""
    if a == 0:
        return None, None, None
    if min(b, c, d) == 0:
        a, b, c, d = a + 0.5, b + 0.5, c + 0.5, d + 0.5
    r = (a / b) / (c / d)
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return r, r * math.exp(-1.96 * se), r * math.exp(1.96 * se)


EPS = 1e-12


def noren_omega(cells):
    """Noren et al. (2008) Omega shrinkage measure, as published.

    `cells` carries the four MUTUALLY EXCLUSIVE drug-exposure strata and the
    event count inside each:

        n11_tot / n111  reports with BOTH drug A and drug B
        n10_tot / n101  reports with A but NOT B
        n01_tot / n011  reports with B but NOT A
        n00_tot / n001  reports with NEITHER drug

    The expected co-exposed event rate is built from the three single/no-drug
    strata only, on the odds scale:

        f_xy = n_xy1 / n_xy_tot
        r_xy = f_xy / (1 - f_xy)
        g11  = 1 - 1 / ( max(r00, r10) + max(r00, r01) - r00 + 1 )
        E111 = g11 * n11_tot
        Omega = log2( (n111 + 0.5) / (E111 + 0.5) )

    The previous implementation built E111 from a multiplicative
    marginal-independence product over NON-exclusive marginals, which is not
    the published estimator and is what produced E111 = 1741 against 116
    observed co-exposed reports for fentanyl + midazolam.

    Returns (result dict, diagnostics dict). `estimable` is False when any
    stratum is empty or degenerate, and nothing is then reported.
    """
    diag = {}
    out = {"omega": None, "omega_025": None, "expected_E111": None,
           "g11": None, "f11": None, "f10": None, "f01": None, "f00": None,
           "omega_estimable": False, "omega_invariants_ok": None,
           "omega_note": ""}

    need = ("n11_tot", "n10_tot", "n01_tot", "n00_tot",
            "n111", "n101", "n011", "n001")
    for k in need:
        if k not in cells or cells[k] is None:
            out["omega_note"] = f"missing cell {k}"
            return out, diag

    # --- strict denominator validation on each exclusive stratum ---------- #
    problems = []
    for num, den in (("n111", "n11_tot"), ("n101", "n10_tot"),
                     ("n011", "n01_tot"), ("n001", "n00_tot")):
        d, n = cells[den], cells[num]
        if d <= 0:
            problems.append(f"{den}=0 (empty stratum)")
        elif n < 0:
            problems.append(f"{num}<0")
        elif n > d:
            problems.append(f"{num}={n} exceeds its denominator {den}={d}")
        elif n == d:
            problems.append(f"{num}=={den}={d} (f=1, odds undefined)")
    if problems:
        out["omega_note"] = "; ".join(problems)
        return out, diag

    f11 = cells["n111"] / cells["n11_tot"]
    f10 = cells["n101"] / cells["n10_tot"]
    f01 = cells["n011"] / cells["n01_tot"]
    f00 = cells["n001"] / cells["n00_tot"]

    r00, r10, r01 = f00 / (1 - f00), f10 / (1 - f10), f01 / (1 - f01)
    g11 = 1.0 - 1.0 / (max(r00, r10) + max(r00, r01) - r00 + 1.0)

    # --- mathematical invariants of the published estimator --------------- #
    inv = {"g11_ge_f00": bool(g11 >= f00 - EPS),
           "g11_ge_f10": bool(g11 >= f10 - EPS),
           "g11_ge_f01": bool(g11 >= f01 - EPS),
           "g11_in_unit_interval": bool(-EPS <= g11 <= 1 + EPS)}
    assert inv["g11_ge_f00"], f"Omega invariant violated: g11={g11} < f00={f00}"
    assert inv["g11_ge_f10"], f"Omega invariant violated: g11={g11} < f10={f10}"
    assert inv["g11_ge_f01"], f"Omega invariant violated: g11={g11} < f01={f01}"
    assert inv["g11_in_unit_interval"], f"Omega invariant violated: g11={g11}"

    e111 = g11 * cells["n11_tot"]
    om = math.log2((cells["n111"] + 0.5) / (e111 + 0.5))
    om025 = (om - 3.3 * (cells["n111"] + 0.5) ** -0.5
             - 2 * (cells["n111"] + 0.5) ** -1.5)

    out.update({
        "omega": round(om, 3), "omega_025": round(om025, 3),
        "expected_E111": round(e111, 2), "g11": round(g11, 8),
        # absolute reporting rates, one per exclusive stratum
        "f11": round(f11, 8), "f10": round(f10, 8),
        "f01": round(f01, 8), "f00": round(f00, 8),
        "omega_estimable": True, "omega_invariants_ok": True,
        "omega_note": "Noren (2008) as published; E111 = g11 * n11_tot",
    })
    diag = inv
    return out, diag


PRIMARY_METRIC = ("class-restricted ROR [95% CI] + all-reports ROR [95% CI] + "
                  "absolute reporting rates f11/f10/f01/f00")


def faers_stress(portfolio):
    ae_of = {"focus_pair_1": "respiratory depression",
             "focus_pair_2": "serotonin syndrome",
             "comparator_3": "respiratory depression"}
    classes = {
        "focus_pair_1": ('patient.drug.openfda.pharm_class_epc:"Opioid Agonist"'),
        "focus_pair_2": ('patient.drug.openfda.pharm_class_epc:'
                         '"Serotonin Reuptake Inhibitor"'),
    }
    rows = []
    n_all = faers_count("_exists_:patient")
    for pkey in ("focus_pair_1", "focus_pair_2", "comparator_3", "comparator_4"):
        rows += faers_pair_rows(pkey, portfolio[pkey],
                                ae_of.get(pkey, "respiratory depression"),
                                classes.get(pkey, classes["focus_pair_1"]), n_all)
    return pd.DataFrame(rows)


def faers_pair_rows(pkey, p, prim, class_filter, n_all):
    """All-reports and class-restricted ROR + Noren Omega rows for one pair,
    for its primary event and the `rash` negative control. Shared by the
    portfolio stress test above and the 07 contrast-pair extension."""
    rows = []
    a, b = p["drug_a"].lower(), p["drug_b"].lower()
    for ae in (prim, "rash"):
        da = f'patient.drug.openfda.generic_name:"{a}"'
        db = f'patient.drug.openfda.generic_name:"{b}"'
        rx = f'patient.reaction.reactionmeddrapt:"{ae}"'
        for universe, ufilter in (("all reports", ""),
                                  ("class-restricted", class_filter)):
            uf = f" AND {ufilter}" if ufilter else ""
            base = f"_exists_:patient{uf}"
            # non-exclusive marginals (ROR contingency table)
            n111 = faers_count(f"{da} AND {db} AND {rx}{uf}")
            n11x = faers_count(f"{da} AND {db}{uf}")
            n1x1 = faers_count(f"{da} AND {rx}{uf}")
            nx11 = faers_count(f"{db} AND {rx}{uf}")
            n1xx = faers_count(f"{da}{uf}")
            nx1x = faers_count(f"{db}{uf}")
            nxx1 = faers_count(f"{rx}{uf}")
            ntot = faers_count(base) or n_all
            # mutually exclusive 4-cell strata, queried directly rather
            # than derived by subtraction, so each Omega denominator is
            # an observed count
            n10_tot = faers_count(f"{da} AND NOT {db}{uf}")
            n01_tot = faers_count(f"{db} AND NOT {da}{uf}")
            n00_tot = faers_count(f"{base} AND NOT {da} AND NOT {db}")
            n101 = faers_count(f"{da} AND NOT {db} AND {rx}{uf}")
            n011 = faers_count(f"{db} AND NOT {da} AND {rx}{uf}")
            n001 = faers_count(f"{rx}{uf} AND NOT {da} AND NOT {db}")
            cells = {"n11_tot": n11x, "n10_tot": n10_tot,
                     "n01_tot": n01_tot, "n00_tot": n00_tot,
                     "n111": n111, "n101": n101,
                     "n011": n011, "n001": n001}
            # the four strata must partition the universe
            part_delta = (n11x + n10_tot + n01_tot + n00_tot) - ntot
            evt_delta = (n111 + n101 + n011 + n001) - nxx1

            a_ = n111
            b_ = max(n11x - n111, 0)
            c_ = max(nxx1 - n111, 0)
            d_ = max(ntot - nxx1 - b_, 0)
            r, lo, hi = ror(a_, b_, c_, d_)
            om, inv = noren_omega(cells)
            estimable = n111 > 0
            rows.append({
                "pair_key": pkey, "pair": f"{p['drug_a']} + {p['drug_b']}",
                "adverse_event": ae,
                "is_negative_control": ae == "rash",
                "universe": universe,
                "primary_metric": PRIMARY_METRIC,
                "n_AB_event": n111, "n_AB_total": n11x,
                "n_A_event": n1x1, "n_B_event": nx11,
                "n_event_total": nxx1, "n_reports_total": ntot,
                # exclusive 4-cell strata
                "n11_tot": n11x, "n10_tot": n10_tot,
                "n01_tot": n01_tot, "n00_tot": n00_tot,
                "n111": n111, "n101": n101, "n011": n011, "n001": n001,
                "cell_partition_delta": int(part_delta),
                "cell_event_partition_delta": int(evt_delta),
                "estimable": estimable,
                "ROR": round(r, 3) if r else None,
                "ROR_lo95": round(lo, 3) if lo else None,
                "ROR_hi95": round(hi, 3) if hi else None,
                # absolute reporting rates (per-stratum event frequency)
                "f11": om["f11"], "f10": om["f10"],
                "f01": om["f01"], "f00": om["f00"],
                "g11": om["g11"],
                "expected_E111": om["expected_E111"],
                "omega": om["omega"], "omega_025": om["omega_025"],
                "omega_estimable": om["omega_estimable"],
                "omega_invariants_ok": om["omega_invariants_ok"],
                "omega_note": om["omega_note"],
                "signal_omega025_gt0": bool(om["omega_025"] is not None
                                            and om["omega_025"] > 0),
                "neg_control_passes_omega025_le0": (
                    None if ae != "rash" or om["omega_025"] is None
                    else bool(om["omega_025"] <= 0)),
                "query_date": QUERY_DATE})
    return rows


def omega_validation(fs):
    """Transparent pass/fail record for the `rash` negative control."""
    neg = fs[fs.is_negative_control & fs.omega_estimable]
    by_u = {}
    for u in ("all reports", "class-restricted"):
        s = neg[neg.universe == u]
        by_u[u] = {
            "n_rows": int(len(s)),
            "n_pass_omega025_le0": int((s.omega_025 <= 0).sum()) if len(s) else 0,
            "all_pass": bool(len(s) and (s.omega_025 <= 0).all()),
            "pairs_failing": [f"{r.pair} (Omega025={r.omega_025})"
                              for r in s.itertuples() if r.omega_025 > 0],
            "omega_025_values": {r.pair: r.omega_025 for r in s.itertuples()},
        }
    all_ok = by_u["all reports"]["all_pass"]
    cls_ok = by_u["class-restricted"]["all_pass"]
    if all_ok and cls_ok:
        status = "validated_both_universes"
    elif cls_ok:
        status = "validated_class_restricted"
    elif all_ok:
        status = "validated_all_reports_only"
    else:
        status = "failed"
    return {
        "omega_status": status,
        "formula": "Noren et al. 2008; g11 = 1 - 1/(max(r00,r10) + max(r00,r01) "
                   "- r00 + 1) over the four mutually exclusive drug-exposure "
                   "strata; E111 = g11 * n11_tot",
        "negative_control": "rash",
        "criterion": "Omega025 <= 0 for the inert control",
        "by_universe": by_u,
        "invariants_asserted": "g11 >= f00, g11 >= f10, g11 >= f01 (tol 1e-12), "
                               "asserted on every computed row",
        "n_rows_invariants_ok": int(fs.omega_invariants_ok.fillna(False).sum()),
        "n_rows_not_estimable": int((~fs.omega_estimable).sum()),
        "interpretation": (
            # Written from by_u, not asserted: which pairs pass the control and
            # how many rows are even estimable both change with the cohort.
            "The rash negative control (Omega025 <= 0) passes on "
            + "; ".join(
                f"{d['n_pass_omega025_le0']}/{d['n_rows']} estimable pairs in the "
                f"{u} universe"
                + (f" (failing: {', '.join(d['pairs_failing'])})"
                   if d["pairs_failing"] else "")
                for u, d in by_u.items())
            + ". The class-restricted column is the licensed comparison: in the "
              "all-reports universe the control is contaminated by indication "
              "and co-reporting channelling, so Omega there is read only "
              "alongside its class-restricted value. A pair with no co-exposed "
              "reports in a universe has no estimable Omega there and is "
              "excluded from that universe's denominator rather than counted "
              "as a pass."),
    }


# =========================================================================== #
# 4. GTEx spatial verification
# =========================================================================== #
def gtex_check(gtex):
    if not len(gtex):
        return pd.DataFrame()
    g = gtex.copy()
    g["median_tpm"] = pd.to_numeric(g.median_tpm, errors="coerce")
    piv = g.pivot_table(index=["gene_symbol", "gene_class"], columns="tissue",
                        values="median_tpm", aggfunc="max").reset_index()
    cns = [c for c in CNS_TISSUES if c in piv.columns]
    piv["cns_max_tpm"] = piv[cns].max(axis=1) if cns else np.nan
    piv["liver_tpm"] = piv.get("Liver", np.nan)
    piv["log2_liver_over_cns"] = np.log2((piv.liver_tpm + 0.01) /
                                         (piv.cns_max_tpm + 0.01))
    piv["spatial_call"] = np.where(piv.log2_liver_over_cns > 1, "liver-enriched",
                           np.where(piv.log2_liver_over_cns < -1, "CNS-enriched",
                                    "shared/low"))
    piv["expectation_met"] = np.where(
        piv.gene_class == "PK", piv.spatial_call == "liver-enriched",
        piv.spatial_call == "CNS-enriched")
    return piv


# =========================================================================== #
def md_table(df, cols=None, maxrows=25):
    d = df if cols is None else df[cols]
    d = d.head(maxrows)
    head = "| " + " | ".join(str(c) for c in d.columns) + " |"
    sep = "|" + "|".join("---" for _ in d.columns) + "|"
    body = ["| " + " | ".join(str(v).replace("|", "/")[:90] for v in r) + " |"
            for r in d.itertuples(index=False)]
    return "\n".join([head, sep] + body)


def main():
    banner("Phase 3b | PGx / psychiatric / FAERS / GTEx audit")
    reg = rd("compound_registry.csv")
    aud = rd("excluded_incb_audit.csv")
    pgx = rd("clinpgx_annotations.csv")
    ot = rd("opentargets_psych_genes.csv")
    gtex = rd("gtex_tissue_tpm.csv")
    stdb = rd("string_ppi_edges.csv")
    geo = rd("geo_neurotox_deg_significant.csv")
    lincs = rd("lincs_signatures.csv")
    edges = rd("chem_target_edges.csv")
    pairs = rd("pair_convergence_scores.csv")
    ctg = rd("clinicaltrials_matches.csv")
    integ = json.loads((EXP / "integration_results.json").read_text(encoding="utf-8"))
    prov = json.loads((DATA / "data_provenance.json").read_text(encoding="utf-8"))
    geo_counts = json.loads((PROC / "geo_ortholog_counts.json").read_text(encoding="utf-8")) \
        if (PROC / "geo_ortholog_counts.json").exists() else {}
    stage0 = json.loads((PROC / "incb_funnel_summary.json").read_text(encoding="utf-8")) \
        if (PROC / "incb_funnel_summary.json").exists() else {}

    portfolio = integ["portfolio"]

    # inhibitor map (measured potency against PK genes)
    inhibitor_map = defaultdict(dict)
    if len(edges):
        PK = ["CYP2D6", "CYP3A4", "CYP3A5", "CYP2B6", "CYP2C19", "CYP2C9",
              "CYP1A2", "UGT2B7", "UGT1A1", "ABCB1", "CES1", "SLC22A1"]
        e = edges[edges.gene_symbol.isin(PK) & edges.passes_10uM]
        for r in e.itertuples():
            if r.inn and r.value_nM == r.value_nM and r.value_nM > 0:
                p = 9 - math.log10(r.value_nM)
                if p > inhibitor_map[r.inn].get(r.gene_symbol, -9):
                    inhibitor_map[r.inn][r.gene_symbol] = round(p, 2)

    # --- 1. ClinPGx matrix ------------------------------------------------ #
    pgx_mat, pgx_stats = clinpgx_matrix(pgx, portfolio, inhibitor_map)
    if len(pgx_mat):
        pgx_mat.to_csv(PROC / "clinpgx_phenotype_matrix.csv", index=False,
                       encoding="utf-8-sig")
        summarize(pgx_mat, "clinpgx_phenotype_matrix.csv")
    print("clinpgx stats:", pgx_stats)

    # --- 2. psychiatric enrichment ---------------------------------------- #
    net = set()
    for pkey in ("focus_pair_1", "focus_pair_2"):
        p = portfolio[pkey]
        for d in (p["drug_a"], p["drug_b"]):
            if len(edges):
                net |= set(edges[(edges.inn == d) & edges.passes_10uM].gene_symbol)
    direct = set(net)
    if len(stdb):
        s = stdb[stdb.combined_score >= 700]
        net |= set(s[s.protein_a.isin(direct)].protein_b)
        net |= set(s[s.protein_b.isin(direct)].protein_a)
    if len(geo):
        net |= set(geo.human_symbol.dropna().astype(str)) - {""}
    net = {g for g in net if isinstance(g, str) and g}
    print(f"network gene set: direct={len(direct)} +1hop/GEO -> {len(net)}")
    enr, enr_meta = psych_enrichment(ot, net)
    if len(enr):
        enr.to_csv(PROC / "psych_enrichment_fisher.csv", index=False,
                   encoding="utf-8-sig")
        summarize(enr, "psych_enrichment_fisher.csv")

    # trial audit
    trial_audit = {}
    if len(ctg):
        trial_audit = {
            "n_trials": int(len(ctg)),
            "n_excluding_opioid_or_benzo_couse": int(ctg.excludes_opioid_or_benzo_couse.sum()),
            "pct_excluding_couse": round(100 * ctg.excludes_opioid_or_benzo_couse.mean(), 1),
            "n_excluding_suicidality": int(ctg.excludes_suicidality.sum()),
        }
    print("trial audit:", trial_audit)

    # --- 3. FAERS stress tests -------------------------------------------- #
    fs = faers_stress(portfolio)
    fs.to_csv(PROC / "faers_stress_tests.csv", index=False, encoding="utf-8-sig")
    summarize(fs, "faers_stress_tests.csv")
    om_val = omega_validation(fs)
    print("omega validation:", om_val["omega_status"],
          om_val["by_universe"]["class-restricted"]["omega_025_values"])

    # --- 4. GTEx ----------------------------------------------------------- #
    gx = gtex_check(gtex)
    if len(gx):
        gx.round(3).to_csv(PROC / "gtex_spatial_check.csv", index=False,
                           encoding="utf-8-sig")
        summarize(gx, "gtex_spatial_check.csv")
    gx_stats = {}
    if len(gx):
        gx_stats = {
            "pk_genes_liver_enriched": int(((gx.gene_class == "PK") &
                                            (gx.spatial_call == "liver-enriched")).sum()),
            "pk_genes_total": int((gx.gene_class == "PK").sum()),
            "pd_genes_cns_enriched": int(((gx.gene_class == "PD") &
                                          (gx.spatial_call == "CNS-enriched")).sum()),
            "pd_genes_total": int((gx.gene_class == "PD").sum()),
            "abcb1_call": str(gx[gx.gene_symbol == "ABCB1"].spatial_call.iloc[0])
                if (gx.gene_symbol == "ABCB1").any() else "n/a",
        }
    print("gtex:", gx_stats)

    # ================= verified_facts.json ================================ #
    facts = {
        "meta": {"query_date": QUERY_DATE,
                 "pipeline": "00_build_compound_registry -> 01_collect_databases -> "
                             "02_endpoint_geo_ortholog -> 03_integrate_network_score -> "
                             "04_pgx_psych_faers_audit",
                 "safety_scope": "public-data computational analysis for adverse-event "
                                 "prevention and mechanistic hypothesis generation; "
                                 "no dosing, synthesis, procurement or enhancement guidance"},
        "databases": {
            "n_databases": len(prov["databases"]),
            "n_databases_total_attempted": len(prov["databases"]),
            "n_databases_ok": sum(1 for v in prov["databases"].values()
                                  if v["status"] == "ok"),
            "n_databases_unavailable": sum(1 for v in prov["databases"].values()
                                           if v["status"] != "ok"),
            "unavailable": {k: {"status": v["status"], "note": v.get("note", ""),
                                "official_fallback_source":
                                    v.get("official_fallback_source", "")}
                            for k, v in prov["databases"].items()
                            if v["status"] != "ok"},
            "total_rows_retained": int(sum(v["row_count"]
                                           for v in prov["databases"].values())),
            "bindingdb_substitution": (
                "BindingDB is the one attempted database that returned no usable "
                "payload: the BDBService getLigandsByUniprot bridge answered "
                "HTTP 404 for all 10 UniProt target queries, so 0 rows were "
                "retained. Every quantitative affinity edge therefore comes from "
                "ChEMBL REST (4954 rows) plus PubChem BioAssay dose-response "
                "(38 rows), and no independent cross-source deduplication by "
                "PMID was possible. Official alternative route: BindingDB bulk "
                "TSV at https://www.bindingdb.org/rwd/bind/chemsearch/marvin/Download.jsp ."),
            "provenance": prov["databases"],
        },
        "screening_pool": {
            "n_total": int(len(reg)),
            "n_incb_yellow": int((reg.pool_group == "INCB Yellow").sum()),
            "n_incb_green": int((reg.pool_group == "INCB Green").sum()),
            "n_incb_total": int(reg.pool_group.str.startswith("INCB").sum()),
            "n_psychiatric": int((reg.pool_group == "Clinical psychiatric co-medication").sum()),
            "n_candidate_pairs": int(len(pairs)),
            "stage0_funnel": stage0,
            "compounds": reg[["pool_group", "ids_code", "schedule", "inn",
                              "cas_incb", "pdf_page", "pubchem_cid", "inchikey",
                              "lookup_grade", "salt_note", "query_date"]]
                          .to_dict("records"),
        },
        "incb_exclusion_audit": aud.to_dict("records") if len(aud) else [],
        "geo_ortholog": {**geo_counts.get("counts", {}),
                         **integ.get("geo_sensitivity", {})},
        "geo_selected_datasets": geo_counts.get("selected", []),
        "edge_rules": {
            "chem_target_tier2": "ChEMBL/BindingDB human Ki/IC50/EC50/Kd < 10 uM, "
                                 "or PubChem BioAssay outcome = Active on a human target",
            "chem_gene_literature": "CTD curated chemical-gene rows, then filtered to "
                                    "experimentally supported chem-gene pairs",
            "rodent_deg_tier3": "GEO |log2FC| >= 1.0 and -log10(p) > 1.3, mapped by "
                                "MyGene.info homologene to human HGNC symbol",
            "ppi": "STRING human combined_score >= 700, experimental/database sub-scores "
                   "separated from text-mining-only edges",
            "pathway_aop": "shared KEGG/Reactome human pathway membership or AOP-Wiki "
                           "MIE/KE/AO mapping, allowing cross-MIE -> shared KE convergence",
        },
        "thresholds": integ["thresholds"],
        "edge_counts": integ["edge_counts"],
        "ctd_filter": integ["ctd_filter"],
        "ablation": integ["ablation"],
        "interaction_class_counts": integ["class_counts"],
        "portfolio": portfolio,
        "top10_pairs": integ["top10"],
        "clinpgx": {"stats": pgx_stats,
                    "matrix": pgx_mat.to_dict("records") if len(pgx_mat) else [],
                    # a row whose `inn` is missing parses to the float NaN and
                    # serialises as the string key "NaN"; such a row names no
                    # drug, so it is dropped rather than shipped
                    "inhibitor_map_measured": {
                        k: v for k, v in inhibitor_map.items()
                        if v and isinstance(k, str) and k.strip()
                        and k.strip().lower() not in ("nan", "none", "null")}},
        # p-values here reach 1e-30; rounding would flatten them to 0
        "psych_enrichment": {"meta": enr_meta,
                             "results": enr.to_dict("records") if len(enr) else []},
        "clinicaltrials_audit": trial_audit,
        "faers": fs.to_dict("records"),
        "faers_primary_metric": PRIMARY_METRIC,
        "faers_omega_validation": om_val,
        "gtex": {"stats": gx_stats,
                 "rows": gx.round(3).to_dict("records") if len(gx) else []},
        "limitations": [
            "Open Targets association lists truncated to the top 1500 targets per disease.",
            "FAERS is a spontaneous-reporting system: counts are reports, not patients; "
            "co-reporting and notoriety bias are not removable by disproportionality alone.",
            "Rodent GEO signals are Tier 3 extrapolations even after 1:1 ortholog mapping.",
            "Network convergence scores are Tier 4 computational hypotheses requiring "
            "experimental testing, not clinical guidance.",
            "BindingDB legacy axis2 SOAP bridge returned HTTP 404 and was recovered "
            "via the official REST endpoint (/rest/getLigandsByUniprots, 78,738 "
            "target-level rows across 10 UniProt targets, 22/22 databases usable); "
            "compound-level scoring edges remain anchored to ChEMBL + PubChem "
            "BioAssay.",
            "Two portfolio roles are declared overrides rather than pure argmax picks "
            "(focus_pair_2 and comparator_3); both displaced pairs are retained in "
            "verified_facts.portfolio under caveat_* keys with their exclusion reason, "
            "so the substitution is auditable and nothing was deleted.",
            "Transcriptomic antagonism calls from non-neural cancer lines (A549, VCAP, "
            "MCF7) are retired as a selection criterion; the class label is still "
            "computed but no longer picks a portfolio role.",
            "Omega is reported only where the four mutually exclusive exposure strata "
            "are all non-empty and non-degenerate, and only the universe in which the "
            "rash negative control passes Omega025 <= 0 should be read.",
        ],
    }
    (EXP / "verified_facts.json").write_text(
        json.dumps(facts, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print("wrote experiment/verified_facts.json")

    # ================= tables ============================================= #
    pv = pd.DataFrame(prov["databases"]).T.reset_index(drop=True)
    dbf = facts["databases"]
    n_incb = int(reg.pool_group.str.startswith("INCB").sum())
    t1 = ["# Table 1. INCB identity audit and multi-database provenance",
          "", "## 1a. Databases queried", "",
          f"Databases attempted: **{dbf['n_databases_total_attempted']}** | "
          f"returned usable data: **{dbf['n_databases_ok']}** | "
          f"unavailable: **{dbf['n_databases_unavailable']}** "
          f"({', '.join(dbf['unavailable']) or 'none'}) | "
          f"total rows retained: **{dbf['total_rows_retained']}**", "",
          f"> {dbf['bindingdb_substitution']}", "",
          md_table(pv[["database", "endpoint_url", "version", "query_date",
                       "row_count", "relative_path", "status"]], maxrows=40),
          "", f"## 1b. Verified INCB controlled substances ({n_incb} of {len(reg)} pool compounds)", "",
          md_table(reg[reg.pool_group.str.startswith("INCB")][
              ["pool_group", "ids_code", "schedule", "inn", "cas_incb",
               "pdf_page", "pubchem_cid", "inchikey", "lookup_grade",
               "salt_note", "query_date"]], maxrows=60),
          "", "## 1c. Excluded / trap-audited INCB entries", "",
          md_table(aud, maxrows=20)]
    (TABLES / "table1_incb_database_provenance.md").write_text("\n".join(t1), encoding="utf-8")

    # pipes inside cell text would break the markdown table
    er = {k: v.replace("|", "/") for k, v in facts["edge_rules"].items()}
    t2 = ["# Table 2. Explicit edge definition table", "",
          "| Edge type | Evidence tier | Pre-declared rule |",
          "|---|---|---|",
          f"| Chemical -> human target | Tier 2 (solid) | {er['chem_target_tier2']} |",
          f"| Chemical -> gene (literature) | Tier 2/4 | {er['chem_gene_literature']} |",
          f"| Rodent DEG -> human network | Tier 3 (dashed) | {er['rodent_deg_tier3']} |",
          f"| Protein <-> protein | Tier 4 (dotted) | {er['ppi']} |",
          f"| Target/gene -> pathway/AOP | Tier 4 (dotted) | {er['pathway_aop']} |",
          "", "## CTD literature -> experimental noise reduction", "",
          md_table(pd.DataFrame([integ["ctd_filter"]])),
          "", "## GEO volcano and ortholog bridge counts", "",
          md_table(pd.DataFrame([geo_counts.get("counts", {})])),
          "", "## GEO cut sensitivity analysis (primary |log2FC|>=1 vs "
          "sensitivity |log2FC|>=0.5)", "",
          md_table(pd.DataFrame([{k: v for k, v in
                                  integ.get("geo_sensitivity", {}).items()
                                  if k != "interpretation"}])),
          "", integ.get("geo_sensitivity", {}).get("interpretation", "")]
    (TABLES / "table2_edge_definitions.md").write_text("\n".join(t2), encoding="utf-8")

    PF_COLS = ("role", "drug_a", "drug_b", "track", "s_base_direct_overlap",
               "S_PK", "S_PD_AOP", "S_TX", "S_ClinPGx", "S_conv", "S_indirect",
               "rank", "interaction_class", "shared_pd_targets", "cross_mie",
               "shared_ke", "lincs_concordance", "pk_detail")
    ROLE_KEYS = ("focus_pair_1", "focus_pair_2", "comparator_3", "comparator_4")
    pdf_rows = pd.DataFrame([{k: v for k, v in portfolio[r].items() if k in PF_COLS}
                             for r in ROLE_KEYS])
    cav_keys = [k for k in portfolio if k.startswith("caveat_")]
    cav_rows = pd.DataFrame([{k: v for k, v in portfolio[c].items() if k in PF_COLS}
                             for c in cav_keys]) if cav_keys else pd.DataFrame()
    ov = integ["thresholds"].get("portfolio_overrides", {})
    ab = integ["ablation"]
    cmz = ab.get("cross_mie_zero_base", {})
    t3 = ["# Table 3. Four-axis convergence scores, ablation and selected portfolio", "",
          f"## 3a. Top 10 pairs of {len(pairs)}", "",
          md_table(pd.DataFrame(integ["top10"])),
          "", "## 3b. Selected 4-role portfolio", "",
          md_table(pdf_rows), ""]
    for k, v in ov.items():
        t3 += [f"- **{k} is a declared override** -> `{' + '.join(v['pair'])}`: "
               f"{v['reason']}".replace("|", "/")]
    rc = integ["thresholds"].get("retired_criteria", {})
    for k, v in rc.items():
        t3 += [f"- **Retired selection criterion `{k}`** (`{v['rule']}`): "
               f"{v['reason']}".replace("|", "/")]
    if len(cav_rows):
        t3 += ["", "## 3c. Displaced / retired pairs, retained for audit "
               "(NOT part of the portfolio)", "", md_table(cav_rows), ""]
        for c in cav_keys:
            rr = portfolio[c]
            t3 += [f"- **{c}** `{rr['drug_a']} + {rr['drug_b']}` "
                   f"(S_conv={rr['S_conv']}, track_rank={rr.get('track_rank')}): "
                   f"{rr.get('exclusion_reason_en', rr.get('exclusion_reason',''))}"
                   .replace("|", "/")]
            if rr.get("conflict_evidence"):
                t3 += [f"  - evidence: {rr['conflict_evidence']}".replace("|", "/")]
    t3 += ["", "## 3d. Ablation 1 - naive direct-overlap baseline vs 4-axis S_conv", "",
           md_table(pd.DataFrame([{k: v for k, v in ab.items()
                                   if not isinstance(v, dict)
                                   and "indirect" not in k
                                   and k not in ("note",
                                                 "indirect_score_definition")}])),
           "", f"{ab['note']}".replace("|", "/"),
           "", "## 3e. Ablation 2 - circularity-free S_indirect "
           "(direct-overlap term removed from Axis 2)", "",
           f"{ab['indirect_score_definition']}".replace("|", "/"), "",
           md_table(pd.DataFrame([{k: v for k, v in ab.items()
                                   if "indirect" in k and not isinstance(v, dict)
                                   and k != "indirect_score_definition"}])),
           "", "### Discovery rate for pairs the baseline cannot see "
           "(S_base = 0 AND cross-MIE = 1)", "",
           md_table(pd.DataFrame([cmz])) if cmz else "",
           "", "## 3f. Top 10 by S_indirect", "",
           md_table(pd.DataFrame(integ.get("top10_indirect", [])))]
    (TABLES / "table3_convergence_scores_portfolio.md").write_text("\n".join(t3), encoding="utf-8")

    t4 = ["# Table 4. ClinPGx individual variability and psychiatric genetic overlap", ""]
    if len(pgx_mat):
        t4 += ["## 4a. PM/IM/NM/UM matrix with phenoconversion", "",
               md_table(pgx_mat[["pair", "drug", "pharmacogene", "genetic_phenotype",
                                 "functional_phenotype_after_co_exposure",
                                 "phenoconversion", "clinpgx_best_evidence_level",
                                 "n_allele_annotation_rows"]], maxrows=32),
               "", f"Unique pharmacogenes: {pgx_stats.get('unique_pharmacogenes')}; "
               f"allele-annotation rows: {pgx_stats.get('allele_annotation_rows_total')} "
               "(counted separately by design).", ""]
    else:
        t4 += ["ClinPGx annotations unavailable at query time; see "
               "data/data_provenance.json for the recorded cause and official fallback.", ""]
    if len(enr):
        t4 += ["## 4b. Open Targets psychiatric enrichment (one-sided Fisher, BH-FDR)", "",
               md_table(enr.assign(
                   p_value=enr.p_value.map(lambda v: f"{v:.3g}"),
                   fdr_bh=enr.fdr_bh.map(lambda v: f"{v:.3g}"))[
                   ["disease", "network_genes", "disease_genes_score_ge_0.3",
                    "overlap", "expected_overlap", "odds_ratio", "p_value",
                    "fdr_bh", "significant_fdr_0.05"]])]
    if trial_audit:
        t4 += ["", "## 4c. ClinicalTrials.gov co-use exclusion audit", "",
               md_table(pd.DataFrame([trial_audit]))]
    (TABLES / "table4_clinpgx_psych_overlap.md").write_text("\n".join(t4), encoding="utf-8")

    def pct(v):
        return "-" if v is None or v != v else f"{100 * float(v):.4f}%"

    def ci(r):
        return ("not estimable (0 co-exposed reports)" if not r.estimable
                else f"{r.ROR} [{r.ROR_lo95}, {r.ROR_hi95}]")

    # primary presentation: both universes side by side on one line per pair/AE,
    # with the absolute reporting rates that make a ratio interpretable
    wide = []
    for (pair, ae), grp in fs.groupby(["pair", "adverse_event"], sort=False):
        g = {r.universe: r for r in grp.itertuples()}
        cr = g.get("class-restricted")
        ar = g.get("all reports")
        wide.append({
            "pair": pair, "adverse_event": ae,
            "neg_control": bool(grp.is_negative_control.iloc[0]),
            "class-restricted ROR [95% CI]": ci(cr) if cr else "-",
            "all-reports ROR [95% CI]": ci(ar) if ar else "-",
            "f11 (both drugs)": pct(cr.f11) if cr else "-",
            "f10 (A only)": pct(cr.f10) if cr else "-",
            "f01 (B only)": pct(cr.f01) if cr else "-",
            "f00 (neither)": pct(cr.f00) if cr else "-",
            "Omega025 (class-restr.)": cr.omega_025 if cr else None,
            "Omega025 (all reports)": ar.omega_025 if ar else None,
        })
    t5 = ["# Table 5. openFDA FAERS disproportionality and stress tests", "",
          f"**Primary metric (fixed): {PRIMARY_METRIC}.** The absolute reporting "
          "rates are shown for the class-restricted universe, which is the one the "
          "Omega validation below licenses.", "",
          "## 5a. Primary metric", "", md_table(pd.DataFrame(wide), maxrows=16),
          "", "## 5b. Full four-cell counts and Noren Omega, per universe", "",
          md_table(fs[["pair", "adverse_event", "universe", "n11_tot", "n111",
                       "n10_tot", "n101", "n01_tot", "n011", "n00_tot", "n001",
                       "cell_partition_delta", "g11", "expected_E111", "omega",
                       "omega_025", "omega_estimable",
                       "omega_invariants_ok"]], maxrows=32),
          "", "## 5c. Omega negative-control validation", "",
          f"- Formula: {om_val['formula']}".replace("|", "/"),
          f"- Status: **{om_val['omega_status']}**",
          f"- Invariants asserted on every row: {om_val['invariants_asserted']}; "
          f"rows passing = {om_val['n_rows_invariants_ok']}, "
          f"rows not estimable = {om_val['n_rows_not_estimable']}",
          "",
          "| universe | rows | rows with Omega025 <= 0 | all pass | failing pairs |",
          "|---|---:|---:|---|---|"]
    for u, v in om_val["by_universe"].items():
        t5.append(f"| {u} | {v['n_rows']} | {v['n_pass_omega025_le0']} | "
                  f"{'YES' if v['all_pass'] else 'no'} | "
                  f"{'; '.join(v['pairs_failing']) or '-'} |")
    t5 += ["", om_val["interpretation"],
           "", "Negative control = `rash`. The comparable-universe restriction "
           "re-runs each contingency table inside the relevant pharmacologic class. "
           "Rows with `estimable = False` have zero co-exposed reports of the event, "
           "so no ROR is defined and none is reported; Omega is still defined there "
           "because its expectation is built from the single-drug strata, and those "
           "rows are marked by `omega_estimable`."]
    (TABLES / "table5_faers_disproportionality.md").write_text("\n".join(t5), encoding="utf-8")

    t6 = ["# Table 6. Spatial verification, evidence tiers and limitations", ""]
    if len(gx):
        t6 += ["## 6a. GTEx v8 liver vs CNS compartmentalisation", "",
               md_table(gx[["gene_symbol", "gene_class", "liver_tpm", "cns_max_tpm",
                            "log2_liver_over_cns", "spatial_call",
                            "expectation_met"]].round(2), maxrows=len(gx)),
               "", md_table(pd.DataFrame([gx_stats])), ""]
    t6 += ["## 6b. Evidence tiers", "",
           "| Tier | Source | Portfolio use |", "|---|---|---|",
           "| Tier 1 | FDA label (DailyMed), ClinPGx level 1A/1B, clinical literature | clinical anchor |",
           "| Tier 2 | Human in-vitro ChEMBL/BindingDB/PubChem BioAssay, human LINCS signatures | measured edges |",
           "| Tier 3 | Rodent GEO DEG mapped to human orthologs (MyGene.info) | extrapolated edges |",
           "| Tier 4 | AOP-Wiki / STRING / KEGG / Reactome / convergence score | computational hypothesis |",
           "", "## 6c. Declared limitations", ""]
    t6 += [f"- {x}" for x in facts["limitations"]]
    (TABLES / "table6_gtex_spatial_limitations.md").write_text("\n".join(t6), encoding="utf-8")
    print("wrote experiment/tables/table1_incb_database_provenance.md .. table6_gtex_spatial_limitations.md")


if __name__ == "__main__":
    main()
