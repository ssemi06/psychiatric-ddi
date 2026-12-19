"""Stage 9: TWOSIDES cohort benchmark + supplementary analyses, re-derived.

Why this file exists
--------------------
Five result blocks were shipped inside `experiment/sensitivity_and_audit_analyses.json`
and `experiment/verified_facts.json` without a standalone script that rebuilds them:

    A8_twosides_cohort_benchmark         (sensitivity_and_audit_analyses.json)
    A9_cpic_alfa_population_frequencies  (sensitivity_and_audit_analyses.json)
    A10_faers_qt_methadone_fluoxetine    (sensitivity_and_audit_analyses.json)
    gtex.heart_lv_summary                (verified_facts.json)
    independent_action_framework         (verified_facts.json)
    faers_qt_supplementary               (verified_facts.json; mirror of A10)

This script re-derives them and checks the re-derived numbers against the shipped
ones. It NEVER writes to those two JSON files, nor to anything under
`data/processed/`. Its own output goes to a separate file.

Reproduction levels (stated honestly per block, see `reproduction_level` in the
output JSON):

  full-local      every reported number is recomputed from local source data.
                  A8 (from pair_convergence_scores.csv + twosides_cohort_pairs_summary.csv)
                  A10.twosides_qt_rows (from twosides_core_pairs_all_conditions.csv)
                  gtex liver / CNS fields (from gtex_tissue_tpm.csv)

  derived-local   the primary observations are API snapshots stored inside the
                  shipped block itself; every statistic DERIVED from them is
                  recomputed here with the project's own estimators and checked.
                  A10.openfda_faers_rows (ROR / 95% CI / f / g11 / E111 / Omega /
                  Omega_025 recomputed from the frozen contingency cells)
                  A9 (HWE diplotype frequencies, PM/IM aggregates and the
                  phenotype-partition sum recomputed from the frozen CPIC/ALFA
                  allele frequencies)

  online-only     needs a live GTEx v8 API call; not present in data/processed/.
                  gtex.heart_lv_summary Heart_Left_Ventricle fields. Checked only
                  with --online; otherwise reported as SKIP, never as PASS.

  constant        a prose/method declaration with no numeric content.
                  independent_action_framework (exact-string check)

Usage
-----
    python experiment/09_twosides_cohort_and_supplementary.py            # rebuild -> own JSON
    python experiment/09_twosides_cohort_and_supplementary.py --verify   # compare, write nothing
    python experiment/09_twosides_cohort_and_supplementary.py --verify --online

Exit code is 1 if any check fails.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
EXP = ROOT / "experiment"

SENS_JSON = EXP / "sensitivity_and_audit_analyses.json"
FACTS_JSON = EXP / "verified_facts.json"
OUT_JSON = EXP / "09_twosides_cohort_and_supplementary_reproduction.json"

SCORES_CSV = PROC / "pair_convergence_scores.csv"
COHORT_CSV = PROC / "twosides_cohort_pairs_summary.csv"
COHORT_META = PROC / "twosides_cohort_pairs_metadata.json"
TWOSIDES_ALL = PROC / "twosides_core_pairs_all_conditions.csv"
GTEX_CSV = PROC / "gtex_tissue_tpm.csv"

# score column in the shipped table -> benchmark label used in the JSON
SCORE_COLS = {
    "S_conv": "S_conv",
    "S_base": "s_base_direct_overlap",
    "S_PK": "S_PK",
    "S_indirect": "S_indirect",
}
DELONG_PAIRS = [("S_conv", "S_base"), ("S_PK", "S_base"),
                ("S_conv", "S_PK"), ("S_indirect", "S_base")]
K_AT = 50
Z95 = 1.959963984540054

# label-definition columns of twosides_cohort_pairs_summary.csv
BENCHMARKS = [
    ("full_cohort_prr2_a5", "n_prr2_a5", False,
     "All 1,261 pairs; positive = >=1 TWOSIDES condition with PRR >= 2.0 and A >= 5"),
    ("covered_subset_prr2_a5", "n_prr2_a5", True,
     "980 pairs with both drugs present in TWOSIDES (56/64 drugs); "
     "positive = PRR >= 2.0 and A >= 5"),
    ("full_cohort_prr5_a10", "n_prr5_a10", False,
     "All 1,261 pairs; sensitivity high-stringency positive = PRR >= 5.0 and A >= 10"),
    ("full_cohort_target_endpoints_prr2_a5", "n_target_ep_prr2_a5", False,
     "All 1,261 pairs; CNS/cardiac/respiratory/serotonergic/QT/overdose endpoint "
     "with PRR >= 2.0 and A >= 5"),
    ("covered_subset_target_endpoints_prr2_a5", "n_target_ep_prr2_a5", True,
     "980 covered pairs; CNS/cardiac/respiratory/serotonergic/QT/overdose endpoint "
     "with PRR >= 2.0 and A >= 5"),
]

QT_TERMS = {
    "electrocardiogram qt prolonged": "Electrocardiogram QT prolonged",
    "torsade de pointes": "Torsade de pointes",
    "long qt syndrome": "Long QT syndrome",
}

IAF_EXPECTED = {
    "model": ("Independent Action: risks p0 (neither), pA, pB, pAB over one shared "
              "follow-up; excess risk Ei = (pi - p0)/(1 - p0); expected joint effect "
              "EA + EB - EA*EB; compare CI of EAB - (EA + EB - EA*EB) against "
              "prespecified equivalence margin delta"),
    "sider_version": "SIDER 4.1",
    "determination": ("Indeterminate on public spontaneous reports (openFDA FAERS, "
                      "TWOSIDES) and single-drug labels (SIDER 4.1) alone"),
}

GTEX_API = "https://gtexportal.org/api/v2/expression/medianGeneExpression"
HEART_LV = "Heart_Left_Ventricle"
EPS = 1e-12


# --------------------------------------------------------------------------- #
# check ledger
# --------------------------------------------------------------------------- #
class Ledger:
    def __init__(self) -> None:
        self.rows: list[tuple[str, str, str]] = []

    def add(self, status: str, label: str, detail: str = "") -> None:
        self.rows.append((status, label, detail))

    def check(self, label: str, got, want, tol: float = 0.0, unit: str = "") -> bool:
        ok = _close(got, want, tol)
        self.add("PASS" if ok else "FAIL", label,
                 f"{got}{unit} vs shipped {want}{unit}" if not ok
                 else f"{got}{unit}")
        return ok

    def skip(self, label: str, detail: str) -> None:
        self.add("SKIP", label, detail)

    @property
    def n_fail(self) -> int:
        return sum(1 for s, _, _ in self.rows if s == "FAIL")

    @property
    def n_pass(self) -> int:
        return sum(1 for s, _, _ in self.rows if s == "PASS")

    @property
    def n_skip(self) -> int:
        return sum(1 for s, _, _ in self.rows if s == "SKIP")


def _close(got, want, tol: float) -> bool:
    if got is None or want is None:
        return got is want or got == want
    if isinstance(got, bool) or isinstance(want, bool):
        return bool(got) == bool(want)
    if isinstance(got, (int, float)) and isinstance(want, (int, float)):
        return abs(float(got) - float(want)) <= tol
    if isinstance(got, (list, tuple)) and isinstance(want, (list, tuple)):
        return (len(got) == len(want)
                and all(_close(a, b, tol) for a, b in zip(got, want)))
    return got == want


def r4(x) -> float | None:
    return None if x is None else round(float(x), 4)


def p4g(p) -> float | None:
    """p-value rounding convention used by the shipped blocks: 4 significant digits."""
    return None if p is None else float(f"{float(p):.4g}")


# --------------------------------------------------------------------------- #
# A8 - ROC machinery (DeLong 1988; Sun & Xu 2014 fast structural components)
# --------------------------------------------------------------------------- #
def _structural(y: np.ndarray, sc: np.ndarray):
    """Return (AUC, V10 over positives, V01 over negatives) with midrank ties."""
    pos, neg = sc[y == 1].astype(float), sc[y == 0].astype(float)
    m, n = len(pos), len(neg)
    if m == 0 or n == 0:
        raise ValueError("AUROC needs both classes")
    r_all = stats.rankdata(np.concatenate([pos, neg]), method="average")
    v10 = (r_all[:m] - stats.rankdata(pos, method="average")) / n
    v01 = 1.0 - (r_all[m:] - stats.rankdata(neg, method="average")) / m
    auc = (r_all[:m].sum() - m * (m + 1) / 2.0) / (m * n)
    return auc, v10, v01


def auroc_ci(y: np.ndarray, sc: np.ndarray):
    auc, v10, v01 = _structural(y, sc)
    m, n = int(y.sum()), int(len(y) - y.sum())
    se = math.sqrt(np.var(v10, ddof=1) / m + np.var(v01, ddof=1) / n)
    return auc, auc - Z95 * se, auc + Z95 * se


def delong_test(y: np.ndarray, s1: np.ndarray, s2: np.ndarray):
    a1, v10_1, v01_1 = _structural(y, s1)
    a2, v10_2, v01_2 = _structural(y, s2)
    m, n = int(y.sum()), int(len(y) - y.sum())
    s10 = np.cov(np.vstack([v10_1, v10_2]))
    s01 = np.cov(np.vstack([v01_1, v01_2]))
    cov = s10 / m + s01 / n
    se = math.sqrt(cov[0, 0] + cov[1, 1] - 2 * cov[0, 1])
    z = (a1 - a2) / se
    return {"auc_1": r4(a1), "auc_2": r4(a2), "delta_auc": r4(a1 - a2),
            "se_diff": r4(se), "z": r4(z),
            "p_value": p4g(2.0 * stats.norm.sf(abs(z)))}


def auprc(y: np.ndarray, sc: np.ndarray) -> float:
    """Average precision, step interpolation (identical to the shipped values)."""
    order = np.argsort(-sc.astype(float), kind="mergesort")
    ys, ss = y[order], sc.astype(float)[order]
    distinct = np.where(np.diff(ss))[0]
    idx = np.r_[distinct, len(ys) - 1]
    tps = np.cumsum(ys)[idx]
    fps = (idx + 1) - tps
    precision = tps / (tps + fps)
    recall = tps / tps[-1]
    return float(np.sum(np.diff(np.r_[0.0, recall]) * precision))


def precision_at_k(y: np.ndarray, sc: np.ndarray, k: int = K_AT) -> dict:
    """Both the shipped-row-order top-k and the tie-averaged expectation.

    `hits_shipped_order` breaks score ties by the row order of the shipped
    pair_convergence_scores.csv (stable sort), which is the order the project
    actually ships; the tie-averaged variant is order-free.
    """
    sc = sc.astype(float)
    order = np.argsort(-sc, kind="stable")
    hits = int(y[order[:k]].sum())

    thr = np.sort(sc)[::-1][k - 1]
    above, at = sc > thr, sc == thr
    k_rem = k - int(above.sum())
    expected = float(y[above].sum() + k_rem * (y[at].sum() / at.sum()))
    prevalence = float(y.mean())
    return {
        "k": k,
        "hits_shipped_order": hits,
        "precision_at_k_shipped_order": r4(hits / k),
        "expected_hits_tie_averaged": round(expected, 2),
        "precision_at_k_tie_averaged": r4(expected / k),
        "boundary_tie_group_size": int(at.sum()),
        "lift_at_k_tie_averaged": round((expected / k) / prevalence, 3),
    }


def build_a8() -> dict:
    scores = pd.read_csv(SCORES_CSV, encoding="utf-8-sig")
    cohort = pd.read_csv(COHORT_CSV, encoding="utf-8-sig")
    meta = json.loads(COHORT_META.read_text(encoding="utf-8"))
    df = scores.merge(cohort, on=["drug_a", "drug_b"], how="left", validate="1:1")
    if df[["n_prr2_a5", "both_drugs_in_twosides"]].isna().any().any():
        raise SystemExit("cohort join is incomplete - every scored pair must match")

    out = {
        "meta": {
            "source": ("nSIDES / TWOSIDES (Tatonetti Lab, effect_nsides-2019-11-13), "
                       "stored at data/processed/twosides_cohort_pairs_summary.csv"),
            "rows_scanned": meta["rows_scanned"],
            "elapsed_seconds": meta["elapsed_seconds"],
            "n_pool_drugs_in_twosides": meta["n_pool_drugs_seen_in_twosides"],
            "pool_drugs_absent_from_twosides": meta["pool_drugs_absent"],
            "n_pairs_both_drugs_in_twosides": int(df["both_drugs_in_twosides"].sum()),
            "n_pairs_with_any_twosides_row": meta["n_pairs_with_any_row"],
            "delong_method": ("Exact two-sided correlated ROC comparison "
                              "(DeLong et al. 1988; Sun & Xu 2014 fast structural "
                              "components)"),
        },
        "benchmarks": {},
    }

    for name, label_col, covered_only, description in BENCHMARKS:
        sub = df[df["both_drugs_in_twosides"] == True] if covered_only else df  # noqa: E712
        y = (sub[label_col] >= 1).astype(int).to_numpy()
        metrics = {}
        for lab, col in SCORE_COLS.items():
            sc = sub[col].to_numpy(float)
            auc, lo, hi = auroc_ci(y, sc)
            metrics[lab] = {
                "auroc": r4(auc),
                "auroc_ci95": [r4(lo), r4(hi)],
                "auprc": r4(auprc(y, sc)),
                f"precision_at_{K_AT}": precision_at_k(y, sc),
            }
        out["benchmarks"][name] = {
            "description": description,
            "n_pairs": int(len(sub)),
            "n_positive": int(y.sum()),
            "prevalence": r4(y.mean()),
            "metrics": metrics,
            "delong_tests": {
                f"{a}_vs_{b}": delong_test(y, sub[SCORE_COLS[a]].to_numpy(float),
                                           sub[SCORE_COLS[b]].to_numpy(float))
                for a, b in DELONG_PAIRS
            },
        }
    return out


def verify_a8(got: dict, shipped: dict, led: Ledger) -> None:
    for key in ("rows_scanned", "n_pool_drugs_in_twosides",
                "n_pairs_both_drugs_in_twosides", "n_pairs_with_any_twosides_row"):
        led.check(f"A8 meta.{key}", got["meta"][key], shipped["meta"][key])
    led.check("A8 meta.pool_drugs_absent_from_twosides",
              got["meta"]["pool_drugs_absent_from_twosides"],
              shipped["meta"]["pool_drugs_absent_from_twosides"])

    for name, _, _, _ in BENCHMARKS:
        g, s = got["benchmarks"][name], shipped["benchmarks"][name]
        for key in ("n_pairs", "n_positive", "prevalence"):
            led.check(f"A8 {name}.{key}", g[key], s[key])
        for lab in SCORE_COLS:
            gm, sm = g["metrics"][lab], s["metrics"][lab]
            led.check(f"A8 {name}.{lab}.auroc", gm["auroc"], sm["auroc"])
            led.check(f"A8 {name}.{lab}.auroc_ci95",
                      gm["auroc_ci95"], sm["auroc_ci95"])
            led.check(f"A8 {name}.{lab}.auprc", gm["auprc"], sm["auprc"])
            gp, sp = gm[f"precision_at_{K_AT}"], sm[f"precision_at_{K_AT}"]
            for key in sp:
                led.check(f"A8 {name}.{lab}.p@{K_AT}.{key}", gp.get(key), sp[key])
        for a, b in DELONG_PAIRS:
            k = f"{a}_vs_{b}"
            for key in s["delong_tests"][k]:
                led.check(f"A8 {name}.DeLong {k}.{key}",
                          g["delong_tests"][k].get(key), s["delong_tests"][k][key])


# --------------------------------------------------------------------------- #
# A9 - CPIC / ALFA population frequencies
# --------------------------------------------------------------------------- #
AGG_KEYS = ("PM_total", "IM_total", "PM_plus_IM", "star6_star6_hwe")
PM_PARTS = ("Poor Metabolizer", "Likely Poor Metabolizer")
IM_PARTS = ("Intermediate Metabolizer", "Likely Intermediate Metabolizer")
# derived HWE squares are recomputed from allele frequencies the API reports to
# 4 dp, so the square can differ from the shipped value in the 4th decimal
HWE_TOL = 2e-4


def rebuild_a9(shipped: dict) -> dict:
    """Recompute every DERIVED quantity of A9 from its frozen allele frequencies."""
    genes = shipped["genes"]
    out: dict = {}
    for gene, blk in genes.items():
        if gene == "UGT2B15":
            pops = {}
            for pop, d in blk["populations"].items():
                p2 = float(d["star2_allele_freq"])
                pops[pop] = {
                    "star1_allele_freq": round(1.0 - p2, 4),
                    "star2_star2_homozygote_hwe": round(p2 * p2, 4),
                    "star1_star2_heterozygote_hwe": round(2.0 * p2 * (1.0 - p2), 4),
                }
            out[gene] = {"populations": pops}
            continue

        allele = blk["key_allele_frequencies"]
        pops = {}
        for pop, ph in blk["phenotype_frequencies_hwe"].items():
            cats = {k: v for k, v in ph.items() if k not in AGG_KEYS}
            pm = sum(ph.get(k, 0.0) for k in PM_PARTS)
            im = sum(ph.get(k, 0.0) for k in IM_PARTS)
            rec = {
                "phenotype_partition_sum": round(sum(cats.values()), 4),
                "PM_total": round(pm, 4),
                "IM_total": round(im, 4),
                "PM_plus_IM": round(pm + im, 4),
            }
            if gene == "CYP2B6":
                f6 = allele["*6"]["frequencies"].get(pop)
                rec["star6_star6_hwe"] = None if f6 is None else round(f6 * f6, 4)
            pops[pop] = rec
        out[gene] = {"populations": pops}
    return out


def verify_a9(got: dict, shipped: dict, led: Ledger) -> None:
    for gene, blk in got.items():
        for pop, rec in blk["populations"].items():
            if gene == "UGT2B15":
                s = shipped["genes"][gene]["populations"][pop]
                for key in ("star1_allele_freq", "star2_star2_homozygote_hwe",
                            "star1_star2_heterozygote_hwe"):
                    led.check(f"A9 {gene}/{pop}.{key}", rec[key], s[key], HWE_TOL)
                continue
            s = shipped["genes"][gene]["phenotype_frequencies_hwe"][pop]
            led.check(f"A9 {gene}/{pop}.phenotype_partition_sum",
                      rec["phenotype_partition_sum"], 1.0, 1e-4)
            for key in ("PM_total", "IM_total", "PM_plus_IM", "star6_star6_hwe"):
                if key in rec and key in s:
                    led.check(f"A9 {gene}/{pop}.{key}", rec[key], s[key], HWE_TOL)


# --------------------------------------------------------------------------- #
# A10 - METHADONE + FLUOXETINE QT supplementary
# --------------------------------------------------------------------------- #
def ror(a, b, c, d):
    """Same estimator as 04_pgx_psych_faers_audit.ror: no invention from a == 0."""
    if a == 0:
        return None, None, None
    if min(b, c, d) == 0:
        a, b, c, d = a + 0.5, b + 0.5, c + 0.5, d + 0.5
    r = (a / b) / (c / d)
    se = math.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return r, r * math.exp(-1.96 * se), r * math.exp(1.96 * se)


def noren_omega(cells: dict) -> dict:
    """Noren et al. (2008) Omega, identical to 04_pgx_psych_faers_audit.noren_omega."""
    f11 = cells["n111"] / cells["n11_tot"]
    f10 = cells["n101"] / cells["n10_tot"]
    f01 = cells["n011"] / cells["n01_tot"]
    f00 = cells["n001"] / cells["n00_tot"]
    r00, r10, r01 = f00 / (1 - f00), f10 / (1 - f10), f01 / (1 - f01)
    g11 = 1.0 - 1.0 / (max(r00, r10) + max(r00, r01) - r00 + 1.0)
    inv_ok = (g11 >= f00 - EPS and g11 >= f10 - EPS and g11 >= f01 - EPS
              and -EPS <= g11 <= 1 + EPS)
    e111 = g11 * cells["n11_tot"]
    om = math.log2((cells["n111"] + 0.5) / (e111 + 0.5))
    om025 = (om - 3.3 * (cells["n111"] + 0.5) ** -0.5
             - 2 * (cells["n111"] + 0.5) ** -1.5)
    return {"f11": round(f11, 8), "f10": round(f10, 8), "f01": round(f01, 8),
            "f00": round(f00, 8), "g11": round(g11, 8),
            "expected_E111": round(e111, 2),
            "omega": round(om, 3), "omega_025": round(om025, 3),
            "omega_estimable": True, "omega_invariants_ok": bool(inv_ok)}


def rebuild_a10_openfda(shipped_rows: list[dict]) -> list[dict]:
    """Recompute every derived statistic from the frozen contingency cells."""
    out = []
    for row in shipped_rows:
        cells = {k: row[k] for k in ("n11_tot", "n10_tot", "n01_tot", "n00_tot",
                                     "n111", "n101", "n011", "n001")}
        a = cells["n111"]
        b = cells["n11_tot"] - cells["n111"]
        c = cells["n101"] + cells["n011"] + cells["n001"]
        d = (row["n_reports_total"] - cells["n11_tot"]) - c
        r, lo, hi = ror(a, b, c, d)
        rec = {
            "pair": row["pair"], "adverse_event": row["adverse_event"],
            "universe": row["universe"],
            "cell_partition_delta": int(
                row["n_reports_total"] - sum(cells[k] for k in
                                             ("n11_tot", "n10_tot",
                                              "n01_tot", "n00_tot"))),
            "estimable": r is not None,
            "ROR": None if r is None else round(r, 3),
            "ROR_lo95": None if lo is None else round(lo, 3),
            "ROR_hi95": None if hi is None else round(hi, 3),
        }
        rec.update(noren_omega(cells))
        out.append(rec)
    return out


def rebuild_a10_twosides() -> list[dict]:
    """Rebuild the TWOSIDES QT rows straight out of the shipped source table."""
    t = pd.read_csv(TWOSIDES_ALL, encoding="utf-8-sig")
    names = {"Methadone", "Fluoxetine"}
    sel = t[t.apply(lambda r: {r["drug_1_concept_name"],
                               r["drug_2_concept_name"]} == names, axis=1)]
    rows = []
    for term_lc, term in QT_TERMS.items():  # noqa: B007 - fixed endpoint order
        hit = sel[sel["condition_concept_name"] == term]
        if hit.empty:
            continue
        r = hit.iloc[0]
        prr, err = float(r["PRR"]), float(r["PRR_error"])
        rows.append({
            "pair": "METHADONE + FLUOXETINE",
            "meddra_term": term,
            "A": int(r["A"]), "B": int(r["B"]),
            "C": int(r["C"]), "D": int(r["D"]),
            "PRR": round(prr, 3),
            "PRR_error": round(err, 3),
            "PRR_ci95_approx": [round(prr * math.exp(-1.96 * err), 3),
                                round(prr * math.exp(1.96 * err), 3)],
            "mean_reporting_frequency": round(
                float(r["mean_reporting_frequency"]), 6),
            "PRR_recomputed_from_cells": round(
                (r["A"] / (r["A"] + r["B"])) / (r["C"] / (r["C"] + r["D"])), 3),
        })
    return rows


def verify_a10(got: dict, shipped: dict, led: Ledger, tag: str) -> None:
    ship_rows = shipped["openfda_faers_rows"]
    if len(got["openfda_faers_rows"]) != len(ship_rows):
        led.add("FAIL", f"{tag} openfda row count",
                f"{len(got['openfda_faers_rows'])} vs {len(ship_rows)}")
        return
    for g, s in zip(got["openfda_faers_rows"], ship_rows):
        name = f"{tag} {s['adverse_event']} / {s['universe']}"
        for key in ("estimable", "ROR", "ROR_lo95", "ROR_hi95", "f11", "f10",
                    "f01", "f00", "g11", "expected_E111", "omega", "omega_025",
                    "omega_estimable", "omega_invariants_ok",
                    "cell_partition_delta"):
            led.check(f"{name}.{key}", g.get(key), s.get(key))

    ship_ts = shipped.get("twosides_qt_rows", [])
    got_ts = {r["meddra_term"]: r for r in got["twosides_qt_rows"]}
    for s in ship_ts:
        g = got_ts.get(s["meddra_term"])
        if g is None:
            led.add("FAIL", f"{tag} TWOSIDES {s['meddra_term']}", "row not found")
            continue
        for key in ("A", "B", "C", "D", "PRR", "PRR_error", "PRR_ci95_approx",
                    "mean_reporting_frequency"):
            led.check(f"{tag} TWOSIDES {s['meddra_term']}.{key}", g[key], s[key])
        led.check(f"{tag} TWOSIDES {s['meddra_term']}.PRR from A/B/C/D",
                  g["PRR_recomputed_from_cells"], s["PRR"], 1e-3)


# --------------------------------------------------------------------------- #
# GTEx heart-LV summary
# --------------------------------------------------------------------------- #
def build_gtex(online: bool) -> dict:
    g = pd.read_csv(GTEX_CSV, encoding="utf-8-sig")
    cns = g[g["tissue"].str.startswith("Brain")]
    out = {
        "tissue": HEART_LV,
        "kcnh2_liver_tpm": round(float(
            g[(g.gene_symbol == "KCNH2") & (g.tissue == "Liver")]
            .median_tpm.iloc[0]), 2),
        "kcnh2_cns_max_tpm": round(float(
            cns[cns.gene_symbol == "KCNH2"].median_tpm.max()), 2),
        "heart_lv_source": "local file does not carry Heart_Left_Ventricle",
    }
    if not online:
        return out

    ids = (g[["gene_symbol", "gencode_id"]].drop_duplicates()
           .set_index("gene_symbol")["gencode_id"].to_dict())
    med = _gtex_heart_lv(sorted(set(ids.values())))
    sym = {v: k for k, v in ids.items()}
    by_symbol = {sym[k]: v for k, v in med.items() if k in sym}
    cls = (g[["gene_symbol", "gene_class"]].drop_duplicates()
           .set_index("gene_symbol")["gene_class"].to_dict())
    pk = [v for k, v in by_symbol.items() if cls.get(k) == "PK"]
    pd_ = [v for k, v in by_symbol.items() if cls.get(k) == "PD"]
    out.update({
        "kcnh2_heart_lv_tpm": round(by_symbol["KCNH2"], 2),
        "abcb1_heart_lv_tpm": round(by_symbol["ABCB1"], 2),
        "adra1a_heart_lv_tpm": round(by_symbol["ADRA1A"], 2),
        "pk_median_heart_lv_tpm": round(float(np.median(pk)), 2),
        "pd_median_heart_lv_tpm": round(float(np.median(pd_)), 2),
        "heart_lv_source": f"GTEx v8 API, {len(by_symbol)} genes",
    })
    return out


def _gtex_heart_lv(gencode_ids: list[str]) -> dict[str, float]:
    import requests  # imported lazily: the offline path must not need network libs

    med: dict[str, float] = {}
    for i in range(0, len(gencode_ids), 25):
        chunk = gencode_ids[i:i + 25]
        r = requests.get(
            GTEX_API,
            params=[("datasetId", "gtex_v8"), ("tissueSiteDetailId", HEART_LV),
                    ("itemsPerPage", "250")] + [("gencodeId", g) for g in chunk],
            headers={"User-Agent": "academic-research-client/1.0 "
                                   "(public-data network analysis)"},
            timeout=60)
        r.raise_for_status()
        for rec in r.json().get("data", []):
            med[rec["gencodeId"]] = float(rec["median"])
    return med


GTEX_LOCAL_KEYS = ("kcnh2_liver_tpm", "kcnh2_cns_max_tpm")
GTEX_ONLINE_KEYS = ("kcnh2_heart_lv_tpm", "abcb1_heart_lv_tpm",
                    "adra1a_heart_lv_tpm", "pk_median_heart_lv_tpm",
                    "pd_median_heart_lv_tpm")


def verify_gtex(got: dict, shipped: dict, led: Ledger, online: bool) -> None:
    led.check("GTEx heart_lv_summary.tissue", got["tissue"], shipped["tissue"])
    for key in GTEX_LOCAL_KEYS:
        led.check(f"GTEx {key} (from gtex_tissue_tpm.csv)", got[key], shipped[key])
    for key in GTEX_ONLINE_KEYS:
        if online and key in got:
            led.check(f"GTEx {key} (GTEx v8 API)", got[key], shipped[key])
        else:
            led.skip(f"GTEx {key}",
                     "Heart_Left_Ventricle is absent from data/processed/"
                     "gtex_tissue_tpm.csv (7 tissues x 63 genes, no heart); "
                     "re-run with --online to check it against the GTEx v8 API")


# --------------------------------------------------------------------------- #
# independent action framework
# --------------------------------------------------------------------------- #
def verify_iaf(shipped: dict, led: Ledger) -> None:
    for key, want in IAF_EXPECTED.items():
        led.check(f"independent_action_framework.{key}", shipped.get(key), want)


# --------------------------------------------------------------------------- #
# main
# --------------------------------------------------------------------------- #
def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--verify", action="store_true",
                    help="compare against the shipped JSON blocks; write nothing")
    ap.add_argument("--online", action="store_true",
                    help="also re-query the GTEx v8 API for Heart_Left_Ventricle")
    args = ap.parse_args()

    sens = json.loads(SENS_JSON.read_text(encoding="utf-8"))
    facts = json.loads(FACTS_JSON.read_text(encoding="utf-8"))

    a8 = build_a8()
    a9 = rebuild_a9(sens["A9_cpic_alfa_population_frequencies"])
    a10_rows = rebuild_a10_openfda(
        sens["A10_faers_qt_methadone_fluoxetine"]["openfda_faers_rows"])
    a10 = {"openfda_faers_rows": a10_rows,
           "twosides_qt_rows": rebuild_a10_twosides()}
    gtex = build_gtex(args.online)

    if not args.verify:
        payload = {
            "generated_by": "experiment/09_twosides_cohort_and_supplementary.py",
            "writes_to": OUT_JSON.name,
            "never_writes": ["experiment/sensitivity_and_audit_analyses.json",
                             "experiment/verified_facts.json",
                             "data/processed/*"],
            "reproduction_level": {
                "A8_twosides_cohort_benchmark": "full-local",
                "A9_cpic_alfa_population_frequencies": "derived-local",
                "A10_faers_qt_methadone_fluoxetine": {
                    "openfda_faers_rows": "derived-local",
                    "twosides_qt_rows": "full-local"},
                "gtex.heart_lv_summary": "full-local (liver/CNS) + "
                                         "online-only (Heart_Left_Ventricle)",
                "independent_action_framework": "constant",
            },
            "A8_twosides_cohort_benchmark": a8,
            "A9_cpic_alfa_population_frequencies_derived": a9,
            "A10_faers_qt_methadone_fluoxetine_derived": a10,
            "gtex_heart_lv_summary_rebuilt": gtex,
            "independent_action_framework": facts["independent_action_framework"],
        }
        OUT_JSON.write_text(json.dumps(payload, indent=2, ensure_ascii=False),
                            encoding="utf-8")
        b = a8["benchmarks"]["full_cohort_prr2_a5"]
        print(f"A8  {b['n_pairs']} pairs, {b['n_positive']} positive | "
              f"S_conv AUROC {b['metrics']['S_conv']['auroc']} vs "
              f"S_base {b['metrics']['S_base']['auroc']} | DeLong p "
              f"{b['delong_tests']['S_conv_vs_S_base']['p_value']}")
        print(f"A9  {len(a9)} genes re-derived | A10 "
              f"{len(a10_rows)} openFDA rows + {len(a10['twosides_qt_rows'])} "
              f"TWOSIDES rows | GTEx {gtex['heart_lv_source']}")
        print(f"    -> {OUT_JSON.relative_to(ROOT)}")
        print("    shipped JSON files untouched; run with --verify to compare.")
        return 0

    led = Ledger()
    verify_a8(a8, sens["A8_twosides_cohort_benchmark"], led)
    verify_a9(a9, sens["A9_cpic_alfa_population_frequencies"], led)
    verify_a10(a10, sens["A10_faers_qt_methadone_fluoxetine"], led, "A10")
    verify_a10(a10, facts["faers_qt_supplementary"], led,
               "verified_facts.faers_qt_supplementary")
    verify_gtex(gtex, facts["gtex"]["heart_lv_summary"], led, args.online)
    verify_iaf(facts["independent_action_framework"], led)

    print("=" * 70)
    print("09_twosides_cohort_and_supplementary.py --verify")
    print("=" * 70)
    for status, label, detail in led.rows:
        if status == "PASS":
            continue
        print(f"  [{status}] {label} - {detail}")
    print(f"  [PASS] x{led.n_pass} (suppressed; only FAIL/SKIP are listed above)")
    print("-" * 70)
    print(f"A8 benchmarks  : {len(BENCHMARKS)} label definitions x "
          f"{len(SCORE_COLS)} scores, rebuilt from "
          f"{SCORES_CSV.name} + {COHORT_CSV.name}")
    print(f"checks         : {led.n_pass} pass / {led.n_fail} fail / "
          f"{led.n_skip} skip")
    if led.n_fail:
        print("VERIFY FAILED")
        return 1
    print("ALL CHECKS PASSED"
          + ("" if not led.n_skip else
             f" ({led.n_skip} online-only checks skipped; use --online)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
