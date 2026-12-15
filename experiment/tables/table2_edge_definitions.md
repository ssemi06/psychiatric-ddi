# Table 2. Explicit edge definition table

| Edge type | Evidence tier | Pre-declared rule |
|---|---|---|
| Chemical -> human target | Tier 2 (solid) | ChEMBL/BindingDB human Ki/IC50/EC50/Kd < 10 uM, or PubChem BioAssay outcome = Active on a human target |
| Chemical -> gene (literature) | Tier 2/4 | CTD curated chemical-gene rows, then filtered to experimentally supported chem-gene pairs |
| Rodent DEG -> human network | Tier 3 (dashed) | GEO /log2FC/ >= 1.0 and -log10(p) > 1.3, mapped by MyGene.info homologene to human HGNC symbol |
| Protein <-> protein | Tier 4 (dotted) | STRING human combined_score >= 700, experimental/database sub-scores separated from text-mining-only edges |
| Target/gene -> pathway/AOP | Tier 4 (dotted) | shared KEGG/Reactome human pathway membership or AOP-Wiki MIE/KE/AO mapping, allowing cross-MIE -> shared KE convergence |

## CTD literature -> experimental noise reduction

| ctd_raw_rows | ctd_raw_unique_chem_gene | ctd_filtered_rows | ctd_filtered_unique_chem_gene | noise_reduction_pct |
|---|---|---|---|---|
| 34623 | 21389 | 1177 | 236 | 96.6 |

## GEO volcano and ortholog bridge counts

| total_probes | named_probes | significant_probes | significant_unique_native_genes | mapped_human_orthologs | unmapped_excluded | fdr_significant_probes | sensitivity_probes | sensitivity_unique_native_genes | sensitivity_mapped_human_orthologs | sensitivity_unmapped_excluded | lfc_cut | neg_log10_p_cut | lfc_cut_sensitivity | query_date | note |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 95184 | 95184 | 18 | 17 | 11 | 5 | 6 | 504 | 473 | 352 | 123 | 1.0 | 1.3 | 0.5 | 2026-12-14 | primary set = mandated /log2FC/>=1 & p<0.05 (Tier-3 network edges); sensitivity set = /log |

## GEO cut sensitivity analysis (primary |log2FC|>=1 vs sensitivity |log2FC|>=0.5)

| primary_cut_lfc | sensitivity_cut_lfc | axis3_term_in_use | sensitivity_spearman | sensitivity_spearman_rank_basis | top50_jaccard_primary_vs_sensitivity | n_pairs_rank_shift_gt10 |
|---|---|---|---|---|---|---|
| 1.0 | 0.5 | sensitivity tier (/log2FC/>=0.5) | 0.9378 | 0.9378 | 0.6129 | 1071 |

Spearman near 1.0 means the GEO cut choice does not drive the pair ranking, so the Axis-3 sensitivity tier is not doing the ranking work.