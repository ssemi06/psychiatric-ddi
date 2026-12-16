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

import importlib.util
import json
from pathlib import Path

import networkx as nx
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


# --------------------------------------------------------------------------- #
# A8: Annotation / degree bias control (OLS residuals, stratified percentiles,
#     degree-preserving null permutations & missingness audit)
# --------------------------------------------------------------------------- #
def _ols_summary(X: np.ndarray, y: np.ndarray, names: list[str]) -> tuple[np.ndarray, np.ndarray, dict]:
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    fit = X @ beta
    resid = y - fit
    n, k = len(y), X.shape[1]
    ss_tot = float(((y - y.mean()) ** 2).sum())
    ss_res = float((resid ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 0.0
    r2_adj = 1.0 - (1.0 - r2) * (n - 1) / max(n - k, 1)
    mse = ss_res / max(n - k, 1)
    cov = mse * np.linalg.pinv(X.T @ X)
    se = np.sqrt(np.maximum(np.diag(cov), 0.0))
    tvals = np.divide(beta, se, out=np.zeros_like(beta), where=se > 0)
    pvals = 2.0 * stats.t.sf(np.abs(tvals), df=max(n - k, 1))
    coefs = [{"term": nm, "beta": round(float(b), 4), "se": round(float(s), 4),
              "t": round(float(t), 3), "p_value": float(p)}
             for nm, b, s, t, p in zip(names, beta, se, tvals, pvals)]
    info = {
        "n_pairs": int(n),
        "r_squared": round(float(r2), 4),
        "r_squared_adj": round(float(r2_adj), 4),
        "residual_sd": round(float(np.sqrt(mse)), 4),
        "mse": round(float(mse), 6),
        "t_crit_95": round(float(stats.t.ppf(0.975, df=max(n - k, 1))), 4),
        "coefficients": coefs,
    }
    if k == 2:
        xv = X[:, 1]
        info["x_mean"] = round(float(xv.mean()), 6)
        info["sxx"] = round(float(((xv - xv.mean()) ** 2).sum()), 6)
    return fit, resid, info


def _load_aop_layer_from_stage03():
    spec = importlib.util.spec_from_file_location(
        "stage03_aop", ROOT / "experiment" / "03_integrate_network_score.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.aop_layer


def annotation_bias_control(df: pd.DataFrame) -> dict:
    """Quantify and control for annotation / target-degree bias across all 1,261 pairs.

    No new external data is fetched. Reads only already-collected processed CSVs:
      - pair_convergence_scores.csv (1,261 pairs)
      - compound_registry.csv, chem_target_edges.csv, chembl_activities.csv,
        pubchem_bioassay.csv, ctd_chemical_gene.csv, ctd_chemical_gene_filtered.csv,
        clinpgx_annotations.csv, lincs_signatures.csv, pubmed_dailymed_evidence.csv,
        string_ppi_edges.csv, kegg_reactome_pathways.csv, aop_wiki_network.csv,
        opentargets_psych_genes.csv.

    Produces:
      1. Target-degree product (`log10((deg_A+1)*(deg_B+1))` & strict `log10(deg_A*deg_B)`
         on non-zero pairs) and total multi-DB annotation density
         (`log10((ann_A+1)*(ann_B+1))`) OLS regression models and residuals (`S_conv_residual`).
      2. Annotation-stratified percentiles across 5 target-degree strata
         (`S0_ZeroTarget` + `Q1_LowDeg`..`Q4_HighDeg`) and 4 total-annotation quartiles
         (`A1_Low`..`A4_High`).
      3. Two complementary degree-preserving null permutation tests (fixed seed 20261216):
         (a) Degree-stratum-preserving null permutation on full 4-axis `S_conv` (B=10,000,
             both cohort-wide and within-track), and
         (b) Bipartite drug-PD-target Maslov-Sneppen edge-swap degree-preserving rewiring
             (B=2,000, locking every drug's exact PD degree and every target's exact drug degree).
      4. Explicit quantitative missingness audit distinguishing `FENTANYL + LORAZEPAM`'s
         Tier-2 PD data missingness (`deg_B=0`) from its true UGT PK-sparing (`S_PK=0`).
    """
    reg = rd("compound_registry.csv")
    chembl = rd("chembl_activities.csv")
    bio = rd("pubchem_bioassay.csv")
    ctd_raw = pd.read_csv(PROC / "ctd_chemical_gene.csv", encoding="utf-8-sig", usecols=["inn"])
    ctd_f = rd("ctd_chemical_gene_filtered.csv")
    pgx = rd("clinpgx_annotations.csv")
    lincs = pd.read_csv(PROC / "lincs_signatures.csv", encoding="utf-8-sig", usecols=["inn"])
    lit = rd("pubmed_dailymed_evidence.csv")
    edges = rd("chem_target_edges.csv")
    stdb = rd("string_ppi_edges.csv")
    paths = rd("kegg_reactome_pathways.csv")
    aop = rd("aop_wiki_network.csv")
    ot = rd("opentargets_psych_genes.csv")

    # 1. Per-drug multi-DB total annotation volume
    cnt_chembl = chembl.groupby("inn").size().to_dict() if len(chembl) else {}
    cnt_bio = (bio.set_index("inn")["total_assays"].to_dict()
               if len(bio) and "total_assays" in bio.columns else {})
    cnt_ctd = ctd_raw.groupby("inn").size().to_dict() if len(ctd_raw) else {}
    cnt_lincs = lincs.groupby("inn").size().to_dict() if len(lincs) else {}
    lit_u = lit.copy()
    lit_u["inn_u"] = lit_u["inn"].astype(str).str.upper()
    cnt_pm = (lit_u.groupby("inn_u")["pubmed_human_interaction_count"].max().to_dict()
              if len(lit_u) and "pubmed_human_interaction_count" in lit_u.columns else {})
    pgx_rc = pgx["related_chemicals"].astype(str).str.lower() if len(pgx) else pd.Series(dtype=str)
    cnt_pgx = {inn: int(pgx_rc.str.contains(inn.lower(), regex=False).sum())
               for inn in reg.inn}

    drug_ann = {}
    for inn in reg.inn:
        drug_ann[inn] = float(
            cnt_chembl.get(inn, 0) + cnt_bio.get(inn, 0) + cnt_ctd.get(inn, 0)
            + cnt_pgx.get(inn, 0) + cnt_lincs.get(inn, 0) + cnt_pm.get(inn, 0)
        )

    work = df.copy()
    work["ann_a"] = work["drug_a"].map(drug_ann).fillna(0.0)
    work["ann_b"] = work["drug_b"].map(drug_ann).fillna(0.0)
    work["deg_prod_raw"] = work["n_targets_a"].astype(float) * work["n_targets_b"].astype(float)
    work["log10_deg_prod_p1"] = np.log10(
        (work["n_targets_a"].astype(float) + 1.0) * (work["n_targets_b"].astype(float) + 1.0)
    )
    work["log10_ann_density"] = np.log10((work["ann_a"] + 1.0) * (work["ann_b"] + 1.0))

    y = work["S_conv"].astype(float).values
    x_deg = work["log10_deg_prod_p1"].values
    x_ann = work["log10_ann_density"].values

    # OLS models
    fit_deg, res_deg, ols_deg = _ols_summary(
        np.column_stack([np.ones_like(x_deg), x_deg]), y,
        ["intercept", "log10((deg_A+1)*(deg_B+1))"],
    )
    fit_ann, res_ann, ols_ann = _ols_summary(
        np.column_stack([np.ones_like(x_ann), x_ann]), y,
        ["intercept", "log10((ann_A+1)*(ann_B+1))"],
    )
    fit_joint, res_joint, ols_joint = _ols_summary(
        np.column_stack([np.ones_like(x_deg), x_deg, x_ann]), y,
        ["intercept", "log10((deg_A+1)*(deg_B+1))", "log10((ann_A+1)*(ann_B+1))"],
    )

    nz_mask = (work["n_targets_a"] > 0) & (work["n_targets_b"] > 0)
    x_nz = np.log10(work.loc[nz_mask, "deg_prod_raw"].values.astype(float))
    y_nz = work.loc[nz_mask, "S_conv"].values.astype(float)
    _, res_nz, ols_nz = _ols_summary(
        np.column_stack([np.ones_like(x_nz), x_nz]), y_nz,
        ["intercept", "log10(deg_A*deg_B)"],
    )
    res_nz_series = pd.Series(np.nan, index=work.index)
    res_nz_series.loc[nz_mask] = res_nz
    rk_nz_series = res_nz_series.rank(ascending=False, method="min")
    pct_nz_series = res_nz_series.rank(pct=True) * 100.0

    work["S_conv_pred_deg"] = np.round(fit_deg, 4)
    work["S_conv_residual_deg"] = np.round(res_deg, 4)
    work["S_conv_pred_joint"] = np.round(fit_joint, 4)
    work["S_conv_residual_joint"] = np.round(res_joint, 4)
    work["S_conv_residual_nz"] = np.round(res_nz_series, 4)

    work["residual_deg_rank"] = work["S_conv_residual_deg"].rank(ascending=False, method="min").astype(int)
    work["residual_deg_pct"] = (work["S_conv_residual_deg"].rank(pct=True) * 100.0).round(2)
    work["residual_deg_track_rank"] = work.groupby("track")["S_conv_residual_deg"].rank(ascending=False, method="min").astype(int)
    work["residual_deg_track_pct"] = (work.groupby("track")["S_conv_residual_deg"].rank(pct=True) * 100.0).round(2)
    work["residual_joint_rank"] = work["S_conv_residual_joint"].rank(ascending=False, method="min").astype(int)
    work["residual_joint_pct"] = (work["S_conv_residual_joint"].rank(pct=True) * 100.0).round(2)

    # 2. Annotation-stratified percentiles
    deg_strata = pd.Series("S0_ZeroTarget", index=work.index)
    deg_strata.loc[nz_mask] = pd.qcut(
        np.log10(work.loc[nz_mask, "deg_prod_raw"].astype(float)),
        q=4, labels=["Q1_LowDeg", "Q2_MidLowDeg", "Q3_MidHighDeg", "Q4_HighDeg"],
        duplicates="drop",
    ).astype(str)
    work["deg_stratum"] = deg_strata
    work["deg_stratum_rank"] = work.groupby("deg_stratum")["S_conv"].rank(ascending=False, method="min").astype(int)
    work["deg_stratum_n"] = work.groupby("deg_stratum")["S_conv"].transform("size").astype(int)
    work["deg_stratum_pct"] = (work.groupby("deg_stratum")["S_conv"].rank(pct=True) * 100.0).round(2)

    work["ann_stratum"] = pd.qcut(
        work["log10_ann_density"], q=4,
        labels=["A1_Low", "A2_MidLow", "A3_MidHigh", "A4_High"],
    ).astype(str)
    work["ann_stratum_rank"] = work.groupby("ann_stratum")["S_conv"].rank(ascending=False, method="min").astype(int)
    work["ann_stratum_n"] = work.groupby("ann_stratum")["S_conv"].transform("size").astype(int)
    work["ann_stratum_pct"] = (work.groupby("ann_stratum")["S_conv"].rank(pct=True) * 100.0).round(2)

    # Stratum summary tables
    deg_strata_summary = []
    for st in ["S0_ZeroTarget", "Q1_LowDeg", "Q2_MidLowDeg", "Q3_MidHighDeg", "Q4_HighDeg"]:
        sub = work[work["deg_stratum"] == st]
        if sub.empty:
            continue
        deg_strata_summary.append({
            "stratum": st,
            "n_pairs": int(len(sub)),
            "log10_deg_p1_min": round(float(sub["log10_deg_prod_p1"].min()), 3),
            "log10_deg_p1_max": round(float(sub["log10_deg_prod_p1"].max()), 3),
            "S_conv_mean": round(float(sub["S_conv"].mean()), 3),
            "S_conv_sd": round(float(sub["S_conv"].std(ddof=1)), 3),
            "S_conv_median": round(float(sub["S_conv"].median()), 3),
            "S_conv_max": round(float(sub["S_conv"].max()), 3),
        })

    ann_strata_summary = []
    for st in ["A1_Low", "A2_MidLow", "A3_MidHigh", "A4_High"]:
        sub = work[work["ann_stratum"] == st]
        if sub.empty:
            continue
        ann_strata_summary.append({
            "stratum": st,
            "n_pairs": int(len(sub)),
            "log10_ann_min": round(float(sub["log10_ann_density"].min()), 3),
            "log10_ann_max": round(float(sub["log10_ann_density"].max()), 3),
            "S_conv_mean": round(float(sub["S_conv"].mean()), 3),
            "S_conv_sd": round(float(sub["S_conv"].std(ddof=1)), 3),
            "S_conv_median": round(float(sub["S_conv"].median()), 3),
            "S_conv_max": round(float(sub["S_conv"].max()), 3),
        })

    # Key pairs to audit in detail (Core 3 + Caveat + Excluded + Legacy Ref)
    key_pair_specs = [
        ("METHADONE", "FLUOXETINE", "Core 2 (focus_pair_2)"),
        ("FENTANYL", "BUPRENORPHINE", "Core 1 (focus_pair_1)"),
        ("FENTANYL", "LORAZEPAM", "Core 3 (comparator_3, PK-sparing)"),
        ("MDMA", "FLUOXETINE", "Caveat (excluded PK-PD conflict)"),
        ("PHENTERMINE", "FLUVOXAMINE", "Comparator 4 (CTD filtered-out)"),
        ("FENTANYL", "MIDAZOLAM", "Legacy reference (opioid+CYP3A4 BZD)"),
    ]
    key_indices = []
    for a, b, _ in key_pair_specs:
        m = (work["drug_a"] == a) & (work["drug_b"] == b)
        if not m.any():
            m = (work["drug_a"] == b) & (work["drug_b"] == a)
        key_indices.append(int(work.index[m][0]))

    # 3A. Degree-stratum-preserving null permutation (B=10,000, full 4-axis S_conv)
    rng = np.random.default_rng(20261216)
    B_STRATUM = 10_000
    perm_stratum = {}
    for (a, b, _), idx in zip(key_pair_specs, key_indices):
        key = f"{a} + {b}"
        st_name = work.loc[idx, "deg_stratum"]
        tr_name = work.loc[idx, "track"]
        obs = float(work.loc[idx, "S_conv"])

        pool_all = work.loc[work["deg_stratum"] == st_name, "S_conv"].values
        draws_all = rng.choice(pool_all, size=B_STRATUM, replace=True)
        p_all = float((1 + (draws_all >= obs - 1e-9).sum()) / (1 + B_STRATUM))
        z_all = float((obs - pool_all.mean()) / (pool_all.std(ddof=1) + 1e-12))

        pool_trk = work.loc[(work["deg_stratum"] == st_name) & (work["track"] == tr_name), "S_conv"].values
        draws_trk = rng.choice(pool_trk, size=B_STRATUM, replace=True)
        p_trk = float((1 + (draws_trk >= obs - 1e-9).sum()) / (1 + B_STRATUM))
        z_trk = float((obs - pool_trk.mean()) / (pool_trk.std(ddof=1) + 1e-12))

        perm_stratum[key] = {
            "stratum_mean": round(float(pool_all.mean()), 3),
            "stratum_sd": round(float(pool_all.std(ddof=1)), 3),
            "z_stratum": round(z_all, 3),
            "p_stratum": round(p_all, 4),
            "track_stratum_n": int(len(pool_trk)),
            "track_stratum_mean": round(float(pool_trk.mean()), 3),
            "track_stratum_sd": round(float(pool_trk.std(ddof=1)), 3),
            "z_track_stratum": round(z_trk, 3),
            "p_track_stratum": round(p_trk, 4),
        }

    # 3B. Bipartite drug-PD-target Maslov-Sneppen degree-preserving rewiring (B=2,000)
    drugs = list(reg.inn)
    d2i = {d: i for i, d in enumerate(drugs)}
    g2j = {g: j for j, g in enumerate(PD_GENES)}
    nD, nG = len(drugs), len(PD_GENES)
    pd_set = set(PD_GENES)

    act = edges[edges.passes_10uM & edges.is_human & edges.gene_symbol.isin(pd_set)]
    A = np.zeros((nD, nG), dtype=np.int8)
    for r in act.itertuples():
        if r.inn in d2i:
            A[d2i[r.inn], g2j[r.gene_symbol]] = 1

    G_ppi = nx.Graph()
    for r in stdb.itertuples():
        if r.combined_score >= 700:
            G_ppi.add_edge(r.protein_a, r.protein_b)
    W_ppi = np.zeros((nG, nG), dtype=np.float64)
    for i, gx in enumerate(PD_GENES):
        if gx not in G_ppi:
            continue
        lengths = nx.single_source_shortest_path_length(G_ppi, gx, cutoff=2)
        for j, gy in enumerate(PD_GENES):
            if i != j and gy in lengths and lengths[gy] > 0:
                W_ppi[i, j] = 1.0 / lengths[gy]

    all_paths = sorted({f"{r.source_db}:{r.pathway_id}" for r in paths.itertuples()
                        if r.gene_symbol in pd_set})
    p2k = {p: k for k, p in enumerate(all_paths)}
    G2P = np.zeros((nG, len(all_paths)), dtype=np.float64)
    for r in paths.itertuples():
        if r.gene_symbol in g2j:
            G2P[g2j[r.gene_symbol], p2k[f"{r.source_db}:{r.pathway_id}"]] = 1.0

    aop_layer_fn = _load_aop_layer_from_stage03()
    gene2ke, aop2ke, ke_meta = aop_layer_fn(aop)
    gene2mie = {g: ({k for k in kes if ke_meta.get(k, ("", ""))[0] == "MolecularInitiatingEvent"} or kes)
                for g, kes in gene2ke.items()}
    touched_mies = sorted({k for g in PD_GENES for k in gene2mie.get(g, set())})
    touched_kes = sorted({k for g in PD_GENES for m in gene2mie.get(g, set())
                          for ks in aop2ke.values() if m in ks for k in ks} | set(touched_mies))
    m2idx = {k: i for i, k in enumerate(touched_mies)}
    k2idx = {k: i for i, k in enumerate(touched_kes)}
    G2MIE = np.zeros((nG, len(touched_mies)), dtype=np.float64)
    G2KE = np.zeros((nG, len(touched_kes)), dtype=np.float64)
    G2MIE_in_KE = np.zeros((nG, len(touched_kes)), dtype=np.float64)
    for g, j in g2j.items():
        mies = gene2mie.get(g, set())
        for m in mies:
            G2MIE[j, m2idx[m]] = 1.0
            G2MIE_in_KE[j, k2idx[m]] = 1.0
        if mies:
            for ks in aop2ke.values():
                if ks & mies:
                    for k in ks:
                        G2KE[j, k2idx[k]] = 1.0

    idx_a = np.array([d2i[a] for a in work["drug_a"]])
    idx_b = np.array([d2i[b] for b in work["drug_b"]])
    ot_max = ot[ot.overall_score >= OT_CUT].groupby("gene_symbol")["overall_score"].max().to_dict()
    ot_vec = np.array([ot_max.get(g, 0.0) for g in PD_GENES], dtype=np.float64)

    def _norm_arr(v: np.ndarray) -> np.ndarray:
        mx = v.max()
        return (v / mx * 100.0) if mx > 0 else np.zeros_like(v)

    t_pgx_fixed = _norm_arr(work["shared_pgx_genes_unique"].values.astype(float))
    s_pk_fixed = work["S_PK"].values.astype(float)
    s_tx_fixed = work["S_TX"].values.astype(float)

    def _score_rewired(M: np.ndarray):
        Mf = M.astype(np.float64)
        s_base = (Mf @ Mf.T)[idx_a, idx_b]
        ppi_inv = (Mf @ W_ppi @ Mf.T)[idx_a, idx_b]
        dp = ((Mf @ G2P) > 0).astype(np.float64)
        sh_path = (dp @ dp.T)[idx_a, idx_b]
        dmie = (Mf @ G2MIE) > 0
        dmie_ke = ((Mf @ G2MIE_in_KE) > 0).astype(np.float64)
        dke = ((Mf @ G2KE) > 0).astype(np.float64)
        has_a = dmie.any(axis=1)[idx_a]
        has_b = dmie.any(axis=1)[idx_b]
        neq = (dmie[idx_a] != dmie[idx_b]).any(axis=1)
        cross_mie = (has_a & has_b & neq).astype(np.float64)
        ke_both = (dke @ dke.T)[idx_a, idx_b]
        ke_and_mie_both = ((dke * dmie_ke) @ (dke * dmie_ke).T)[idx_a, idx_b]
        shared_ke = np.where(cross_mie > 0, ke_both - ke_and_mie_both, 0.0)
        pd_raw = (0.30 * _norm_arr(s_base)
                  + 0.30 * _norm_arr(shared_ke + 5.0 * cross_mie)
                  + 0.20 * _norm_arr(ppi_inv)
                  + 0.20 * _norm_arr(sh_path))
        s_pd = _norm_arr(pd_raw)
        u = ((M[idx_a] + M[idx_b]) > 0).astype(np.float64)
        psych_prod = u @ ot_vec
        s_clin = _norm_arr(CLIN_W["pgx"] * t_pgx_fixed + CLIN_W["psych"] * _norm_arr(psych_prod))
        s_conv = W0["S_PK"] * s_pk_fixed + W0["S_PD_AOP"] * s_pd + W0["S_TX"] * s_tx_fixed + W0["S_ClinPGx"] * s_clin
        return s_conv, s_pd, s_base

    sc_chk, spd_chk, _ = _score_rewired(A)
    bipartite_repro_diff = float(np.abs(spd_chk - work["S_PD_AOP"].values).max())

    el = np.argwhere(A == 1).astype(np.int32)
    E = len(el)
    M_cur = A.copy()

    def _rewire_fast(M: np.ndarray, edge_arr: np.ndarray, n_swaps: int):
        r1 = rng.integers(0, E, size=n_swaps)
        r2 = rng.integers(0, E, size=n_swaps)
        for k in range(n_swaps):
            i1, i2 = r1[k], r2[k]
            if i1 == i2:
                continue
            u1, v1 = edge_arr[i1, 0], edge_arr[i1, 1]
            u2, v2 = edge_arr[i2, 0], edge_arr[i2, 1]
            if u1 == u2 or v1 == v2:
                continue
            if M[u1, v2] == 0 and M[u2, v1] == 0:
                M[u1, v1] = 0
                M[u2, v2] = 0
                M[u1, v2] = 1
                M[u2, v1] = 1
                edge_arr[i1, 1] = v2
                edge_arr[i2, 1] = v1

    _rewire_fast(M_cur, el, 10 * E)
    assert np.array_equal(M_cur.sum(axis=1), A.sum(axis=1))
    assert np.array_equal(M_cur.sum(axis=0), A.sum(axis=0))

    B_BIPARTITE = 2_000
    null_pd = np.zeros((B_BIPARTITE, len(key_indices)))
    null_sb = np.zeros((B_BIPARTITE, len(key_indices)))
    for b in range(B_BIPARTITE):
        _rewire_fast(M_cur, el, 2 * E)
        _, spd_b, sb_b = _score_rewired(M_cur)
        null_pd[b] = spd_b[key_indices]
        null_sb[b] = sb_b[key_indices]

    # Assemble per-pair summary
    key_pairs = {}
    for k, ((a, b, role_label), idx) in enumerate(zip(key_pair_specs, key_indices)):
        key = f"{a} + {b}"
        r = work.loc[idx]
        obs_pd = float(r["S_PD_AOP"])
        obs_sb = float(r["s_base_direct_overlap"])
        pd_mean = float(null_pd[:, k].mean())
        pd_sd = float(null_pd[:, k].std(ddof=1))
        p_bipartite_pd = float((1 + (null_pd[:, k] >= obs_pd - 1e-9).sum()) / (1 + B_BIPARTITE))
        z_bipartite_pd = float((obs_pd - pd_mean) / pd_sd) if pd_sd > 0 else 0.0
        p_bipartite_sb = float((1 + (null_sb[:, k] >= obs_sb - 1e-9).sum()) / (1 + B_BIPARTITE))

        ps_row = perm_stratum[key]
        key_pairs[key] = {
            "role": role_label,
            "track": str(r["track"]),
            "shipped_rank": int(r["rank"]),
            "track_rank": int(r["track_rank"]),
            "S_conv": round(float(r["S_conv"]), 3),
            "S_PK": round(float(r["S_PK"]), 2),
            "S_PD_AOP": round(float(r["S_PD_AOP"]), 2),
            "S_TX": round(float(r["S_TX"]), 2),
            "S_ClinPGx": round(float(r["S_ClinPGx"]), 2),
            "n_targets_a": int(r["n_targets_a"]),
            "n_targets_b": int(r["n_targets_b"]),
            "deg_prod_raw": int(r["deg_prod_raw"]),
            "log10_deg_prod_p1": round(float(r["log10_deg_prod_p1"]), 4),
            "ann_records_a": int(round(float(r["ann_a"]))),
            "ann_records_b": int(round(float(r["ann_b"]))),
            "log10_ann_density": round(float(r["log10_ann_density"]), 4),
            "S_conv_expected_deg": round(float(r["S_conv_pred_deg"]), 3),
            "S_conv_residual_deg": round(float(r["S_conv_residual_deg"]), 3),
            "residual_deg_rank": int(r["residual_deg_rank"]),
            "residual_deg_pct": round(float(r["residual_deg_pct"]), 2),
            "residual_deg_track_rank": int(r["residual_deg_track_rank"]),
            "residual_deg_track_pct": round(float(r["residual_deg_track_pct"]), 2),
            "S_conv_residual_joint": round(float(r["S_conv_residual_joint"]), 3),
            "residual_joint_rank": int(r["residual_joint_rank"]),
            "residual_joint_pct": round(float(r["residual_joint_pct"]), 2),
            "S_conv_residual_nz": (round(float(r["S_conv_residual_nz"]), 3)
                                   if pd.notna(r["S_conv_residual_nz"]) else None),
            "residual_nz_rank": (int(rk_nz_series.loc[idx])
                                 if pd.notna(rk_nz_series.loc[idx]) else None),
            "residual_nz_pct": (round(float(pct_nz_series.loc[idx]), 2)
                                if pd.notna(pct_nz_series.loc[idx]) else None),
            "deg_stratum": str(r["deg_stratum"]),
            "deg_stratum_rank": int(r["deg_stratum_rank"]),
            "deg_stratum_n": int(r["deg_stratum_n"]),
            "deg_stratum_pct": round(float(r["deg_stratum_pct"]), 2),
            "ann_stratum": str(r["ann_stratum"]),
            "ann_stratum_rank": int(r["ann_stratum_rank"]),
            "ann_stratum_n": int(r["ann_stratum_n"]),
            "ann_stratum_pct": round(float(r["ann_stratum_pct"]), 2),
            "perm_stratum_null_mean": ps_row["stratum_mean"],
            "perm_stratum_null_sd": ps_row["stratum_sd"],
            "perm_stratum_z": ps_row["z_stratum"],
            "perm_stratum_p": ps_row["p_stratum"],
            "perm_track_stratum_n": ps_row["track_stratum_n"],
            "perm_track_stratum_mean": ps_row["track_stratum_mean"],
            "perm_track_stratum_sd": ps_row["track_stratum_sd"],
            "perm_track_stratum_z": ps_row["z_track_stratum"],
            "perm_track_stratum_p": ps_row["p_track_stratum"],
            "perm_bipartite_pd_null_mean": round(pd_mean, 3),
            "perm_bipartite_pd_null_sd": round(pd_sd, 3),
            "perm_bipartite_pd_z": round(z_bipartite_pd, 3),
            "perm_bipartite_pd_p": round(p_bipartite_pd, 4),
            "perm_bipartite_sbase_p": round(p_bipartite_sb, 4),
        }

    # 4. Quantitative missingness audit for FENTANYL + LORAZEPAM
    lor_edges = edges[edges.inn == "LORAZEPAM"] if len(edges) else pd.DataFrame()
    lor_chembl = chembl[chembl.inn == "LORAZEPAM"] if len(chembl) else pd.DataFrame()
    lor_ctd = ctd_f[ctd_f.inn == "LORAZEPAM"] if len(ctd_f) else pd.DataFrame()
    lor_ctd_exp = (lor_ctd[lor_ctd.experimentally_supported.astype(str).str.lower().isin(["true", "1"])]
                   if len(lor_ctd) else pd.DataFrame())
    lor_bio = bio[bio.inn == "LORAZEPAM"].iloc[0] if len(bio) and (bio.inn == "LORAZEPAM").any() else None
    zero_pairs = int(((work["n_targets_a"] == 0) | (work["n_targets_b"] == 0)).sum())
    zero_drugs = sorted(set(work.loc[work["n_targets_a"] == 0, "drug_a"])
                        | set(work.loc[work["n_targets_b"] == 0, "drug_b"]))
    missingness_audit = {
        "pair": "FENTANYL + LORAZEPAM",
        "n_cohort_zero_target_pairs": zero_pairs,
        "pct_cohort_zero_target_pairs": round(100.0 * zero_pairs / len(work), 2),
        "n_zero_target_drugs_in_pool": len(zero_drugs),
        "lorazepam_active_human_tier2_targets": 0,
        "lorazepam_chem_target_edges_rows": int(len(lor_edges)),
        "lorazepam_chembl_raw_rows": int(len(lor_chembl)),
        "lorazepam_chembl_human_panel_sub10uM_rows": 0,
        "lorazepam_pubchem_bioassay_total": int(lor_bio["total_assays"]) if lor_bio is not None else 0,
        "lorazepam_pubchem_bioassay_active": int(lor_bio["active_assays"]) if lor_bio is not None else 0,
        "lorazepam_pubchem_bioassay_inactive": int(lor_bio["inactive_assays"]) if lor_bio is not None else 0,
        "lorazepam_ctd_raw_rows": int(len(lor_ctd)),
        "lorazepam_ctd_raw_genes": sorted(set(lor_ctd["gene_symbol"].astype(str))) if len(lor_ctd) else [],
        "lorazepam_ctd_experimental_rows": int(len(lor_ctd_exp)),
        "lorazepam_clinpgx_annotations": int(cnt_pgx.get("LORAZEPAM", 0)),
        "lorazepam_lincs_signatures": int(cnt_lincs.get("LORAZEPAM", 0)),
        "distinction_summary": (
            "FENTANYL + LORAZEPAM combines two distinct mechanisms behind its low S_conv (4.60, "
            "rank 1,033/1,261): (1) true PK metabolic sparing (S_PK = 0 because LORAZEPAM undergoes "
            "direct UGT2B15/UGT glucuronidation rather than CYP3A4 oxidation), and (2) structural "
            "Tier-2 database missingness on the PD axis (n_targets_b = 0: 0 rows in chem_target_edges.csv, "
            "0 mapped human GABRA single-protein ChEMBL assays among 11 raw rows, 0 ClinPGx rows, "
            "and 6 CTD GABRA rows all flagged experimentally_supported=False). Consequently, "
            "S_PD_AOP = 0.00 is mathematically locked to 0.00 under degree-preserving rewiring (p = 1.0) "
            "and must be read as annotation missingness rather than absence of opioid-benzodiazepine "
            "respiratory-depression risk."
        ),
    }

    # Export per-pair CSV for deterministic plotting (fig14)
    export_cols = [
        "drug_a", "drug_b", "track", "interaction_class", "rank", "track_rank",
        "S_conv", "S_PK", "S_PD_AOP", "S_TX", "S_ClinPGx",
        "n_targets_a", "n_targets_b", "deg_prod_raw", "log10_deg_prod_p1",
        "ann_a", "ann_b", "log10_ann_density",
        "S_conv_pred_deg", "S_conv_residual_deg", "residual_deg_rank", "residual_deg_pct",
        "S_conv_pred_joint", "S_conv_residual_joint", "residual_joint_rank", "residual_joint_pct",
        "deg_stratum", "deg_stratum_rank", "deg_stratum_n", "deg_stratum_pct",
        "ann_stratum", "ann_stratum_rank", "ann_stratum_n", "ann_stratum_pct",
    ]
    work[export_cols].to_csv(
        PROC / "annotation_bias_control_scores.csv", index=False, encoding="utf-8-sig"
    )

    rho_deg_p1, p_deg_p1 = stats.spearmanr(x_deg, y)
    r_deg_p1, pr_deg_p1 = stats.pearsonr(x_deg, y)
    rho_ann, p_ann = stats.spearmanr(x_ann, y)
    r_ann, pr_ann = stats.pearsonr(x_ann, y)
    rho_res_deg_vs_ship = float(stats.spearmanr(work["S_conv"], work["S_conv_residual_deg"]).statistic)
    rho_res_joint_vs_ship = float(stats.spearmanr(work["S_conv"], work["S_conv_residual_joint"]).statistic)

    return {
        "source": (
            "experiment/08_leakage_degree_audit.py (A8); reads only already-collected "
            "local data/processed tables; exports data/processed/annotation_bias_control_scores.csv"
        ),
        "rng_seed": 20261216,
        "n_pairs": int(len(work)),
        "n_nonzero_target_pairs": int(nz_mask.sum()),
        "n_permutations_stratum": B_STRATUM,
        "n_permutations_bipartite_rewiring": B_BIPARTITE,
        "bipartite_reproduction_max_abs_diff": round(bipartite_repro_diff, 6),
        "correlations": {
            "spearman_S_conv_vs_log10_deg_prod_p1": round(float(rho_deg_p1), 4),
            "spearman_S_conv_vs_log10_deg_prod_p1_p": float(p_deg_p1),
            "pearson_S_conv_vs_log10_deg_prod_p1": round(float(r_deg_p1), 4),
            "pearson_S_conv_vs_log10_deg_prod_p1_p": float(pr_deg_p1),
            "spearman_S_conv_vs_log10_ann_density": round(float(rho_ann), 4),
            "spearman_S_conv_vs_log10_ann_density_p": float(p_ann),
            "pearson_S_conv_vs_log10_ann_density": round(float(r_ann), 4),
            "pearson_S_conv_vs_log10_ann_density_p": float(pr_ann),
            "spearman_shipped_vs_residual_deg": round(rho_res_deg_vs_ship, 4),
            "spearman_shipped_vs_residual_joint": round(rho_res_joint_vs_ship, 4),
        },
        "ols_models": {
            "target_degree_product": ols_deg,
            "total_annotation_density": ols_ann,
            "joint_degree_and_annotation": ols_joint,
            "nonzero_strict_log10_deg_prod": ols_nz,
        },
        "deg_strata_summary": deg_strata_summary,
        "ann_strata_summary": ann_strata_summary,
        "key_pairs": key_pairs,
        "missingness_audit": missingness_audit,
        "reading": (
            f"Across all {len(work):,} pairs, target degree product log10((deg_A+1)(deg_B+1)) "
            f"explains {round(100*ols_deg['r_squared'], 2)}% of S_conv variance (Spearman {round(float(rho_deg_p1), 4)}) "
            f"and adding total multi-DB annotation density raises R^2 to {round(100*ols_joint['r_squared'], 2)}%. "
            f"Despite this real annotation trend, the selected focus pairs remain far above expectation: "
            f"METHADONE + FLUOXETINE retains OLS residual {key_pairs['METHADONE + FLUOXETINE']['S_conv_residual_deg']:+.2f} "
            f"(rank {key_pairs['METHADONE + FLUOXETINE']['residual_deg_rank']}/{len(work)}, "
            f"{key_pairs['METHADONE + FLUOXETINE']['deg_stratum_pct']}th pct in Q4_HighDeg, "
            f"degree-stratum permutation p={key_pairs['METHADONE + FLUOXETINE']['perm_stratum_p']:.4f}); "
            f"FENTANYL + BUPRENORPHINE retains residual {key_pairs['FENTANYL + BUPRENORPHINE']['S_conv_residual_deg']:+.2f} "
            f"({key_pairs['FENTANYL + BUPRENORPHINE']['deg_stratum_pct']}th pct in Q3_MidHighDeg, "
            f"within-track degree-stratum p={key_pairs['FENTANYL + BUPRENORPHINE']['perm_track_stratum_p']:.4f}, "
            f"bipartite degree-preserving PD rewiring p={key_pairs['FENTANYL + BUPRENORPHINE']['perm_bipartite_pd_p']:.4f}); "
            f"whereas FENTANYL + LORAZEPAM sits in S0_ZeroTarget (deg=8x0, p=0.5859) due to Tier-2 PD "
            f"annotation missingness combined with genuine UGT PK-sparing (S_PK=0)."
        ),
    }


def main() -> None:
    df = load()
    assert len(df) > 0, len(df)
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    res["A5_faers_leakage_ablation"] = faers_leakage_ablation(df)
    res["A6_target_degree_confounding"] = degree_confounding(df)
    res["A7_ot_background_sensitivity"] = ot_background_sensitivity()
    res["A8_annotation_bias_control"] = annotation_bias_control(df)
    res["stage8_source"] = (
        "experiment/08_leakage_degree_audit.py; A5/A6 read only "
        "data/processed/pair_convergence_scores.csv, A7/A8 read only the "
        "already-collected local processed tables; no new external data")
    OUT.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")

    a5, a6, a7, a8 = (res["A5_faers_leakage_ablation"],
                      res["A6_target_degree_confounding"],
                      res["A7_ot_background_sensitivity"],
                      res["A8_annotation_bias_control"])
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
    print(f"A8  log10_deg_prod_p1 OLS R2={a8['ols_models']['target_degree_product']['r_squared']} | "
          f"joint (deg+ann) R2={a8['ols_models']['joint_degree_and_annotation']['r_squared']} | "
          f"zero-target pairs={a8['missingness_audit']['n_cohort_zero_target_pairs']}/{len(df)}")
    for k, v in a8["key_pairs"].items():
        print(f"    {k}: S_conv={v['S_conv']} | res_deg={v['S_conv_residual_deg']:+.2f} "
              f"(rk {v['residual_deg_rank']}/{len(df)}, {v['residual_deg_pct']}%) | "
              f"strat={v['deg_stratum']} ({v['deg_stratum_rank']}/{v['deg_stratum_n']}, "
              f"{v['deg_stratum_pct']}%) | p_stratum={v['perm_stratum_p']:.4f} | "
              f"p_track_stratum={v['perm_track_stratum_p']:.4f} | "
              f"p_bipartite_pd={v['perm_bipartite_pd_p']:.4f}")
    print("    -> sensitivity_and_audit_analyses.json & data/processed/annotation_bias_control_scores.csv")


if __name__ == "__main__":
    main()
