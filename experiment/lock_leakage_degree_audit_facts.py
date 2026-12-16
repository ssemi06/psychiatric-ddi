"""Lock the Stage-8 audits into experiment/verified_facts.json.

Reads experiment/sensitivity_and_audit_analyses.json (written by 08_leakage_degree_audit.py) and
copies the adopted figures into verified_facts.json under
robustness.faers_leakage_ablation, robustness.target_degree_confounding and
psych_enrichment.background_sensitivity. Nothing is typed by hand: every number
is taken from the computed JSON, so the fact file cannot drift from the script.
Also records the corrected S_base scale (0-6, the observed maximum) under
thresholds.
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EXTRA = ROOT / "experiment" / "sensitivity_and_audit_analyses.json"
FACTS = ROOT / "experiment" / "verified_facts.json"
PAIRS = ROOT / "data" / "processed" / "pair_convergence_scores.csv"


def main() -> None:
    extra = json.loads(EXTRA.read_text(encoding="utf-8"))
    facts = json.loads(FACTS.read_text(encoding="utf-8"))
    a5 = extra["A5_faers_leakage_ablation"]
    a6 = extra["A6_target_degree_confounding"]
    a7 = extra["A7_ot_background_sensitivity"]
    a8 = extra["A8_annotation_bias_control"]

    df = pd.read_csv(PAIRS, encoding="utf-8-sig")
    s_base_max = int(df.s_base_direct_overlap.max())
    s_base_min = int(df.s_base_direct_overlap.min())

    rob = facts["robustness"]
    rob["faers_leakage_ablation"] = {
        "source": ("experiment/08_leakage_degree_audit.py on "
                   "data/processed/pair_convergence_scores.csv; no new external data"),
        "motivation": ("the FAERS co-use term inside S_ClinPGx is derived from the "
                       "same pharmacovigilance query that Stage 2 reports, so it is "
                       "a potential Stage-1 leakage path from the outcome back into "
                       "the ranking that selected the pairs"),
        "design": a5["design"],
        "renormalised_subweights": a5["renormalised_subweights"],
        "reconstruction_check_spearman": a5[
            "reconstruction_check_spearman_vs_shipped_S_ClinPGx"],
        "n_pairs_with_nonzero_faers_term": a5["n_pairs_with_nonzero_faers_term"],
        "pct_pairs_with_nonzero_faers_term": a5["pct_pairs_with_nonzero_faers_term"],
        "spearman_S_conv_shipped_vs_ablated": a5[
            "spearman_S_conv_shipped_vs_ablated"],
        "spearman_S_ClinPGx_shipped_vs_ablated": a5[
            "spearman_S_ClinPGx_shipped_vs_ablated"],
        "top50_overlap_of_50": a5["top50_overlap_of_50"],
        "max_abs_rank_change": a5["max_abs_rank_change"],
        "focus_ranks": a5["focus_ranks"],
        "reading": a5["reading"],
    }
    rob["target_degree_confounding"] = {
        "source": ("experiment/08_leakage_degree_audit.py on "
                   "data/processed/pair_convergence_scores.csv; no new external data"),
        "motivation": ("a convergence score built from database edge counts can "
                       "reward the best-studied drugs rather than the most "
                       "interacting ones, so the ranking has to survive a control "
                       "for how many Tier-2 targets each drug carries"),
        "design": a6["design"],
        "r_squared": a6["r_squared"],
        "r_squared_adj": a6["r_squared_adj"],
        "coefficients": a6["coefficients"],
        "spearman_S_conv_vs_degree_product": a6[
            "spearman_S_conv_vs_degree_product"],
        "spearman_residual_vs_degree_product": a6[
            "spearman_residual_vs_degree_product"],
        "spearman_shipped_vs_degree_controlled_rank": a6[
            "spearman_shipped_vs_degree_controlled_rank"],
        "spearman_shipped_vs_percentile_normalised": a6[
            "spearman_shipped_vs_percentile_normalised"],
        "top50_overlap_degree_controlled_of_50": a6[
            "top50_overlap_degree_controlled_of_50"],
        "top50_overlap_percentile_of_50": a6["top50_overlap_percentile_of_50"],
        "focus_ranks": a6["focus_ranks"],
        "reading": a6["reading"],
    }
    rob["annotation_bias_control"] = {
        "source": a8["source"],
        "motivation": (
            "Quantitatively verify that top-ranked drug combinations achieve excess "
            "convergence above database annotation/target-degree expectation (OLS residuals, "
            "annotation-stratified percentiles, and degree-preserving null permutations), "
            "and formally separate Tier-2 missingness (FENTANYL + LORAZEPAM deg_B=0) from "
            "true pharmacological non-interaction."
        ),
        "rng_seed": a8["rng_seed"],
        "n_pairs": a8["n_pairs"],
        "n_nonzero_target_pairs": a8["n_nonzero_target_pairs"],
        "n_permutations_stratum": a8["n_permutations_stratum"],
        "n_permutations_bipartite_rewiring": a8["n_permutations_bipartite_rewiring"],
        "bipartite_reproduction_max_abs_diff": a8["bipartite_reproduction_max_abs_diff"],
        "correlations": a8["correlations"],
        "ols_models": a8["ols_models"],
        "deg_strata_summary": a8["deg_strata_summary"],
        "ann_strata_summary": a8["ann_strata_summary"],
        "key_pairs": a8["key_pairs"],
        "missingness_audit": a8["missingness_audit"],
        "reading": a8["reading"],
    }

    facts["psych_enrichment"]["background_sensitivity"] = {
        "source": ("experiment/08_leakage_degree_audit.py; refit of the shipped "
                   "Fisher test on the already-collected tables, no new data"),
        "design": a7["design"],
        "n_network_genes": a7["n_network_genes"],
        "n_network_genes_from_predeclared_panel": a7[
            "n_network_genes_from_predeclared_panel"],
        "pct_network_genes_from_panel": a7["pct_network_genes_from_panel"],
        "panel_size": a7["panel_size"],
        "n_significant_panel_background": a7["n_significant_panel_background"],
        "n_diseases": a7["n_diseases"],
        "per_disease": a7["per_disease"],
        "reading": a7["reading"],
    }

    max_row = df.loc[df.s_base_direct_overlap.idxmax()]
    facts["thresholds"]["s_base_scale"] = {
        "description": (f"S_base is the naive direct shared-target count, an "
                        f"integer on a {s_base_min}-{s_base_max} scale across this "
                        f"{len(df)}-pair cohort"),
        "observed_min": s_base_min,
        "observed_max": s_base_max,
        "scale_string": f"{s_base_min}-{s_base_max} integer scale",
        "max_pair": f"{max_row['drug_a']} + {max_row['drug_b']}",
    }

    FACTS.write_text(json.dumps(facts, indent=2, ensure_ascii=False) + "\n",
                     encoding="utf-8")
    print(f"locked: robustness.faers_leakage_ablation, "
          f"robustness.target_degree_confounding, "
          f"robustness.annotation_bias_control, "
          f"psych_enrichment.background_sensitivity, thresholds.s_base_scale")
    print(f"  S_base scale {s_base_min}-{s_base_max} "
          f"(max row: "
          f"{df.loc[df.s_base_direct_overlap.idxmax(), 'drug_a']} + "
          f"{df.loc[df.s_base_direct_overlap.idxmax(), 'drug_b']})")


if __name__ == "__main__":
    main()
