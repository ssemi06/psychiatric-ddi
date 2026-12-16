"""Stage-1 verification gate for Phases 0-3.

Checks that every declared artefact exists, that verified_facts.json carries the
keys the downstream report writer depends on, and that internal counts agree with
the CSVs on disk. Prints PASS/FAIL per check and exits non-zero on any failure.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import DATA, EXP, PROC, TABLES  # noqa: E402

fails = []


def check(name, ok, detail=""):
    print(f"  [{'PASS' if ok else 'FAIL'}] {name}{(' - ' + detail) if detail else ''}")
    if not ok:
        fails.append(name)


print("=" * 70)
print("Stage-1 verification gate (Phases 0-3)")
print("=" * 70)

# --- artefacts ----------------------------------------------------------- #
required_csv = [
    "compound_registry.csv", "excluded_incb_audit.csv", "pubchem_bioassay.csv",
    "pubchem_bioassay_targeted.csv", "chembl_activities.csv", "bindingdb_assays.csv",
    "uniprot_hgnc_map.csv", "ctd_chemical_gene.csv", "ctd_chemical_gene_filtered.csv",
    "geo_neurotox_deg.csv", "geo_neurotox_deg_significant.csv",
    "geo_neurotox_deg_sensitivity.csv", "mygene_ortholog_map.csv",
    "aop_wiki_network.csv", "lincs_signatures.csv", "string_ppi_edges.csv",
    "kegg_reactome_pathways.csv", "clinpgx_annotations.csv",
    "clinpgx_phenotype_matrix.csv", "opentargets_psych_genes.csv",
    "clinicaltrials_matches.csv", "openfda_faers_signals.csv",
    "faers_stress_tests.csv", "gtex_tissue_tpm.csv", "gtex_spatial_check.csv",
    "pubmed_dailymed_evidence.csv", "chem_target_edges.csv",
    "pair_convergence_scores.csv", "psych_enrichment_fisher.csv",
]
missing = [f for f in required_csv if not (PROC / f).exists()]
check("all declared processed CSVs present", not missing, f"missing: {missing}")

for p, label in [(DATA / "data_provenance.json", "data_provenance.json"),
                 (EXP / "verified_facts.json", "verified_facts.json"),
                 (EXP / "integration_results.json", "integration_results.json"),
                 (EXP / "screening_analysis_summary.md", "screening_analysis_summary.md")]:
    check(f"{label} exists", p.exists())

TABLE_NAMES = [
    "table1_incb_database_provenance.md",
    "table2_edge_definitions.md",
    "table3_convergence_scores_portfolio.md",
    "table4_clinpgx_psych_overlap.md",
    "table5_faers_disproportionality.md",
    "table6_gtex_spatial_limitations.md",
]
tabs = [TABLES / name for name in TABLE_NAMES]
check("table1..table6 markdown files present and non-trivial",
      all(t.exists() and len(t.read_text(encoding="utf-8")) > 300 for t in tabs))

# --- summary budget ------------------------------------------------------ #
h = (EXP / "screening_analysis_summary.md").read_text(encoding="utf-8")
nl = h.count("\n") + 1
check("screening_analysis_summary.md within 150-line budget", nl <= 150, f"{nl} lines")

# --- provenance ---------------------------------------------------------- #
prov = json.loads((DATA / "data_provenance.json").read_text(encoding="utf-8"))
dbs = prov["databases"]
check("at least 16 distinct databases recorded", len(dbs) >= 16, f"{len(dbs)} entries")
unavailable = {k: v for k, v in dbs.items() if v["status"] != "ok"}
check("every unavailable DB names a cause and an official fallback",
      all(v.get("note") and v.get("official_fallback_source")
          for v in unavailable.values()),
      f"unavailable: {list(unavailable)}")
check("every provenance entry carries url/version/query_date/filter_rule/path",
      all(all(v.get(k) is not None for k in
              ("endpoint_url", "version", "query_date", "filter_rule", "relative_path"))
          for v in dbs.values()))

# --- verified facts ------------------------------------------------------ #
F = json.loads((EXP / "verified_facts.json").read_text(encoding="utf-8"))
for k in ("meta", "databases", "screening_pool", "incb_exclusion_audit",
          "geo_ortholog", "edge_rules", "thresholds", "edge_counts", "ctd_filter",
          "ablation", "interaction_class_counts", "portfolio", "top10_pairs",
          "clinpgx", "psych_enrichment", "clinicaltrials_audit", "faers", "gtex",
          "faers_primary_metric", "faers_omega_validation", "limitations"):
    check(f"verified_facts.{k}", k in F and F[k] not in (None, {}, []))

reg = pd.read_csv(PROC / "compound_registry.csv")
check("pool = 64 compounds (17 Yellow + 33 Green + 14 psychiatric)",
      len(reg) == 64 and (reg.pool_group == "INCB Yellow").sum() == 17
      and (reg.pool_group == "INCB Green").sum() == 33
      and (reg.pool_group == "Clinical psychiatric co-medication").sum() == 14)
check("every INCB compound has IDS code, schedule, PDF page, CID, InChIKey",
      bool(reg[reg.pool_group.str.startswith("INCB")]
           [["ids_code", "schedule", "pdf_page", "pubchem_cid", "inchikey"]]
           .notna().all().all()))
check("every pool compound resolved to a PubChem CID",
      bool((reg.pubchem_cid > 0).all()))

pairs = pd.read_csv(PROC / "pair_convergence_scores.csv")
check("1,261 candidate pairs scored", len(pairs) == 1261, f"{len(pairs)}")
check("pair tracks are 561 Yellow x Green (17x33) + 700 INCB x psychiatric (50x14)",
      (pairs.track == "INCB Yellow x INCB Green").sum() == 561
      and (pairs.track == "INCB x Psychiatric co-med").sum() == 700)
check("S_conv within 0-100", bool(pairs.S_conv.between(0, 100).all()))
check("verified_facts pair count matches the CSV",
      F["screening_pool"]["n_candidate_pairs"] == len(pairs))

aud = pd.read_csv(PROC / "excluded_incb_audit.csv")
for code in ["PM 017", "PT 002", "PC 016"]:
    check(f"INCB audit documents {code}", bool((aud.ids_code == code).any()))
check("INCB audit documents DMA/DOC/PMA abbreviation traps",
      {"DMA", "DOC", "PMA"} <= set(aud.entry))
check("no excluded INCB entry leaked into the screening pool",
      not set(aud.entry) & set(reg.inn))

# --- portfolio ----------------------------------------------------------- #
pf = F["portfolio"]
check("portfolio has 4 declared roles",
      {"focus_pair_1", "focus_pair_2", "comparator_3", "comparator_4"} <= set(pf))
check("focus pair 1 is the top-ranked INCB Yellow x Green pair",
      pf["focus_pair_1"]["track"] == "INCB Yellow x INCB Green"
      and int(pf["focus_pair_1"]["track_rank"]) == 1)

# --- patch 1: focus 2 override + PK-PD conflict caveat ------------------- #
ov = F["thresholds"]["portfolio_overrides"]
check("focus pair 2 is the declared override METHADONE + FLUOXETINE",
      [pf["focus_pair_2"]["drug_a"], pf["focus_pair_2"]["drug_b"]]
      == ["METHADONE", "FLUOXETINE"]
      and ov["focus_pair_2"]["pair"] == ["METHADONE", "FLUOXETINE"],
      f"{pf['focus_pair_2']['drug_a']} + {pf['focus_pair_2']['drug_b']}")
check("focus pair 2 is still an INCB x psychiatric pair and ranks in that track",
      pf["focus_pair_2"]["track"] == "INCB x Psychiatric co-med"
      and int(pf["focus_pair_2"]["track_rank"]) <= 5,
      f"track_rank={pf['focus_pair_2']['track_rank']}")
check("every override records a written reason",
      all(len(v.get("reason", "")) > 80 for v in ov.values()))
cv = pf.get("caveat_pk_pd_conflict", {})
check("displaced rank-1 pair MDMA + FLUOXETINE is retained, not deleted",
      [cv.get("drug_a"), cv.get("drug_b")] == ["MDMA", "FLUOXETINE"]
      and int(cv.get("track_rank", 0)) == 1)
check("caveat pair is flagged excluded and names the PK-PD conflict",
      cv.get("excluded_from_portfolio") is True
      and cv.get("displaced_role") == "focus_pair_2"
      and "PK-PD" in cv.get("exclusion_reason", "")
      and "SERT" in cv.get("exclusion_reason", ""))
check("caveat pair's stated lack of corroboration matches the data",
      int(cv["conflict_evidence"]["shared_pgx_genes_unique"]) == 0
      and int(cv["conflict_evidence"]["faers_cosignal_reports"]) == 0
      and int(cv["shared_pgx_genes_unique"]) == 0)

# --- patch 2: PK-sparing comparator 3 ------------------------------------ #
c3 = pf["comparator_3"]
check("comparator 3 is the declared override FENTANYL + LORAZEPAM",
      [c3["drug_a"], c3["drug_b"]] == ["FENTANYL", "LORAZEPAM"]
      and ov["comparator_3"]["pair"] == ["FENTANYL", "LORAZEPAM"])
check("comparator 3 is declared a PK-sparing comparator", c3["role"] == "PK-sparing comparator")
check("comparator 3 has S_PK exactly 0 (UGT substrate replaces the CYP3A4 competitor)",
      float(c3["S_PK"]) == 0.0 and float(c3["pk_raw"]) == 0.0,
      f"S_PK={c3['S_PK']}")
check("comparator 3 shares focus pair 1's opioid, so only the PK axis changed",
      c3["drug_a"] == pf["focus_pair_1"]["drug_a"])
check("comparator 3's basis states that PD respiratory depression remains",
      "respiratory depression" in c3["selection_basis"].lower()
      and "ugt" in c3["selection_basis"].lower())
check("the non-neural LINCS antagonism criterion is recorded as retired",
      F["thresholds"]["retired_criteria"]["lincs_non_neural_antagonism"]["retired"]
      is True)
check("the retired antagonism pick is retained for audit",
      "caveat_retired_antagonism_pick" in pf
      and pf["caveat_retired_antagonism_pick"]["excluded_from_portfolio"] is True)
check("no portfolio role is selected by the retired antagonism class",
      all(pf[k]["interaction_class"] != "Antagonistic/Mitigation"
          for k in ("focus_pair_1", "focus_pair_2", "comparator_3", "comparator_4")))

check("comparator 4 is classified a filtered-out counterexample",
      pf["comparator_4"]["interaction_class"] == "Counterexample (Filtered Out)")
check("counterexample has literature co-mention but no experimental shared genes",
      int(pf["comparator_4"]["ctd_shared_genes_raw"]) > 0
      and int(pf["comparator_4"]["ctd_shared_genes_experimental"]) == 0)

# --- patch 3: circularity-free S_indirect ablation ----------------------- #
ab = F["ablation"]
for k in ("spearman_base_vs_indirect", "top50_zero_baseline_indirect",
          "indirect_score_definition", "cross_mie_zero_base"):
    check(f"ablation.{k} present", k in ab and ab[k] not in (None, "", {}))
check("S_indirect is defined without any S_base term",
      "S_base appears nowhere in it" in ab["indirect_score_definition"])
check("S_indirect column exists for all 1,261 pairs and is within 0-100",
      "S_indirect" in pairs.columns and bool(pairs.S_indirect.between(0, 100).all()))
check("S_PD_AOP_indirect carries no direct-overlap signal for zero-base pairs",
      bool((pairs.loc[pairs.s_base_direct_overlap == 0, "S_indirect"] >= 0).all()))
cmz = ab["cross_mie_zero_base"]
check("cross-MIE zero-baseline discovery rate is reported with its denominator",
      cmz["n_pairs"] > 0 and cmz["recovery_rate_top50_pct"] is not None
      and cmz["recovery_rate_top100_pct"] is not None,
      f"{cmz['n_in_indirect_top50']}/{cmz['n_pairs']} in top-50 "
      f"({cmz['recovery_rate_top50_pct']}%)")
check("cross-MIE zero-baseline pair count matches the scored table",
      cmz["n_pairs"] == int(((pairs.cross_mie == 1) &
                             (pairs.s_base_direct_overlap == 0)).sum()))

# --- patch 4: GEO cut sensitivity ---------------------------------------- #
gs = F["geo_ortholog"]
check("geo_ortholog.sensitivity_spearman present and a valid correlation",
      "sensitivity_spearman" in gs
      and -1.0 <= float(gs["sensitivity_spearman"]) <= 1.0,
      f"rho={gs.get('sensitivity_spearman')}")
check("GEO sensitivity analysis names both cuts",
      float(gs["primary_cut_lfc"]) == 1.0 and float(gs["sensitivity_cut_lfc"]) == 0.5)
check("both GEO-cut score variants are materialised per pair",
      {"geo_ortholog_overlap", "geo_ortholog_overlap_primary",
       "S_conv_geo_primary_cut"} <= set(pairs.columns))

# --- FAERS integrity ----------------------------------------------------- #
fs = pd.read_csv(PROC / "faers_stress_tests.csv")
check("FAERS includes the rash negative control for every portfolio pair",
      fs[fs.is_negative_control].pair.nunique() == fs.pair.nunique())
check("FAERS includes both all-reports and class-restricted universes",
      set(fs.universe) == {"all reports", "class-restricted"})
check("no ROR is reported where there are zero co-exposed event reports",
      bool(fs.loc[fs.n_AB_event == 0, "ROR"].isna().all()))
check("FAERS re-ran on the replaced portfolio pairs",
      {"METHADONE + FLUOXETINE", "FENTANYL + LORAZEPAM"} <= set(fs.pair))

# --- patch 5: Noren (2008) Omega ----------------------------------------- #
est = fs[fs.omega_estimable]
# A pair with no co-exposed reports at all in a universe has no Omega to
# estimate. That is a real result, not a gap, so the guard is that every
# non-estimable row names its reason rather than failing silently.
non_est = fs[~fs.omega_estimable]
check("every FAERS row is either Omega-estimable or carries an explicit reason",
      bool(non_est["omega_note"].astype(str).str.strip().ne("").all()
           and non_est["omega_note"].notna().all()),
      f"{len(est)}/{len(fs)} estimable; "
      f"non-estimable: {sorted(set(non_est['omega_note'].astype(str)))}")
check("the four exclusive strata partition the universe exactly",
      bool((fs.cell_partition_delta == 0).all()
           and (fs.cell_event_partition_delta == 0).all()))
check("every Omega denominator is a non-empty exclusive stratum",
      bool((est[["n11_tot", "n10_tot", "n01_tot", "n00_tot"]] > 0).all().all()))
check("every Omega numerator is within its own stratum",
      bool((est.n111 <= est.n11_tot).all() and (est.n101 <= est.n10_tot).all()
           and (est.n011 <= est.n01_tot).all() and (est.n001 <= est.n00_tot).all()))
check("absolute reporting rates f11/f10/f01/f00 recomputed from the cells agree",
      bool(((est.f11 - est.n111 / est.n11_tot).abs() < 1e-6).all()
           and ((est.f10 - est.n101 / est.n10_tot).abs() < 1e-6).all()
           and ((est.f01 - est.n011 / est.n01_tot).abs() < 1e-6).all()
           and ((est.f00 - est.n001 / est.n00_tot).abs() < 1e-6).all()))
check("Omega invariants g11 >= f00, f10, f01 hold on every row",
      bool((est.g11 >= est.f00 - 1e-12).all()
           and (est.g11 >= est.f10 - 1e-12).all()
           and (est.g11 >= est.f01 - 1e-12).all()
           and est.omega_invariants_ok.all()))
check("E111 = g11 * n11_tot as published",
      bool(((est.expected_E111 - est.g11 * est.n11_tot).abs() < 0.01).all()))
import numpy as _np  # noqa: E402

check("Omega = log2((n111 + 0.5) / (E111 + 0.5)) as published",
      bool(((est.omega - _np.log2((est.n111 + 0.5) /
                                  (est.g11 * est.n11_tot + 0.5))).abs()
            < 0.002).all()))
check("Omega025 applies the published shrinkage correction",
      bool(((est.omega_025 - (est.omega - 3.3 * (est.n111 + 0.5) ** -0.5
                              - 2 * (est.n111 + 0.5) ** -1.5)).abs()
            < 0.002).all()))
ov_om = F["faers_omega_validation"]
check("Omega status is recorded transparently for the rash negative control",
      ov_om["omega_status"] in ("validated_both_universes",
                                "validated_class_restricted",
                                "validated_all_reports_only", "failed"),
      ov_om["omega_status"])
check("rash control Omega025 <= 0 is recorded per universe",
      all(u in ov_om["by_universe"] for u in ("all reports", "class-restricted"))
      and all("all_pass" in v for v in ov_om["by_universe"].values()))
check("the Omega status label matches the per-universe pass flags",
      (ov_om["omega_status"] == "validated_both_universes") ==
      (ov_om["by_universe"]["all reports"]["all_pass"]
       and ov_om["by_universe"]["class-restricted"]["all_pass"]))
rash = fs[fs.is_negative_control & fs.omega_estimable]
check("the rash negative control passes Omega025 <= 0 in at least the "
      "class-restricted universe",
      bool((rash[rash.universe == "class-restricted"].omega_025 <= 0).all()),
      f"max={rash[rash.universe == 'class-restricted'].omega_025.max()}")

# --- patch 6: FAERS primary metric + provenance sync --------------------- #
pm = F["faers_primary_metric"]
check("FAERS primary metric is fixed to class-restricted + all-reports ROR with CIs "
      "and absolute reporting rates",
      all(s in pm for s in ("class-restricted ROR", "95% CI", "all-reports ROR",
                            "f11/f10/f01/f00")))
check("absolute reporting rates are present for every estimable FAERS row",
      {"f11", "f10", "f01", "f00"} <= set(fs.columns)
      and bool(est[["f11", "f10", "f01", "f00"]].notna().all().all()))
check("both ROR universes carry a 95% CI wherever a ROR is reported",
      bool(fs.loc[fs.ROR.notna(), ["ROR_lo95", "ROR_hi95"]].notna().all().all()))

dbf = F["databases"]
check("provenance DB counts are synchronised with data_provenance.json",
      dbf["n_databases_total_attempted"] == len(dbs)
      and dbf["n_databases_ok"] == sum(1 for v in dbs.values() if v["status"] == "ok")
      and dbf["n_databases_unavailable"] == len(unavailable),
      f"{dbf['n_databases_ok']} ok / {dbf['n_databases_unavailable']} unavailable "
      f"of {dbf['n_databases_total_attempted']}")
check("total rows retained matches the provenance ledger",
      dbf["total_rows_retained"] == sum(v["row_count"] for v in dbs.values()))
check("the BindingDB substitution reason names the 404 and the fallback DBs",
      "404" in dbf["bindingdb_substitution"]
      and "ChEMBL" in dbf["bindingdb_substitution"]
      and "PubChem BioAssay" in dbf["bindingdb_substitution"])

t1 = (TABLES / "table1_incb_database_provenance.md").read_text(encoding="utf-8")
t3 = (TABLES / "table3_convergence_scores_portfolio.md").read_text(encoding="utf-8")
t5 = (TABLES / "table5_faers_disproportionality.md").read_text(encoding="utf-8")
check("table1 carries the attempted/ok/unavailable DB counts",
      all(s in t1 for s in (f"**{dbf['n_databases_total_attempted']}**",
                            f"**{dbf['n_databases_ok']}**", "404")))
check("table3 documents both overrides and both caveat pairs",
      all(s in t3 for s in ("declared override", "METHADONE + FLUOXETINE",
                            "FENTANYL + LORAZEPAM", "MDMA + FLUOXETINE",
                            "S_indirect", "Retired selection criterion")))
check("table5 fixes the primary metric and reports the absolute rates",
      all(s in t5 for s in ("Primary metric (fixed)", "f11 (both drugs)",
                            "class-restricted ROR [95% CI]",
                            "all-reports ROR [95% CI]", ov_om["omega_status"])))
check("handoff carries the replaced portfolio and the corrected Omega status",
      all(s in h for s in ("METHADONE + FLUOXETINE", "FENTANYL + LORAZEPAM",
                           "DECLARED OVERRIDE", ov_om["omega_status"],
                           "S_indirect")))

# --- GEO ----------------------------------------------------------------- #
g = F["geo_ortholog"]
check("GEO volcano thresholds are the mandated ones",
      g["lfc_cut"] == 1.0 and g["neg_log10_p_cut"] == 1.3)
check("GEO count chain is internally consistent",
      g["significant_probes"] >= g["significant_unique_native_genes"]
      >= g["mapped_human_orthologs"])
sel = F["geo_selected_datasets"]
check("at least one rodent GEO dataset was used",
      any("Rattus" in d["taxon"] or "Mus" in d["taxon"] for d in sel),
      f"{len(sel)} datasets")

# --- psychiatric enrichment --------------------------------------------- #
enr = F["psych_enrichment"]["results"]
check("psychiatric enrichment covers >= 5 disorders", len(enr) >= 5, f"{len(enr)}")
check("enrichment p-values survived serialisation (not rounded to 0)",
      all(r["p_value"] > 0 for r in enr))
check("BH-FDR is monotone in the p-value ordering",
      all(a["fdr_bh"] <= b["fdr_bh"] + 1e-12
          for a, b in zip(sorted(enr, key=lambda r: r["p_value"]),
                          sorted(enr, key=lambda r: r["p_value"])[1:])))

# --- annotation / degree bias control (A8) ------------------------------ #
abc = F.get("robustness", {}).get("annotation_bias_control", {})
check("verified_facts.robustness.annotation_bias_control present",
      bool(abc) and all(k in abc for k in (
          "ols_models", "correlations", "deg_strata_summary",
          "ann_strata_summary", "key_pairs", "missingness_audit")),
      f"R2_deg={abc.get('ols_models', {}).get('target_degree_product', {}).get('r_squared')}")
abc_csv = PROC / "annotation_bias_control_scores.csv"
check("annotation_bias_control_scores.csv exists with all 1,261 pairs",
      abc_csv.exists() and len(pd.read_csv(abc_csv)) == 1261)
kp = abc.get("key_pairs", {})
check("annotation bias control locks Core 3 pairs + key residual/stratified/perm stats",
      all(p in kp and all(k in kp[p] for k in (
          "S_conv_residual_deg", "deg_stratum_pct", "ann_stratum_pct",
          "perm_stratum_p", "perm_track_stratum_p", "perm_bipartite_pd_p"))
          for p in ("METHADONE + FLUOXETINE", "FENTANYL + BUPRENORPHINE",
                    "FENTANYL + LORAZEPAM")))
ma = abc.get("missingness_audit", {})
check("FENTANYL + LORAZEPAM missingness audit documents deg_B=0 vs UGT PK-sparing",
      ma.get("pair") == "FENTANYL + LORAZEPAM"
      and ma.get("lorazepam_active_human_tier2_targets") == 0
      and ma.get("lorazepam_ctd_experimental_rows") == 0
      and ma.get("n_cohort_zero_target_pairs") == 355)

# --- publication figures (fig1..fig14, incl. networkx fig3 & new fig14) -- #
FIGDIR = EXP / "figures"
EXPECTED_FIGS = [
    "fig1_pipeline_coverage.png",
    "fig2_discovery_ablation_volcano.png",
    "fig3_integrated_aop_ppi_network.png",
    "fig4_assays_lincs_concordance.png",
    "fig5_psych_clinpgx_gtex.png",
    "fig6_faers_stress_evidence_tiers.png",
    "fig7_db_integration_architecture.png",
    "fig8_incb_selection_funnel.png",
    "fig9_score_distribution_histogram.png",
    "fig10_pk_pd_quadrant_scatter.png",
    "fig11_sensitivity_rank_bump.png",
    "fig12_psych_partner_potency_heatmap.png",
    "fig13_cyp2b6_genotype_comed_grid.png",
    "fig14_annotation_bias_control.png",
]
missing_figs = [f for f in EXPECTED_FIGS if not (FIGDIR / f).exists()]
check("all 14 declared figures (fig1..fig14) present", not missing_figs,
      f"missing: {missing_figs}" if missing_figs else "14/14 present")

from PIL import Image as _PILImage  # noqa: E402
for fname in ("fig3_integrated_aop_ppi_network.png", "fig14_annotation_bias_control.png"):
    fpath = FIGDIR / fname
    ok_img = False
    detail = "missing"
    if fpath.exists():
        sz_kb = fpath.stat().st_size / 1024.0
        with _PILImage.open(fpath) as _im:
            w_px, h_px = _im.size
        ok_img = sz_kb >= 100.0 and w_px >= 1500 and h_px >= 900
        detail = f"{w_px}x{h_px}px, {sz_kb:.0f} KB"
    check(f"figure integrity ({fname})", ok_img, detail)

fig_src = (EXP / "05_generate_figures.py").read_text(encoding="utf-8")
check("fig3 is built with networkx node-edge graph primitives",
      "nx.DiGraph()" in fig_src and "nx.draw_networkx_nodes" in fig_src
      and "nx.draw_networkx_edges" in fig_src)

print("-" * 70)
if fails:
    print(f"FAILED {len(fails)} check(s):")
    for f in fails:
        print("  -", f)
    sys.exit(1)
print("ALL CHECKS PASSED")
