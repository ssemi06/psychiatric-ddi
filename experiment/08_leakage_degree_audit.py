"""Stage 8: two statistical audits of the frozen 1,261-pair score table, plus the
Open Targets background sensitivity check behind one errata sentence.

No new external data is collected. The score-side audits read only
data/processed/pair_convergence_scores.csv (1,261 rows, written by
03_integrate_network_score.py). The background check reads only the three
already-collected tables that built the 64-gene network
(chem_target_edges.csv, string_ppi_edges.csv, geo_neurotox_deg_significant.csv)
and opentargets_psych_genes.csv. Results are merged into
experiment/sensitivity_and_audit_analyses.json under A5/A6/A7.

A5  Stage-1 FAERS leakage control. The shipped S_ClinPGx is
        norm((0.40/0.75)*norm(shared_pgx_genes_unique)
           + (0.35/0.75)*norm(psych_mean_score * psych_network_genes))
    with no FAERS term at all: FAERS is reserved for the independent post-hoc
    validation in Stage 2, so scoring with it would make that check circular,
    and faers_log_couse is non-zero on only a handful of pairs, which also
    scored the cohort asymmetrically. This audit quantifies what that exclusion
    costs by re-adding the term under the earlier 0.40/0.35/0.25 weighting and
    comparing the whole-cohort Spearman, the Top-50 membership and the three
    portfolio ranks against the shipped, FAERS-free ranking.

A6  Target-degree confounding control. S_conv could be a proxy for how well
    studied the two drugs are. OLS
        S_conv ~ log1p(n_targets_a) + log1p(n_targets_b)
                 + log1p(n_targets_a):log1p(n_targets_b)
    is fitted over all 1,261 pairs and the ranking is recomputed on the
    residuals; the degree-free ranking is compared with the shipped one, with
    the raw degree product, and with a percentile-normalised alternative.

A7  Open Targets background sensitivity. Of the 64 network genes, how many come
    from the pharmacologically pre-declared CNS/PK panel of
    01_collect_databases.py? The enrichment test is refitted against that panel
    as the background instead of the 19,500 protein-coding universe.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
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


# The three shipped portfolio roles, plus FENTANYL + MIDAZOLAM: that pair led
# the Yellow x Green track only while the FAERS co-use term was inside
# S_ClinPGx, so its rank is the clearest single measure of what removing the
# leakage changed. It is listed explicitly even though it is no longer shipped.
FOCUS = _portfolio_focus()
if ("FENTANYL", "MIDAZOLAM") not in FOCUS:
    FOCUS.append(("FENTANYL", "MIDAZOLAM"))

# Shipped S_ClinPGx sub-weights (03_integrate_network_score.py): FAERS-free,
# renormalised over 0.75. CLIN_W_LEGACY is the earlier FAERS-carrying weighting,
# retained only to quantify what removing the term changed.
CLIN_W = {"pgx": 0.40 / 0.75, "psych": 0.35 / 0.75}
CLIN_W_LEGACY = {"pgx": 0.40, "psych": 0.35, "faers": 0.25}

# the pharmacologically pre-declared gene universe of 01_collect_databases.py
PD_GENES = ["OPRM1", "OPRK1", "OPRD1", "SLC6A4", "SLC6A3", "SLC6A2", "SLC18A2",
            "DRD1", "DRD2", "DRD3", "HTR1A", "HTR2A", "HTR2C", "CHRNA4",
            "GABRA1", "GABRA2", "GABRA3", "GABRA5", "GABRB2", "GABRG2",
            "GRIN1", "GRIN2B", "KCNH2", "TAAR1", "SIGMAR1", "CNR1", "ADRA1A",
            "HRH1", "CHRM1", "MAOA", "MAOB", "TH", "COMT", "BDNF", "CASP3",
            "GFAP", "TNF", "IL1B", "IL6", "NFE2L2", "HSPA5", "DDIT3", "FOS",
            "JUN", "NR4A1", "ARC", "HMOX1", "SOD1", "SOD2", "NOS1", "NOS2"]
PK_GENES = ["CYP2D6", "CYP3A4", "CYP3A5", "CYP2B6", "CYP2C19", "CYP2C9",
            "CYP1A2", "UGT2B7", "UGT1A1", "ABCB1", "CES1", "SLC22A1"]
PANEL = set(PD_GENES + PK_GENES)
PROTEIN_CODING_BG = 19_500
OT_CUT = 0.3
# the network seed is the shipped portfolio's two focus pairs, exactly as
# 04_pgx_psych_faers_audit.py builds it, so A7 refits the same gene set
NETWORK_DRUGS = sorted({d for a, b in _portfolio_focus()[:2] for d in (a, b)})


def rd(name: str) -> pd.DataFrame:
    p = PROC / name
    return pd.read_csv(p, encoding="utf-8-sig") if p.exists() else pd.DataFrame()


def load() -> pd.DataFrame:
    df = rd("pair_convergence_scores.csv")
    df["pair"] = df["drug_a"] + " + " + df["drug_b"]
    return df


def norm(s: pd.Series) -> pd.Series:
    s = pd.to_numeric(s, errors="coerce").fillna(0.0)
    mx = s.max()
    return (s / mx * 100.0) if mx > 0 else s * 0.0


def ranks(s: pd.Series) -> pd.Series:
    return s.rank(ascending=False, method="average")


def pair_rank(df: pd.DataFrame, r: pd.Series, a: str, b: str) -> int:
    m = (df["drug_a"] == a) & (df["drug_b"] == b)
    if not m.any():
        m = (df["drug_a"] == b) & (df["drug_b"] == a)
    return int(round(float(r[m].iloc[0])))


# --------------------------------------------------------------------------- #
# A4: Stage-1 FAERS leakage ablation
# --------------------------------------------------------------------------- #
def faers_leakage_ablation(df: pd.DataFrame) -> dict:
    """Quantify the cost of keeping FAERS out of Stage-1 scoring.

    `shipped` is the FAERS-free S_ClinPGx that 03 actually writes; `ablated`
    here is the counterfactual in which the 0.25*norm(faers_log_couse) term is
    put back under the earlier 0.40/0.35/0.25 weighting. Spearman and Top-50
    overlap are symmetric, so the comparison reads the same in either
    direction; the per-pair rank fields are signed as
    (FAERS-carrying rank) - (shipped FAERS-free rank).
    """
    t_pgx = norm(df.shared_pgx_genes_unique)
    t_psych = norm(df.psych_mean_score * df.psych_network_genes)
    t_faers = norm(df.faers_log_couse)

    # reproduce the shipped, FAERS-free S_ClinPGx from its two sub-terms
    clin_shipped = norm(CLIN_W["pgx"] * t_pgx + CLIN_W["psych"] * t_psych)
    repro = float(spearmanr(clin_shipped, df.S_ClinPGx).statistic)
    max_abs_dev = float((clin_shipped - df.S_ClinPGx).abs().max())

    # counterfactual: put the FAERS co-use term back (legacy 0.40/0.35/0.25)
    clin_abl = norm(CLIN_W_LEGACY["pgx"] * t_pgx + CLIN_W_LEGACY["psych"] * t_psych
                    + CLIN_W_LEGACY["faers"] * t_faers)
    conv_abl = (W0["S_PK"] * df.S_PK + W0["S_PD_AOP"] * df.S_PD_AOP
                + W0["S_TX"] * df.S_TX + W0["S_ClinPGx"] * clin_abl)

    r_ship = ranks(df.S_conv)
    r_abl = ranks(conv_abl)
    rho_conv = float(spearmanr(df.S_conv, conv_abl).statistic)
    rho_rank = float(spearmanr(r_ship, r_abl).statistic)
    rho_clin = float(spearmanr(df.S_ClinPGx, clin_abl).statistic)
    top50_ship = set(df.index[r_ship <= 50])
    top50_abl = set(df.index[r_abl <= 50])

    nz = df.faers_log_couse != 0
    carriers = [{"pair": p, "faers_log_couse": float(v), "faers_ae": ae,
                 "shipped_rank": int(round(float(r_ship[i]))),
                 "ablated_rank": int(round(float(r_abl[i])))}
                for i, p, v, ae in zip(df.index[nz], df.pair[nz],
                                       df.faers_log_couse[nz], df.faers_ae[nz])]
    carriers.sort(key=lambda d: -d["faers_log_couse"])

    focus = {}
    for a, b in FOCUS:
        key = f"{a} + {b}"
        rs, ra = pair_rank(df, r_ship, a, b), pair_rank(df, r_abl, a, b)
        m = (df.drug_a == a) & (df.drug_b == b)
        focus[key] = {
            "shipped_rank": rs,
            "ablated_rank": ra,
            "rank_change": ra - rs,
            "carries_faers_term": bool(float(df.faers_log_couse[m].iloc[0]) != 0),
            "shipped_S_ClinPGx": round(float(df.S_ClinPGx[m].iloc[0]), 3),
            "ablated_S_ClinPGx": round(float(clin_abl[m].iloc[0]), 3),
            "shipped_S_conv": round(float(df.S_conv[m].iloc[0]), 3),
            "ablated_S_conv": round(float(conv_abl[m].iloc[0]), 3),
        }

    return {
        "design": (f"the shipped S_ClinPGx carries no FAERS term (sub-weights "
                   f"renormalised to 0.40/0.75 and 0.35/0.75); this audit re-adds "
                   f"0.25*norm(faers_log_couse) under the earlier 0.40/0.35/0.25 "
                   f"weighting and re-scores all {len(df)} pairs"),
        "shipped_subweights": {"shared_pgx_genes": round(CLIN_W["pgx"], 4),
                               "psych_network": round(CLIN_W["psych"], 4),
                               "faers_log_couse": 0.0},
        "counterfactual_subweights": CLIN_W_LEGACY,
        "renormalised_subweights": {"shared_pgx_genes": round(CLIN_W["pgx"], 4),
                                    "psych_network": round(CLIN_W["psych"], 4)},
        "reconstruction_check_spearman_vs_shipped_S_ClinPGx": round(repro, 6),
        "reconstruction_check_max_abs_deviation": round(max_abs_dev, 4),
        "n_pairs_with_nonzero_faers_term": int(nz.sum()),
        "pct_pairs_with_nonzero_faers_term": round(100.0 * nz.sum() / len(df), 2),
        "spearman_S_conv_shipped_vs_ablated": round(rho_conv, 4),
        "spearman_rank_shipped_vs_ablated": round(rho_rank, 4),
        "spearman_S_ClinPGx_shipped_vs_ablated": round(rho_clin, 4),
        "top50_overlap_of_50": len(top50_ship & top50_abl),
        "n_pairs_rank_unchanged": int((r_ship == r_abl).sum()),
        "max_abs_rank_change": int((r_abl - r_ship).abs().max()),
        "faers_term_carriers": carriers,
        "focus_ranks": focus,
        "reading": (f"FAERS is excluded from Stage-1 scoring, so no pair is ranked "
                    f"by the same source that validates it in Stage 2. The term "
                    f"would have been non-zero on only {int(nz.sum())} of {len(df)} "
                    f"pairs, and re-adding it leaves the cohort ordering essentially "
                    f"unchanged (Spearman {round(rho_conv, 4)}, "
                    f"{len(top50_ship & top50_abl)} of the Top-50 retained): "
                    + "; ".join(
                        f"{k} would move from its shipped rank {v['shipped_rank']} "
                        f"to {v['ablated_rank']}" for k, v in focus.items())
                    + ". The shipped selection therefore rests on prior "
                      "pharmacology and cross-MIE evidence, not on "
                      "co-reporting counts."),
    }


# --------------------------------------------------------------------------- #
# A5: target-degree confounding control
# --------------------------------------------------------------------------- #
def degree_confounding(df: pd.DataFrame) -> dict:
    la = np.log1p(df.n_targets_a.astype(float).values)
    lb = np.log1p(df.n_targets_b.astype(float).values)
    X = np.column_stack([np.ones_like(la), la, lb, la * lb])
    y = df.S_conv.astype(float).values
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    fit = X @ beta
    resid = y - fit
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - float((resid ** 2).sum()) / ss_tot
    n, k = len(y), X.shape[1]
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / (n - k)

    # per-coefficient t tests
    mse = float((resid ** 2).sum()) / (n - k)
    cov = mse * np.linalg.pinv(X.T @ X)
    se = np.sqrt(np.diag(cov))
    tvals = beta / se
    pvals = 2.0 * stats.t.sf(np.abs(tvals), df=n - k)
    names = ["intercept", "log1p(n_targets_a)", "log1p(n_targets_b)",
             "log1p(n_targets_a):log1p(n_targets_b)"]
    coefs = [{"term": nm, "beta": round(float(b), 4), "se": round(float(s), 4),
              "t": round(float(t), 3), "p_value": float(p)}
             for nm, b, s, t, p in zip(names, beta, se, tvals, pvals)]

    degree_product = (df.n_targets_a.astype(float)
                      * df.n_targets_b.astype(float)).values
    rho_raw_product = float(spearmanr(y, degree_product).statistic)
    rho_resid_product = float(spearmanr(resid, degree_product).statistic)

    # percentile-normalised alternative: each axis replaced by its within-cohort
    # percentile rank before the declared weights are applied
    pct = sum(W0[a] * df[a].rank(pct=True) * 100.0 for a in AXES)
    rho_pct = float(spearmanr(y, pct).statistic)

    r_ship = ranks(df.S_conv)
    r_resid = ranks(pd.Series(resid, index=df.index))
    r_pct = ranks(pct)
    rho_resid = float(spearmanr(r_ship, r_resid).statistic)
    top50_ship = set(df.index[r_ship <= 50])
    top50_resid = set(df.index[r_resid <= 50])
    top50_pct = set(df.index[r_pct <= 50])

    focus = {}
    for a, b in FOCUS:
        m = (df.drug_a == a) & (df.drug_b == b)
        focus[f"{a} + {b}"] = {
            "shipped_rank": pair_rank(df, r_ship, a, b),
            "degree_controlled_rank": pair_rank(df, r_resid, a, b),
            "percentile_rank": pair_rank(df, r_pct, a, b),
            "n_targets_a": int(df.n_targets_a[m].iloc[0]),
            "n_targets_b": int(df.n_targets_b[m].iloc[0]),
            "residual": round(float(resid[df.index.get_indexer(df.index[m])[0]]), 3),
        }

    zero_target = ((df.n_targets_a == 0) | (df.n_targets_b == 0))
    return {
        "design": (f"OLS S_conv ~ log1p(n_targets_a) + log1p(n_targets_b) + "
                   f"log1p(n_targets_a):log1p(n_targets_b) over all {len(df)} pairs; "
                   f"the cohort is re-ranked on the residuals"),
        "n_pairs": int(len(df)),
        "r_squared": round(r2, 4),
        "r_squared_adj": round(r2_adj, 4),
        "coefficients": coefs,
        "spearman_S_conv_vs_degree_product": round(rho_raw_product, 4),
        "spearman_residual_vs_degree_product": round(rho_resid_product, 4),
        "spearman_shipped_vs_degree_controlled_rank": round(rho_resid, 4),
        "spearman_shipped_vs_percentile_normalised": round(rho_pct, 4),
        "top50_overlap_degree_controlled_of_50": len(top50_ship & top50_resid),
        "top50_overlap_percentile_of_50": len(top50_ship & top50_pct),
        "n_pairs_with_a_zero_target_drug": int(zero_target.sum()),
        "focus_ranks": focus,
        "reading": (f"target degree is a real confounder: S_conv correlates with the raw "
                    f"degree product at Spearman {round(rho_raw_product, 4)} and OLS explains "
                    f"{round(100*r2, 2)}% of variance. Re-ranking on residuals leaves "
                    f"METHADONE + FLUOXETINE at rank {focus['METHADONE + FLUOXETINE']['degree_controlled_rank']} "
                    f"and FENTANYL + MIDAZOLAM at rank {focus['FENTANYL + MIDAZOLAM']['degree_controlled_rank']} "
                    f"(whole-cohort Spearman {round(rho_resid, 4)}, {len(top50_ship & top50_resid)}/50 Top-50 retained); "
                    f"FENTANYL + LORAZEPAM moves from {focus['FENTANYL + LORAZEPAM']['shipped_rank']} to "
                    f"{focus['FENTANYL + LORAZEPAM']['degree_controlled_rank']}. Percentile normalisation "
                    f"reproduces the shipped order at Spearman {round(rho_pct, 4)}."),
    }


# --------------------------------------------------------------------------- #
# A6: Open Targets background sensitivity
# --------------------------------------------------------------------------- #
def ot_background_sensitivity() -> dict:
    edges, stdb = rd("chem_target_edges.csv"), rd("string_ppi_edges.csv")
    geo, ot = rd("geo_neurotox_deg_significant.csv"), rd("opentargets_psych_genes.csv")
    if not len(edges) or not len(ot):
        return {}

    direct = set()
    for d in NETWORK_DRUGS:
        direct |= set(edges[(edges.inn == d) & edges.passes_10uM].gene_symbol)
    net = set(direct)
    if len(stdb):
        s = stdb[stdb.combined_score >= 700]
        net |= set(s[s.protein_a.isin(direct)].protein_b)
        net |= set(s[s.protein_b.isin(direct)].protein_a)
    if len(geo):
        net |= set(geo.human_symbol.dropna().astype(str)) - {""}
    net = {g for g in net if isinstance(g, str) and g}

    from_panel = net & PANEL
    rows = []
    for dis, grp in ot.groupby("disease"):
        dis_genes = set(grp[grp.overall_score >= OT_CUT].gene_symbol)
        K_bg, K_panel = len(dis_genes), len(dis_genes & PANEL)
        n, k = len(net), len(net & dis_genes)
        t_bg = [[k, n - k], [K_bg - k, PROTEIN_CODING_BG - K_bg - (n - k)]]
        or_bg, p_bg = stats.fisher_exact(t_bg, alternative="greater")
        # panel background: the universe is the pre-declared CNS/PK panel, so
        # both the network and the disease list are restricted to it
        n_p, k_p = len(from_panel), len(from_panel & dis_genes)
        t_p = [[k_p, n_p - k_p],
               [K_panel - k_p, len(PANEL) - K_panel - (n_p - k_p)]]
        or_p, p_p = stats.fisher_exact(t_p, alternative="greater")
        rows.append({
            "disease": dis,
            "disease_class": (str(grp["disease_class"].iloc[0])
                              if "disease_class" in grp.columns else ""),
            # overlap counts exported alongside the test statistics, so a table
            # row can quote "k of n" and its OR/p from one and the same network
            "n_network_genes": n,
            "overlap_19500_background": k,
            "disease_genes_score_ge_cut": K_bg,
            "n_network_genes_in_panel": n_p,
            "overlap_panel_background": k_p,
            "disease_genes_in_panel": K_panel,
            "odds_ratio_19500_background": (round(float(or_bg), 3)
                                            if np.isfinite(or_bg) else None),
            "p_value_19500_background": float(p_bg),
            "odds_ratio_panel_background": (round(float(or_p), 3)
                                            if np.isfinite(or_p) else None),
            "p_value_panel_background": float(p_p),
            "significant_panel_background_0.05": bool(p_p < 0.05),
        })
    rows.sort(key=lambda r: r["p_value_19500_background"])
    n_sig_panel = sum(1 for r in rows if r["significant_panel_background_0.05"])
    return {
        "design": ("refit the one-sided Fisher enrichment with the "
                   "pre-declared CNS/PK panel as the background universe "
                   "instead of the 19,500 protein-coding genes"),
        "n_network_genes": len(net),
        "n_network_genes_from_predeclared_panel": len(from_panel),
        "pct_network_genes_from_panel": round(100.0 * len(from_panel) / len(net), 1),
        "panel_size": len(PANEL),
        "n_diseases": len(rows),
        "n_significant_panel_background": n_sig_panel,
        "per_disease": rows,
        "reading": (f"{len(from_panel)} of the {len(net)} network genes "
                    f"({round(100.0 * len(from_panel) / len(net), 1)}%) are members "
                    "of the pharmacologically pre-declared CNS/PK panel, so the "
                    f"{PROTEIN_CODING_BG:,}-gene background makes the nervous-system "
                    "overlap look far rarer than it is and every odds ratio is an "
                    f"over-estimate; against the panel background {n_sig_panel} of "
                    f"the {len(rows)} disease terms stays significant at 0.05, and the "
                    "enrichment must be read as a consistency check on a "
                    "deliberately CNS-weighted panel, not as a discovery"),
    }


def main() -> None:
    df = load()
    assert len(df) > 0, len(df)
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res["A5_faers_leakage_ablation"] = faers_leakage_ablation(df)
    res["A6_target_degree_confounding"] = degree_confounding(df)
    res["A7_ot_background_sensitivity"] = ot_background_sensitivity()
    res["stage8_source"] = (
        "experiment/08_leakage_degree_audit.py; A5/A6 read only "
        "data/processed/pair_convergence_scores.csv, A7 only the four "
        "already-collected tables behind the 64-gene network; no new external data")
    OUT.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    a5, a6, a7 = (res["A5_faers_leakage_ablation"],
                  res["A6_target_degree_confounding"],
                  res["A7_ot_background_sensitivity"])
    print(f"A5  reconstruction rho {a5['reconstruction_check_spearman_vs_shipped_S_ClinPGx']} "
          f"(max dev {a5['reconstruction_check_max_abs_deviation']}) | "
          f"{a5['n_pairs_with_nonzero_faers_term']} carriers")
    print(f"    S_conv rho {a5['spearman_S_conv_shipped_vs_ablated']} | "
          f"S_ClinPGx rho {a5['spearman_S_ClinPGx_shipped_vs_ablated']} | "
          f"Top-50 {a5['top50_overlap_of_50']}/50 | max drank {a5['max_abs_rank_change']}")
    for k, v in a5["focus_ranks"].items():
        print(f"    {k}: {v['shipped_rank']} -> {v['ablated_rank']} "
              f"({v['rank_change']:+d}, carries FAERS {v['carries_faers_term']})")
    print(f"A6  R2 {a6['r_squared']} (adj {a6['r_squared_adj']}) | "
          f"S_conv~degree product rho {a6['spearman_S_conv_vs_degree_product']} "
          f"-> residual {a6['spearman_residual_vs_degree_product']}")
    print(f"    shipped vs degree-controlled rho {a6['spearman_shipped_vs_degree_controlled_rank']} "
          f"(Top-50 {a6['top50_overlap_degree_controlled_of_50']}/50) | "
          f"vs percentile rho {a6['spearman_shipped_vs_percentile_normalised']} "
          f"(Top-50 {a6['top50_overlap_percentile_of_50']}/50)")
    for k, v in a6["focus_ranks"].items():
        print(f"    {k}: shipped {v['shipped_rank']} -> degree-controlled "
              f"{v['degree_controlled_rank']} (targets {v['n_targets_a']}/{v['n_targets_b']})")
    if a7:
        print(f"A7  {a7['n_network_genes_from_predeclared_panel']}/{a7['n_network_genes']} "
              f"network genes from the {a7['panel_size']}-gene panel "
              f"({a7['pct_network_genes_from_panel']}%) | significant on panel "
              f"background {a7['n_significant_panel_background']}/{a7['n_diseases']}")
    print("    -> sensitivity_and_audit_analyses.json")


if __name__ == "__main__":
    main()
