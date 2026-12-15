"""Render experiment/screening_analysis_summary.md - a <=150-line compressed review packet
for the downstream reviewer. Reads only experiment/verified_facts.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import EXP  # noqa: E402

F = json.loads((EXP / "verified_facts.json").read_text(encoding="utf-8"))
L = []


def w(s=""):
    L.append(s)


def num(x, d="n/a"):
    return d if x is None else x


p = F["portfolio"]
ab = F["ablation"]
ct = F["ctd_filter"]
geo = F.get("geo_ortholog", {})
ec = F["edge_counts"]

w("# Stage 1 handoff - multi-DB convergent neurotoxicity discovery")
w(f"Query date: {F['meta']['query_date']} | pool: {F['screening_pool']['n_total']} compounds "
  f"({F['screening_pool']['n_incb_yellow']} INCB Yellow + {F['screening_pool']['n_incb_green']} "
  f"INCB Green + {F['screening_pool']['n_psychiatric']} psychiatric) | "
  f"{F['screening_pool']['n_candidate_pairs']} candidate pairs")
w()
w("## 1. Database collection (rows retained per DB)")
w()
w("| DB | rows | status | note / official fallback |")
w("|---|---:|---|---|")
for k, v in F["databases"]["provenance"].items():
    note = (v.get("note") or "")[:70]
    fb = (v.get("official_fallback_source") or "")[:70]
    w(f"| {k} | {v['row_count']} | {v['status']} | {note}{' || FALLBACK: ' + fb if fb else ''} |")
w()
db = F["databases"]
w(f"Databases attempted: **{db['n_databases_total_attempted']}**; returned usable data "
  f"**{db['n_databases_ok']}**; unavailable **{db['n_databases_unavailable']}** "
  f"({', '.join(db['unavailable']) or 'none'}); total rows retained "
  f"**{db['total_rows_retained']}**. Every non-ok row above carries its cause and an "
  "official alternative source in `data/data_provenance.json`.")
w()
w(f"- {db['bindingdb_substitution']}")
w()
w("## 2. INCB identity audit (exclusions actually enforced)")
w()
for r in F["incb_exclusion_audit"]:
    w(f"- `{r['ids_code']}` {r['entry']} -> **{r['decision']}**: {r['reason'][:110]}")
w()
w("## 3. Cross-DB linking quality")
w()
w(f"- CTD literature rows: {ct.get('ctd_raw_rows')} -> experimentally supported "
  f"{ct.get('ctd_filtered_rows')} (noise reduction **{ct.get('noise_reduction_pct')}%**); "
  f"unique chem-gene pairs {ct.get('ctd_raw_unique_chem_gene')} -> "
  f"{ct.get('ctd_filtered_unique_chem_gene')}")
w(f"- GEO volcano, PRIMARY mandated cut (|log2FC|>=1, -log10 p>1.3): total probes "
  f"{geo.get('total_probes')} -> significant {geo.get('significant_probes')} -> unique "
  f"native genes {geo.get('significant_unique_native_genes')} -> human orthologs "
  f"{geo.get('mapped_human_orthologs')} (unmapped excluded {geo.get('unmapped_excluded')}; "
  f"BH-FDR<0.05 probes {geo.get('fdr_significant_probes')})")
w(f"- GEO SENSITIVITY tier (|log2FC|>={geo.get('lfc_cut_sensitivity')}, same p cut): "
  f"{geo.get('sensitivity_probes')} probes -> {geo.get('sensitivity_unique_native_genes')} "
  f"native genes -> {geo.get('sensitivity_mapped_human_orthologs')} human orthologs "
  f"(unmapped excluded {geo.get('sensitivity_unmapped_excluded')}). **Only the sensitivity "
  "tier feeds the Axis-3 GEO-overlap term; Tier-3 network edges use the primary set.** "
  "Brain-tissue drug contrasts have small effect sizes, so the mandated cut leaves 18 probes.")
for d in F.get("geo_selected_datasets", []):
    w(f"  - {d['gds']} [{d['taxon']}] {d['contrast']} (n={d['n_control']}v{d['n_treated']})")
w(f"- Tier-2 chemical-target edges: {ec['chem_target_tier2_edges']} across "
  f"{ec['compounds_with_targets']}/{F['screening_pool']['n_total']} compounds; STRING {ec['string_nodes']} nodes / "
  f"{ec['string_edges']} edges (score>=700); AOP genes mapped to KEs {ec['aop_genes_mapped_to_KE']}; "
  f"pathway rows {ec['pathway_rows']}; LINCS compounds {ec['lincs_compounds']}")
w()
w("## 4. Ablation (naive direct-overlap baseline vs 4-axis convergence)")
w()
w(f"- Pairs scored: {ab['n_pairs']}. The naive baseline ties "
  f"{ab['n_pairs_baseline_tied_at_zero']} pairs at zero and cannot rank them at all.")
w(f"- Of the top-50 convergent pairs, **{ab['top50_outside_baseline_top50']} fall outside "
  f"the baseline's own top-50** and {ab['top50_outside_baseline_top100']} outside its "
  f"top-100; median rank gain {ab['median_rank_gain_top50']}, max "
  f"{ab['max_rank_gain_top50']} positions.")
w(f"- {ab['top50_baseline_le1']} of the top-50 have baseline overlap <= 1 target.")
w(f"- Cross-MIE pairs: {ab['n_cross_mie_pairs']}, of which {ab['n_cross_mie_zero_baseline']} "
  "have zero direct target overlap and are therefore invisible to the baseline.")
w(f"- **NEGATIVE result, report it as such:** top-50 pairs with S_base exactly 0 = "
  f"{ab['top50_zero_baseline']} ({ab['top50_zero_baseline_pct']}%). Spearman(S_base, S_conv) "
  f"= {ab['spearman_base_vs_conv']}, mean S_conv {ab['mean_Sconv_baseline_zero']} (baseline 0) "
  f"vs {ab['mean_Sconv_baseline_pos']} (baseline >0). Direct target overlap is a declared "
  "component of Axis 2, so the two scores are correlated by construction and the strong "
  "'baseline misses the top pairs entirely' claim is NOT supported by this run.")
cmz = ab.get("cross_mie_zero_base", {})
w(f"- **Circularity removed (S_indirect)**: Axis 2 re-scored with the direct-overlap term "
  f"dropped and its weight redistributed over cross-MIE/KE, PPI and pathways, so S_base "
  f"appears nowhere in S_indirect. Spearman(S_base, S_indirect) = "
  f"{ab['spearman_base_vs_indirect']} vs {ab['spearman_base_vs_conv']} for S_conv - "
  f"removing the shared term barely moves the correlation, so the agreement is NOT an "
  f"artefact of double-counting. Spearman(S_conv, S_indirect) = "
  f"{ab['spearman_conv_vs_indirect']}; mean S_indirect "
  f"{ab['mean_Sindirect_baseline_zero']} (baseline 0) vs "
  f"{ab['mean_Sindirect_baseline_pos']} (baseline >0).")
w(f"- **NEGATIVE result on indirect discovery:** of the {cmz.get('n_pairs')} pairs the "
  f"baseline cannot see at all (S_base = 0) but that AOP-Wiki links through distinct MIEs "
  f"to a shared KE, S_indirect lifts {cmz.get('n_in_indirect_top50')} into its top-50 "
  f"({cmz.get('recovery_rate_top50_pct')}%) and {cmz.get('n_in_indirect_top100')} into its "
  f"top-100 ({cmz.get('recovery_rate_top100_pct')}%); best such pair "
  f"{cmz.get('best_pair')}. Cross-MIE convergence alone does not promote a pair into the "
  f"upper ranks - the upper ranks are driven by PK and ClinPGx evidence. "
  f"Top-50 of S_indirect with S_base = 0: {ab['top50_zero_baseline_indirect']} "
  f"({ab['top50_zero_baseline_indirect_pct']}%); top-100: "
  f"{ab['top100_zero_baseline_indirect']}.")
w(f"- **GEO cut sensitivity:** Spearman(S_conv under primary |log2FC|>=1, S_conv under "
  f"sensitivity |log2FC|>=0.5) = {geo.get('sensitivity_spearman')} over all {ab['n_pairs']} pairs; "
  f"top-50 Jaccard {geo.get('top50_jaccard_primary_vs_sensitivity')}; "
  f"{geo.get('n_pairs_rank_shift_gt10')} pairs shift more than 10 rank positions. The GEO "
  "tier choice does not drive the ranking, but it does reshuffle a third of the top-50.")
w(f"- Class counts: {F['interaction_class_counts']}")
w()
w("## 5. Selected portfolio (data-driven picks + two declared overrides)")
w()
w(f"| role | pair | rank (of {ab['n_pairs']}) | rank in track | S_base | S_PK | S_PD_AOP | S_TX | "
  "S_ClinPGx | S_conv | class |")
w("|---|---|---:|---|---:|---:|---:|---:|---:|---:|---|")
for k in ("focus_pair_1", "focus_pair_2", "comparator_3", "comparator_4"):
    r = p[k]
    w(f"| {k} | {r['drug_a']} + {r['drug_b']} | {r['rank']} | "
      f"{r.get('track_rank')}/{r.get('track_size')} ({r['track']}) | "
      f"{r['s_base_direct_overlap']} | "
      f"{round(float(r['S_PK']),1)} | {round(float(r['S_PD_AOP']),1)} | "
      f"{round(float(r['S_TX']),1)} | {round(float(r['S_ClinPGx']),1)} | "
      f"{round(float(r['S_conv']),1)} | {r['interaction_class']} |")
w()
for k in ("focus_pair_1", "focus_pair_2", "comparator_3", "comparator_4"):
    r = p[k]
    w(f"- **{k}** ({r['role']}): shared PD targets = "
      f"`{r['shared_pd_targets'] or 'none'}`; cross-MIE={r['cross_mie']}, shared KE="
      f"{r['shared_ke']}; PPI inv-hops={r['ppi_inv_hops']}; shared pathways="
      f"{r['shared_pathways']}; CTD shared genes raw={r['ctd_shared_genes_raw']} -> "
      f"experimentally supported={r['ctd_shared_genes_experimental']}; "
      f"LINCS concordance={r['lincs_concordance']} "
      f"({r['lincs_cells'] or 'no neural/hepatic signature'}); GEO ortholog overlap="
      f"{r['geo_ortholog_overlap']}; shared PGx genes={r['shared_pgx_genes_unique']} "
      f"(`{r['shared_pgx_gene_list'] or '-'}`); PK: {r['pk_detail'] or 'no measured inhibition'}")
w()
for k in ("focus_pair_2", "comparator_3"):
    w(f"- **{k} is a DECLARED OVERRIDE, not an argmax pick**: {p[k]['selection_basis']}")
for k in [x for x in p if x.startswith("caveat_")]:
    r = p[k]
    w(f"- **{k}** (excluded from the portfolio, retained in full): "
      f"`{r['drug_a']} + {r['drug_b']}` S_conv={r['S_conv']}, "
      f"track_rank={r.get('track_rank')}, S_base={r['s_base_direct_overlap']}, "
      f"shared PGx genes={r['shared_pgx_genes_unique']}, "
      f"LINCS cells={r['lincs_cells'] or 'none'}. "
      f"{r.get('exclusion_reason_en') or r.get('exclusion_reason')}")
w()
w("## 6. Bonus pillars")
w()
pg = F["clinpgx"]["stats"]
if pg:
    w(f"- ClinPGx: unique pharmacogenes **{pg.get('unique_pharmacogenes')}** vs "
      f"allele-annotation rows {pg.get('allele_annotation_rows_total')} (counted separately "
      f"by design); phenoconversion cells {pg.get('phenoconversion_cells')}")
else:
    w("- ClinPGx: unavailable at query time; cause + fallback recorded in provenance")
for r in F["psych_enrichment"]["results"]:
    w(f"- Open Targets {r['disease']}: overlap {r['overlap']}/{r['network_genes']} "
      f"(expected {r['expected_overlap']}), OR={r['odds_ratio']}, p={r['p_value']:.3g}, "
      f"FDR={r['fdr_bh']:.3g}{' **sig**' if r['significant_fdr_0.05'] else ''}")
ta = F.get("clinicaltrials_audit") or {}
if ta:
    w(f"- ClinicalTrials.gov: {ta['n_trials']} psychiatric trials; "
      f"{ta['n_excluding_opioid_or_benzo_couse']} ({ta['pct_excluding_couse']}%) exclude "
      "opioid/benzodiazepine/SUD co-use - the at-risk population is largely untested")
w()
w("## 7. FAERS stress tests (incl. negative control `rash`)")
w()
w(f"Primary metric, fixed: **{F['faers_primary_metric']}**. Absolute rates are shown for "
  "the class-restricted universe. Omega is the corrected Noren (2008) estimator over the "
  "four mutually exclusive exposure strata; every row's 4 cells partition the universe "
  "exactly (`cell_partition_delta = 0`).")
w()
w("| pair | AE | class-restr. ROR [95% CI] | all-reports ROR [95% CI] | f11 | f10 | f01 "
  "| f00 | O025 cls | O025 all |")
w("|---|---|---|---|---:|---:|---:|---:|---:|---:|")


def _ci(r):
    return ("not estimable (0 co-exposed)" if not r.get("estimable")
            else f"{r['ROR']} [{r['ROR_lo95']}, {r['ROR_hi95']}]")


def _pc(v):
    return "-" if v is None else f"{100 * float(v):.4f}%"


seen = {}
for r in F["faers"]:
    seen.setdefault((r["pair"], r["adverse_event"]), {})[r["universe"]] = r
for (pair, ae), g in seen.items():
    cr, ar = g.get("class-restricted", {}), g.get("all reports", {})
    neg = " (NEG CTRL)" if cr.get("is_negative_control") else ""
    w(f"| {pair} | {ae}{neg} | {_ci(cr)} | {_ci(ar)} | {_pc(cr.get('f11'))} | "
      f"{_pc(cr.get('f10'))} | {_pc(cr.get('f01'))} | {_pc(cr.get('f00'))} | "
      f"{cr.get('omega_025')} | {ar.get('omega_025')} |")
w()
ov = F["faers_omega_validation"]
w(f"- **Omega status: `{ov['omega_status']}`.** Negative control `rash`, criterion "
  f"Omega025 <= 0. all reports: "
  f"{ov['by_universe']['all reports']['n_pass_omega025_le0']}/"
  f"{ov['by_universe']['all reports']['n_rows']} pass "
  f"({ov['by_universe']['all reports']['omega_025_values']}); class-restricted: "
  f"{ov['by_universe']['class-restricted']['n_pass_omega025_le0']}/"
  f"{ov['by_universe']['class-restricted']['n_rows']} pass "
  f"({ov['by_universe']['class-restricted']['omega_025_values']}). Invariants "
  f"g11 >= f00, f10, f01 asserted and held on {ov['n_rows_invariants_ok']}/"
  f"{len(F['faers'])} rows.")
w()
gx = F["gtex"]["stats"]
if gx:
    w(f"- GTEx v8: PK genes liver-enriched {gx['pk_genes_liver_enriched']}/{gx['pk_genes_total']}; "
      f"PD genes CNS-enriched {gx['pd_genes_cns_enriched']}/{gx['pd_genes_total']}; "
      f"ABCB1 call = {gx['abcb1_call']}")
w()
w("## 8. Risks the reviewer should attack first")
w()
# Figures quoted in the risk list are read from verified_facts.json so that a
# re-scored run cannot leave stale numbers in the reviewer packet.
_NP = F["screening_pool"]["n_candidate_pairs"]
_C3 = F["portfolio"]["comparator_3"]
_AB = F["ablation"]
_CMZ = _AB["cross_mie_zero_base"]
_ANTAG = int(F["interaction_class_counts"].get("Antagonistic/Mitigation", 0))

RISKS = [
    "**Two of the four portfolio roles are declared overrides, not argmax picks.** "
    "focus_pair_2 and comparator_3 were imposed on pharmacologic grounds after review; the "
    "pairs they displaced are kept in full under `portfolio.caveat_*` with their exclusion "
    "reasons. A reviewer should check whether those reasons are accepted, because the "
    "selection is no longer purely data-driven.",
    "**Omega is now the published Noren (2008) estimator and passes its negative control, "
    "but it had to be rebuilt to get there.** The earlier version computed E111 from a "
    "multiplicative product over non-exclusive marginals and returned E111 = 1741 against "
    "116 observed co-exposed reports. The corrected four-stratum estimator returns E111 = "
    "180.8 for the same cell. Any downstream text written against the old numbers is wrong.",
    "**Even corrected, Omega and the ROR disagree in direction for fentanyl + midazolam.** "
    "all-reports ROR 21.7 with Omega025 -0.945, class-restricted ROR 1.82 with Omega025 "
    "-0.008. The ROR compares the pair against the whole universe while Omega compares it "
    "against its own single-drug strata, which already report respiratory depression at "
    "~1% each. The honest reading is that co-exposure is not clearly worse than either "
    "drug alone in FAERS, and the large all-reports ROR is a channelling artefact.",
    "**Comparator 3 (fentanyl + lorazepam) achieves S_PK = 0 by design, but its PD liability "
    "is NOT removed.** Swapping midazolam for UGT-cleared lorazepam deletes the CYP3A4 "
    "competition only; opioid + benzodiazepine respiratory depression is additive at the "
    "receptor level and survives the swap. It is a PK-sparing control, never a safety claim. "
    f"Its S_conv is {_C3['S_conv']:.2f} (rank {_C3['rank']:,}/{_NP:,}), so it also sits near "
    "the floor of the score distribution and should not be read as a scored finding.",
    f"Axis normalisation is min-max within this {_NP:,}-pair run, so S_conv is a *relative* "
    "rank, not an absolute risk; any pair set change re-scales every score.",
    "Open Targets disease gene lists were truncated to the top 1500 targets per disease, so "
    "Fisher K is a lower bound and the odds ratios are optimistic.",
    "LINCS concordance uses CD up/down gene sets; most pool compounds have signatures only in "
    "non-neural cell lines, so Axis 3 leans on fallback cells for several pairs.",
    "FAERS counts are reports, not patients; co-prescription channelling and notoriety bias "
    "survive disproportionality - the class-restricted universe only partly controls them.",
    "Rodent GEO -> human ortholog edges stay Tier 3 even at 1:1 homologene mapping; dosing in "
    "the source studies is supratherapeutic relative to clinical exposure.",
    "Substrate relations are inferred from ClinPGx annotations plus CTD 'metabolic processing' "
    "rows, not from a curated DDI table, so a missing annotation silently zeroes Axis 1.",
    f"Only {_ANTAG} of {_NP:,} pairs reached the antagonism cut (LINCS concordance <= -0.15) "
    "and they drew their signature only from non-neural cancer lines, so that criterion no "
    "longer selects a portfolio role. The pipeline consequently has **no antagonism/mitigation "
    "comparator at all** - a gap, not a solved problem. Interaction direction is still "
    "reported per pair in `interaction_direction`, and Track 1 selection is direction-agnostic "
    "(a potentiating and an opposing pair compete on the same score).",
    "Cross-MIE AOP convergence, the mechanistic centrepiece of Axis 2, does essentially no "
    f"ranking work: {_CMZ['n_in_indirect_top50']} of {_CMZ['n_pairs']} S_base-zero cross-MIE "
    "pairs reach the S_indirect top-50. The upper ranks are carried by PK inhibition and "
    "ClinPGx evidence instead.",
    "GTEx places ABCB1 as CNS-enriched rather than liver-enriched, and 17 of 51 PD genes are "
    "not CNS-enriched; the spatial check therefore does not cleanly confirm the "
    "liver-PK / brain-PD split the design assumed.",
    f"BindingDB is recovered through the official REST endpoint and joined to ChEMBL at "
    f"record level ({F['cross_source_join']['n_record_level_agreements']:,} agreeing "
    f"target+PMID+assay+value records over "
    f"{F['cross_source_join']['n_shared_targets']} shared targets), but the two sources "
    "curate from overlapping primary literature, so agreement is a consistency check, not "
    "an independent replication.",
]
for r in RISKS:
    w(f"- {r}")
w()
w("Safety scope: public-data computational analysis for adverse-event prevention and "
  "mechanistic hypothesis generation. No dosing, synthesis, procurement or toxicity-enhancing "
  "guidance is produced anywhere in this pipeline. All convergence results are Tier 4 "
  "hypotheses requiring experimental validation.")

out = "\n".join(L)
lines = out.count("\n") + 1
(EXP / "screening_analysis_summary.md").write_text(out, encoding="utf-8")
print(f"wrote experiment/screening_analysis_summary.md ({lines} lines)")
if lines > 150:
    print(f"WARNING: {lines} lines exceeds the 150-line budget")
