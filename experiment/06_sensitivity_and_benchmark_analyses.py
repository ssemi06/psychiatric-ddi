"""Stage 6: three post-hoc analyses on the frozen 1,261-pair score table.

No new external data. Reads only data/processed/pair_convergence_scores.csv
(1,261 rows, written by 03_integrate_network_score.py) and writes
experiment/sensitivity_and_audit_analyses.json.

A1  Weight sensitivity: leave-one-axis-out (4 models) + a +/-0.10 perturbation
    grid, each scored by Spearman rho against the shipped ranking and by the
    rank excursion of the three portfolio pairs.
A2  S_PK x S_PD_AOP quadrant map of all 1,261 pairs.
A3  METHADONE partner substitution: every psychiatric co-medication paired with
    METHADONE, ranked, to test whether a lower-burden alternative to FLUOXETINE
    exists inside the cohort.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
OUT = ROOT / "experiment" / "sensitivity_and_audit_analyses.json"

AXES = ["S_PK", "S_PD_AOP", "S_TX", "S_ClinPGx"]
W0 = {"S_PK": 0.25, "S_PD_AOP": 0.30, "S_TX": 0.20, "S_ClinPGx": 0.25}
def _portfolio_focus() -> list[tuple[str, str]]:
    """The three portfolio roles, read from the scored run instead of hard-coded.

    Keeping these in sync by hand is how a renamed focus pair silently turns
    into an audit of a pair the report no longer ships.
    """
    src = Path(__file__).resolve().parent / "integration_results.json"
    port = json.loads(src.read_text(encoding="utf-8"))["portfolio"]
    return [(port[k]["drug_a"], port[k]["drug_b"])
            for k in ("focus_pair_1", "focus_pair_2", "comparator_3")
            if k in port]


FOCUS = _portfolio_focus()
EXCLUDED = ("MDMA", "FLUOXETINE")
PSYCH_TRACK = "INCB x Psychiatric co-med"


def load() -> pd.DataFrame:
    df = pd.read_csv(PROC / "pair_convergence_scores.csv", encoding="utf-8-sig")
    df["pair"] = df["drug_a"] + " + " + df["drug_b"]
    return df


def score(df: pd.DataFrame, w: dict) -> pd.Series:
    return sum(df[a] * w[a] for a in AXES)


def ranks(s: pd.Series) -> pd.Series:
    """1 = highest score, average ties, same convention as the shipped table."""
    return s.rank(ascending=False, method="average")


def pair_rank(df: pd.DataFrame, r: pd.Series, a: str, b: str) -> float:
    m = (df["drug_a"] == a) & (df["drug_b"] == b)
    if not m.any():
        m = (df["drug_a"] == b) & (df["drug_b"] == a)
    return float(r[m].iloc[0])


# --------------------------------------------------------------------------- #
# A1
# --------------------------------------------------------------------------- #
def weight_sensitivity(df: pd.DataFrame) -> dict:
    base_score = score(df, W0)
    base_rank = ranks(base_score)
    # sanity: the recomputed ranking must reproduce the shipped `rank` column
    shipped = spearmanr(base_rank, df["rank"]).statistic

    models = []

    def add(name, kind, w):
        r = ranks(score(df, w))
        rho = float(spearmanr(base_rank, r).statistic)
        top50_base = set(df.index[base_rank <= 50])
        top50_new = set(df.index[r <= 50])
        models.append({
            "model": name,
            "kind": kind,
            "weights": {k: round(v, 4) for k, v in w.items()},
            "spearman_vs_shipped": round(rho, 4),
            "kendall_free_top50_overlap": len(top50_base & top50_new),
            "top50_jaccard": round(len(top50_base & top50_new)
                                   / len(top50_base | top50_new), 4),
            "focus_ranks": {f"{a} + {b}": int(round(pair_rank(df, r, a, b)))
                            for a, b in FOCUS},
            "excluded_pair_rank": int(round(pair_rank(df, r, *EXCLUDED))),
        })

    # leave-one-axis-out: drop an axis, renormalise the remaining three to 1.0
    for drop in AXES:
        keep = [a for a in AXES if a != drop]
        tot = sum(W0[a] for a in keep)
        w = {a: (0.0 if a == drop else W0[a] / tot) for a in AXES}
        add(f"LOAO-{drop}", "loao", w)

    # +/-0.10 and +/-0.05 grid: shift one axis, compensate proportionally
    for ax in AXES:
        for d in (-0.10, -0.05, 0.05, 0.10):
            new = W0[ax] + d
            if new < 0.0 or new > 1.0:
                continue
            others = [a for a in AXES if a != ax]
            tot = sum(W0[a] for a in others)
            w = {ax: new}
            for a in others:
                w[a] = W0[a] * (1.0 - new) / tot
            add(f"{ax}{d:+.2f}", "grid", w)

    rhos = [m["spearman_vs_shipped"] for m in models]
    loao = [m for m in models if m["kind"] == "loao"]
    grid = [m for m in models if m["kind"] == "grid"]

    def excursion(subset, key):
        vals = [m["focus_ranks"][key] for m in subset]
        shipped_r = int(round(pair_rank(df, base_rank, *key.split(" + "))))
        return {"shipped": shipped_r, "min": min(vals), "max": max(vals),
                "span": max(vals) - min(vals)}

    return {
        "recompute_check_spearman_vs_shipped_rank_column": round(float(shipped), 6),
        "baseline_weights": W0,
        "n_models": len(models),
        "n_loao": len(loao),
        "n_grid": len(grid),
        "spearman_min": round(min(rhos), 4),
        "spearman_max": round(max(rhos), 4),
        "spearman_mean": round(float(np.mean(rhos)), 4),
        "spearman_min_loao": round(min(m["spearman_vs_shipped"] for m in loao), 4),
        "spearman_min_grid": round(min(m["spearman_vs_shipped"] for m in grid), 4),
        "least_robust_model": min(models, key=lambda m: m["spearman_vs_shipped"])["model"],
        "focus_rank_excursion_all_models": {
            f"{a} + {b}": excursion(models, f"{a} + {b}") for a, b in FOCUS},
        "focus_rank_excursion_grid_only": {
            f"{a} + {b}": excursion(grid, f"{a} + {b}") for a, b in FOCUS},
        "focus_rank_excursion_loao_only": {
            f"{a} + {b}": excursion(loao, f"{a} + {b}") for a, b in FOCUS},
        "models": models,
    }


# --------------------------------------------------------------------------- #
# A2
# --------------------------------------------------------------------------- #
def quadrants(df: pd.DataFrame) -> dict:
    pd_med = float(df["S_PD_AOP"].median())
    pd_pos = df["S_PD_AOP"] > 0
    pk_pos = df["S_PK"] > 0

    def cell(pk, pdx):
        return int(((pk_pos == pk) & (pdx)).sum())

    # primary split: PK > 0 vs PK == 0 ; PD > median vs PD <= median
    pd_hi = df["S_PD_AOP"] > pd_med
    counts_med = {
        "Q1_PKpos_PDhigh": cell(True, pd_hi),
        "Q2_PKzero_PDhigh": cell(False, pd_hi),
        "Q3_PKpos_PDlow": cell(True, ~pd_hi),
        "Q4_PKzero_PDlow": cell(False, ~pd_hi),
    }
    counts_zero = {
        "Q1_PKpos_PDpos": cell(True, pd_pos),
        "Q2_PKzero_PDpos": cell(False, pd_pos),
        "Q3_PKpos_PDzero": cell(True, ~pd_pos),
        "Q4_PKzero_PDzero": cell(False, ~pd_pos),
    }

    def locate(a, b):
        m = (df["drug_a"] == a) & (df["drug_b"] == b)
        if not m.any():
            m = (df["drug_a"] == b) & (df["drug_b"] == a)
        row = df[m].iloc[0]
        q_med = ("Q1_PKpos_PDhigh" if row.S_PK > 0 and row.S_PD_AOP > pd_med else
                 "Q2_PKzero_PDhigh" if row.S_PD_AOP > pd_med else
                 "Q3_PKpos_PDlow" if row.S_PK > 0 else "Q4_PKzero_PDlow")
        q_zero = ("Q1_PKpos_PDpos" if row.S_PK > 0 and row.S_PD_AOP > 0 else
                  "Q2_PKzero_PDpos" if row.S_PD_AOP > 0 else
                  "Q3_PKpos_PDzero" if row.S_PK > 0 else "Q4_PKzero_PDzero")
        return {"S_PK": round(float(row.S_PK), 3),
                "S_PD_AOP": round(float(row.S_PD_AOP), 3),
                "S_conv": round(float(row.S_conv), 3),
                "rank": int(row["rank"]),
                "quadrant_median_split": q_med,
                "quadrant_zero_split": q_zero}

    placed = {f"{a} + {b}": locate(a, b) for a, b in FOCUS}
    placed[f"{EXCLUDED[0]} + {EXCLUDED[1]}"] = locate(*EXCLUDED)

    # separation evidence: mean S_conv per quadrant (zero split)
    mean_conv = {}
    for name, mask in [
        ("Q1_PKpos_PDpos", pk_pos & pd_pos),
        ("Q2_PKzero_PDpos", ~pk_pos & pd_pos),
        ("Q3_PKpos_PDzero", pk_pos & ~pd_pos),
        ("Q4_PKzero_PDzero", ~pk_pos & ~pd_pos),
    ]:
        sub = df[mask]
        mean_conv[name] = {
            "n": int(len(sub)),
            "mean_S_conv": round(float(sub["S_conv"].mean()), 3) if len(sub) else None,
            "median_rank": int(sub["rank"].median()) if len(sub) else None,
            "n_in_top50": int((sub["rank"] <= 50).sum()),
        }

    return {
        "n_pairs": int(len(df)),
        "S_PD_AOP_median": round(pd_med, 4),
        "n_PK_positive": int(pk_pos.sum()),
        "n_PK_zero": int((~pk_pos).sum()),
        "n_PD_positive": int(pd_pos.sum()),
        "n_PD_zero": int((~pd_pos).sum()),
        "counts_median_split": counts_med,
        "counts_zero_split": counts_zero,
        "quadrant_profile_zero_split": mean_conv,
        "top50_share_of_Q1_pct": round(
            100.0 * mean_conv["Q1_PKpos_PDpos"]["n_in_top50"] / 50.0, 1),
        "pair_locations": placed,
    }


# --------------------------------------------------------------------------- #
# A3
# --------------------------------------------------------------------------- #
def methadone_partners(df: pd.DataFrame) -> dict:
    m = ((df["drug_a"] == "METHADONE") | (df["drug_b"] == "METHADONE")) \
        & (df["track"] == PSYCH_TRACK)
    sub = df[m].copy()
    sub["partner"] = np.where(sub["drug_a"] == "METHADONE",
                              sub["drug_b"], sub["drug_a"])
    sub = sub.sort_values("rank")
    cols = ["partner", "rank", "S_PK", "S_PD_AOP", "S_TX", "S_ClinPGx",
            "S_conv", "shared_pgx_genes_unique", "shared_pgx_gene_list",
            "pk_detail", "interaction_class"]
    rows = []
    for _, r in sub[cols].iterrows():
        rows.append({
            "partner": r.partner,
            "rank": int(r["rank"]),
            "S_PK": round(float(r.S_PK), 3),
            "S_PD_AOP": round(float(r.S_PD_AOP), 3),
            "S_TX": round(float(r.S_TX), 3),
            "S_ClinPGx": round(float(r.S_ClinPGx), 3),
            "S_conv": round(float(r.S_conv), 3),
            "shared_pgx_genes": int(r.shared_pgx_genes_unique),
            "shared_pgx_gene_list": "" if pd.isna(r.shared_pgx_gene_list) else str(r.shared_pgx_gene_list),
            "has_cyp_pk_edge": bool(isinstance(r.pk_detail, str) and r.pk_detail.strip()),
            "interaction_class": r.interaction_class,
        })

    flx = next(x for x in rows if x["partner"] == "FLUOXETINE")
    lower_all3 = [x for x in rows
                  if x["S_PK"] < flx["S_PK"]
                  and x["S_PD_AOP"] < flx["S_PD_AOP"]
                  and x["S_ClinPGx"] < flx["S_ClinPGx"]]
    pk_free = [x for x in rows if x["S_PK"] == 0.0]
    pk_free_low_pgx = [x for x in pk_free if x["S_ClinPGx"] < flx["S_ClinPGx"]]
    best_alt = min(lower_all3, key=lambda x: x["S_conv"]) if lower_all3 else None

    return {
        "n_methadone_psych_partners": len(rows),
        "fluoxetine_reference": flx,
        "n_lower_on_PK_PD_and_PGx": len(lower_all3),
        "n_PK_free_partners": len(pk_free),
        "n_PK_free_and_lower_PGx": len(pk_free_low_pgx),
        "pct_PK_free": round(100.0 * len(pk_free) / len(rows), 1),
        "lowest_burden_alternative": best_alt,
        "S_conv_drop_vs_fluoxetine": (round(flx["S_conv"] - best_alt["S_conv"], 3)
                                      if best_alt else None),
        "rank_drop_vs_fluoxetine": (best_alt["rank"] - flx["rank"]
                                    if best_alt else None),
        "partners": rows,
    }


def main() -> None:
    df = load()
    assert len(df) > 0, len(df)
    res = {
        "source_table": "data/processed/pair_convergence_scores.csv",
        "n_pairs": int(len(df)),
        "no_new_external_data": True,
        "A1_weight_sensitivity": weight_sensitivity(df),
        "A2_pk_pd_quadrants": quadrants(df),
        "A3_methadone_partner_alternatives": methadone_partners(df),
    }
    OUT.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    # Lock Stage-6 robustness summaries into experiment/verified_facts.json
    vf_p = ROOT / "experiment" / "verified_facts.json"
    if vf_p.exists():
        vf = json.loads(vf_p.read_text(encoding="utf-8"))
        a1 = res["A1_weight_sensitivity"]
        a2 = res["A2_pk_pd_quadrants"]
        a3 = res["A3_methadone_partner_alternatives"]
        esc = next((x for x in a3["partners"] if x["partner"] == "ESCITALOPRAM"), None)
        ser = next((x for x in a3["partners"] if x["partner"] == "SERTRALINE"), None)
        vf.setdefault("robustness", {})
        vf["robustness"]["weight_sensitivity"] = {
            "source": "experiment/06_sensitivity_and_benchmark_analyses.py (A1)",
            "baseline_weights": a1["baseline_weights"],
            "n_models": a1["n_models"],
            "n_loao": a1["n_loao"],
            "n_grid": a1["n_grid"],
            "recompute_check_spearman": a1["recompute_check_spearman_vs_shipped_rank_column"],
            "spearman_min": a1["spearman_min"],
            "spearman_max": a1["spearman_max"],
            "spearman_min_loao": a1["spearman_min_loao"],
            "spearman_min_grid": a1["spearman_min_grid"],
            "least_robust_model": a1["least_robust_model"],
            "focus_rank_excursion_all_models": a1["focus_rank_excursion_all_models"],
            "focus_rank_excursion_grid_only": a1["focus_rank_excursion_grid_only"],
            "focus_rank_excursion_loao_only": a1["focus_rank_excursion_loao_only"],
            "loao_models": [m for m in a1["models"] if m["kind"] == "loao"],
        }
        vf["robustness"]["pk_pd_quadrants"] = {
            "source": "experiment/06_sensitivity_and_benchmark_analyses.py (A2)",
            "n_pairs": a2["n_pairs"],
            "S_PD_AOP_median": a2["S_PD_AOP_median"],
            "counts_zero_split": a2["counts_zero_split"],
            "counts_median_split": a2["counts_median_split"],
            "quadrant_profile_zero_split": a2["quadrant_profile_zero_split"],
            "top50_in_PK_and_PD_positive_quadrant": a2["quadrant_profile_zero_split"]["Q1_PKpos_PDpos"]["n_in_top50"],
            "top50_share_of_Q1_pct": a2["top50_share_of_Q1_pct"],
            "pair_locations": a2["pair_locations"],
        }
        vf["robustness"]["methadone_partner_alternatives"] = {
            "source": "experiment/06_sensitivity_and_benchmark_analyses.py (A3)",
            "n_methadone_psych_partners": a3["n_methadone_psych_partners"],
            "fluoxetine_reference": a3["fluoxetine_reference"],
            "n_lower_on_PK_PD_and_PGx": a3["n_lower_on_PK_PD_and_PGx"],
            "n_PK_free_partners": a3["n_PK_free_partners"],
            "pct_PK_free": a3["pct_PK_free"],
            "lowest_burden_alternative": a3["lowest_burden_alternative"],
            "escitalopram": esc,
            "sertraline": ser,
            "S_conv_drop_vs_fluoxetine": a3["S_conv_drop_vs_fluoxetine"],
            "rank_drop_vs_fluoxetine": a3["rank_drop_vs_fluoxetine"],
        }
        vf_p.write_text(json.dumps(vf, indent=2, ensure_ascii=False), encoding="utf-8")

    a1, a2, a3 = (res["A1_weight_sensitivity"], res["A2_pk_pd_quadrants"],
                  res["A3_methadone_partner_alternatives"])
    print(f"A1  {a1['n_models']} models | rho {a1['spearman_min']}-{a1['spearman_max']} "
          f"(min LOAO {a1['spearman_min_loao']}, min grid {a1['spearman_min_grid']}, "
          f"worst {a1['least_robust_model']}) | recompute check "
          f"{a1['recompute_check_spearman_vs_shipped_rank_column']}")
    for k, v in a1["focus_rank_excursion_all_models"].items():
        print(f"    {k}: shipped {v['shipped']}, range {v['min']}-{v['max']} (span {v['span']})")
    print(f"A2  median S_PD_AOP {a2['S_PD_AOP_median']} | zero-split {a2['counts_zero_split']}")
    print(f"    median-split {a2['counts_median_split']}")
    for k, v in a2["quadrant_profile_zero_split"].items():
        print(f"    {k}: n={v['n']} mean S_conv={v['mean_S_conv']} median rank={v['median_rank']} top50={v['n_in_top50']}")
    for k, v in a2["pair_locations"].items():
        print(f"    {k}: {v['quadrant_zero_split']} / {v['quadrant_median_split']} rank {v['rank']}")
    print(f"A3  {a3['n_methadone_psych_partners']} METHADONE psych partners | "
          f"FLUOXETINE rank {a3['fluoxetine_reference']['rank']} S_conv {a3['fluoxetine_reference']['S_conv']}")
    print(f"    lower on PK+PD+PGx: {a3['n_lower_on_PK_PD_and_PGx']} | PK-free: {a3['n_PK_free_partners']} "
          f"({a3['pct_PK_free']}%) | best alt {a3['lowest_burden_alternative']}")
    print(f"    -> sensitivity_and_audit_analyses.json")


if __name__ == "__main__":
    main()
