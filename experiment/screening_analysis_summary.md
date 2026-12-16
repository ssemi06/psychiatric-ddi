# Stage 1 handoff - multi-DB convergent neurotoxicity discovery
Query date: 2026-12-14 | pool: 64 compounds (17 INCB Yellow + 33 INCB Green + 14 psychiatric) | 1261 candidate pairs

## 1. Database collection (rows retained per DB)

| DB | rows | status | note / official fallback |
|---|---:|---|---|
| PubChem (PUG REST) + INCB Yellow/Green List | 64 | ok | 0 mismatches; core5=5/5 |
| INCB exclusion & identity audit | 14 | ok |  |
| UniProt | 63 | ok |  |
| PubChem BioAssay | 64 | ok |  |
| ChEMBL | 5407 | ok |  |
| BindingDB | 78738 | ok | Recovered via official BindingDB REST (/rest/getLigandsByUniprots, cut |
| CTD (Comparative Toxicogenomics Database) | 34623 | ok |  || FALLBACK: CTD bulk download CTD_chem_gene_ixns.tsv.gz (https://ctdbase.org/downl |
| AOP-Wiki | 10389 | ok |  |
| LINCS L1000 (CD signatures) | 116 | ok | 28/64 pool compounds have an L1000 perturbagen signature || FALLBACK: SigCom LINCS metadata API https://maayanlab.cloud/sigcom-lincs/metadat |
| STRING | 198 | ok |  |
| KEGG | 754 | ok |  |
| Reactome | 307 | ok |  |
| ClinPGx (PharmGKB) | 1007 | ok |  || FALLBACK: ClinPGx curated bulk downloads https://www.clinpgx.org/downloads (clin |
| Open Targets Platform | 11931 | ok |  || FALLBACK: Open Targets FTP parquet releases https://platform.opentargets.org/dow |
| ClinicalTrials.gov | 695 | ok |  |
| openFDA FAERS | 98 | ok |  |
| GTEx v8 | 441 | ok |  |
| DailyMed | 64 | ok |  |
| PubMed (NCBI E-utilities) | 9038 | ok |  |
| GEO (NCBI Gene Expression Omnibus) | 95184 | ok |  |
| MyGene.info | 359 | ok | 116 rodent symbols unmapped and excluded |
| TWOSIDES (nSIDES) | 27 | ok | External post-hoc cross-check only; never enters Stage-1 scoring; 249, || FALLBACK: https://nsides.io/ |

Databases attempted: **22**; returned usable data **22**; unavailable **0** (none); total rows retained **249581**. Every non-ok row above carries its cause and an official alternative source in `data/data_provenance.json`.

- BindingDB recovered via official REST endpoint (https://bindingdb.org/rest/getLigandsByUniprots, cutoff <= 10,000 nM) across all 10 target UniProt accessions (78,738 target-level ligand affinity rows retained; 22/22 databases usable (including TWOSIDES)) after the legacy axis2 SOAP bridge returned HTTP 404. Compound-level pChEMBL scoring edges in pair_convergence_scores.csv remain anchored to ChEMBL REST (5,407 rows) + PubChem BioAssay (64 rows), while BindingDB REST provides independent target-level affinity coverage.

## 2. INCB identity audit (exclusions actually enforced)

- `PM 017` 4-METHYLAMINOREX -> **EXCLUDED**: cis stereochemistry not confirmed in INCB entry; 1:1 structural mapping unsafe
- `PT 002` TETRAHYDROCANNABINOL -> **EXCLUDED**: entry covers multiple isomers; no unique structure
- `NC 001` CANNABIS / CANNABIS RESIN (NC 001, NC 008) -> **EXCLUDED**: plant material / mixture, not a single chemical entity
- `NC 003` COCA LEAF -> **EXCLUDED**: plant material / mixture
- `NO 001` OPIUM -> **EXCLUDED**: plant-derived mixture
- `NC 020` CONCENTRATE OF POPPY STRAW -> **EXCLUDED**: process mixture
- `NC 020-NC 065` CPS statistical codes -> **EXCLUDED**: INCB statistical reporting codes, not chemical entities
- `NX 010-NX 040` NX statistical codes -> **EXCLUDED**: INCB statistical reporting codes, not chemical entities
- `abbrev` DMA -> **NAME-TRAP**: abbreviation; resolve by full chemical name only (2,5-dimethoxyamfetamine)
- `abbrev` DOC -> **NAME-TRAP**: abbreviation; resolve by full chemical name only
- `abbrev` PMA -> **NAME-TRAP**: abbreviation; resolve by full chemical name only (p-methoxyamfetamine)
- `PC 016` CLONAZOLAM -> **TYPO-CORRECTED**: INCB PDF prints CAS 33887-0-4; correct CAS is 33887-02-4
- `CTD-trap` Duloxetine -> **QUERY-RULE**: CTD stores salt names (Duloxetine Hydrochloride); query by MeSH/CAS, never raw name
- `PubMed-trap` clinical trial counting -> **QUERY-RULE**: inspect abstracts; exclude in-silico simulations mis-indexed as RCTs

## 3. Cross-DB linking quality

- CTD literature rows: 34623 -> experimentally supported 1177 (noise reduction **96.6%**); unique chem-gene pairs 21389 -> 236
- GEO volcano, PRIMARY mandated cut (|log2FC|>=1, -log10 p>1.3): total probes 95184 -> significant 18 -> unique native genes 17 -> human orthologs 11 (unmapped excluded 5; BH-FDR<0.05 probes 6)
- GEO SENSITIVITY tier (|log2FC|>=0.5, same p cut): 504 probes -> 473 native genes -> 352 human orthologs (unmapped excluded 123). **Only the sensitivity tier feeds the Axis-3 GEO-overlap term; Tier-3 network edges use the primary set.** Brain-tissue drug contrasts have small effect sizes, so the mandated cut leaves 18 probes.
  - GDS1608 [Rattus norvegicus] protocol: 1 h access vs control (n=21v21)
  - GDS5047 [Homo sapiens] agent: cocaine vs control (n=30v30)
  - GDS2815 [Mus musculus] agent: morphine vs saline (n=12v24)
- Tier-2 chemical-target edges: 59049 across 55/64 compounds; STRING 59 nodes / 198 edges (score>=700); AOP genes mapped to KEs 40; pathway rows 1061; LINCS compounds 28

## 4. Ablation (naive direct-overlap baseline vs 4-axis convergence)

- Pairs scored: 1261. The naive baseline ties 726 pairs at zero and cannot rank them at all.
- Of the top-50 convergent pairs, **32 fall outside the baseline's own top-50** and 20 outside its top-100; median rank gain 42.5, max 491 positions.
- 10 of the top-50 have baseline overlap <= 1 target.
- Cross-MIE pairs: 663, of which 215 have zero direct target overlap and are therefore invisible to the baseline.
- **NEGATIVE result, report it as such:** top-50 pairs with S_base exactly 0 = 1 (2.0%). Spearman(S_base, S_conv) = 0.6513, mean S_conv 10.295 (baseline 0) vs 24.028 (baseline >0). Direct target overlap is a declared component of Axis 2, so the two scores are correlated by construction and the strong 'baseline misses the top pairs entirely' claim is NOT supported by this run.
- **Circularity removed (S_indirect)**: Axis 2 re-scored with the direct-overlap term dropped and its weight redistributed over cross-MIE/KE, PPI and pathways, so S_base appears nowhere in S_indirect. Spearman(S_base, S_indirect) = 0.5861 vs 0.6513 for S_conv - removing the shared term barely moves the correlation, so the agreement is NOT an artefact of double-counting. Spearman(S_conv, S_indirect) = 0.9936; mean S_indirect 10.54 (baseline 0) vs 22.54 (baseline >0).
- **NEGATIVE result on indirect discovery:** of the 215 pairs the baseline cannot see at all (S_base = 0) but that AOP-Wiki links through distinct MIEs to a shared KE, S_indirect lifts 0 into its top-50 (0.0%) and 5 into its top-100 (2.3%); best such pair ZOLPIDEM + DULOXETINE (S_indirect=38.883). Cross-MIE convergence alone does not promote a pair into the upper ranks - the upper ranks are driven by PK and ClinPGx evidence. Top-50 of S_indirect with S_base = 0: 1 (2.0%); top-100: 8.
- **GEO cut sensitivity:** Spearman(S_conv under primary |log2FC|>=1, S_conv under sensitivity |log2FC|>=0.5) = 0.9378 over all 1261 pairs; top-50 Jaccard 0.6129; 1071 pairs shift more than 10 rank positions. The GEO tier choice does not drive the ranking, but it does reshuffle a third of the top-50.
- Class counts: {'Weak': 675, 'Strong': 253, 'Moderate': 251, 'Counterexample (Filtered Out)': 80, 'Antagonistic/Mitigation': 2}

## 5. Selected portfolio (data-driven picks + two declared overrides)

| role | pair | rank (of 1261) | rank in track | S_base | S_PK | S_PD_AOP | S_TX | S_ClinPGx | S_conv | class |
|---|---|---:|---|---:|---:|---:|---:|---:|---:|---|
| focus_pair_1 | FENTANYL + BUPRENORPHINE | 127 | 1/561 (INCB Yellow x INCB Green) | 4 | 0.0 | 49.0 | 0.0 | 70.0 | 32.2 | Strong |
| focus_pair_2 | METHADONE + FLUOXETINE | 3 | 3/700 (INCB x Psychiatric co-med) | 2 | 73.1 | 39.2 | 52.3 | 78.8 | 60.2 | Strong |
| comparator_3 | FENTANYL + LORAZEPAM | 1033 | 358/561 (INCB Yellow x INCB Green) | 0 | 0.0 | 0.0 | 0.0 | 18.4 | 4.6 | Weak |
| comparator_4 | PHENTERMINE + FLUVOXAMINE | 512 | 429/700 (INCB x Psychiatric co-med) | 0 | 0.0 | 2.4 | 62.3 | 14.0 | 16.7 | Counterexample (Filtered Out) |

- **focus_pair_1** (Interaction Track 1 - Cross-MIE AOP convergence, potentiating or opposing, over central, peripheral and nociceptive endpoints): shared PD targets = `KCNH2|OPRD1|OPRK1|OPRM1`; cross-MIE=1, shared KE=21; PPI inv-hops=5.0; shared pathways=16; CTD shared genes raw=9 -> experimentally supported=3; LINCS concordance=0.0 (no neural/hepatic signature); GEO ortholog overlap=0; shared PGx genes=4 (`COMT|CYP3A4|OPRM1|UGT2B7`); PK: no measured inhibition
- **focus_pair_2** (Synergy Track 2 - Opioid PK amplification + serotonergic/cardiac neurotoxicity hub): shared PD targets = `KCNH2|OPRK1`; cross-MIE=1, shared KE=15; PPI inv-hops=14.0; shared pathways=14; CTD shared genes raw=18 -> experimentally supported=1; LINCS concordance=0.0 (CONSENSUS(consensus)); GEO ortholog overlap=21; shared PGx genes=3 (`ABCB1|CYP2D6|SLC6A4`); PK: METHADONE-|ABCB1->FLUOXETINE(p=5.1);FLUOXETINE-|CYP2D6->METHADONE(p=6.2);FLUOXETINE-|CYP2C19->METHADONE(p=7.4);FLUOXETINE-|CYP3A4->METHADONE(p=5.4)
- **comparator_3** (PK-sparing comparator): shared PD targets = `none`; cross-MIE=0, shared KE=0; PPI inv-hops=0.0; shared pathways=0; CTD shared genes raw=0 -> experimentally supported=0; LINCS concordance=0.0 (VCAP(other)); GEO ortholog overlap=0; shared PGx genes=0 (`-`); PK: no measured inhibition
- **comparator_4** (Counterexample filtered out by experimental evidence): shared PD targets = `none`; cross-MIE=0, shared KE=0; PPI inv-hops=1.0; shared pathways=3; CTD shared genes raw=3 -> experimentally supported=0; LINCS concordance=-0.0078 (CONSENSUS(consensus);HA1E(other)); GEO ortholog overlap=25; shared PGx genes=0 (`-`); PK: no measured inhibition

- **focus_pair_2 is a DECLARED OVERRIDE, not an argmax pick**: declared override: Focus 2 is the highest-ranked INCB x psychiatric pair that is free of a pharmacologic self-contradiction. The data-driven rank-1 pair (MDMA + FLUOXETINE) is retained under portfolio.caveat_pk_pd_conflict.
- **comparator_3 is a DECLARED OVERRIDE, not an argmax pick**: declared override: The former antagonism comparator rested on a single LINCS concordance of -0.167 measured only in non-neural cancer lines (A549;VCAP). A transcriptomic antagonism call from non-neural cell lines cannot support a neurotoxicity mitigation claim, so that criterion is retired. Comparator 3 is instead a PK-sparing control: Focus 1's CYP3A4-competing partner (MIDAZOLAM) is swapped for LORAZEPAM, which is cleared by UGT glucuronidation, giving S_PK = 0 while the PD liability of an opioid + benzodiazepine pair - additive respiratory depression at the receptor level - remains entirely intact.
- **caveat_pk_pd_conflict** (excluded from the portfolio, retained in full): `MDMA + FLUOXETINE` S_conv=66.246, track_rank=1, S_base=5, shared PGx genes=0, LINCS cells=CONSENSUS(consensus). Data-driven rank 1, but pharmacologically self-contradictory: fluoxetine's SERT blockade is the same action that blunts the SERT-mediated neurotoxicity of MDMA it is supposed to amplify. A PK-PD conflict pair. Corroboration is also absent: shared_pgx_genes_unique = 0 and zero FAERS co-reports of serotonin syndrome. Excluded from the Focus role and reported as a caveat instead of being deleted.
- **caveat_retired_antagonism_pick** (excluded from the portfolio, retained in full): `MIDAZOLAM + RISPERIDONE` S_conv=18.514, track_rank=388, S_base=1, shared PGx genes=0, LINCS cells=A549(other);VCAP(other). Only 2 of 1261 pairs met the cut and they drew their signature exclusively from non-neural cancer lines (A549, VCAP, MCF7). The class label is still computed and reported for transparency, but it no longer selects a portfolio role.

## 6. Bonus pillars

- ClinPGx: unique pharmacogenes **6** vs allele-annotation rows 216 (counted separately by design); phenoconversion cells 9
- Open Targets MDD: overlap 19/57 (expected 0.93), OR=32.122, p=2.17e-20, FDR=2.17e-19 **sig**
- Open Targets Bipolar disorder: overlap 15/57 (expected 0.49), OR=45.028, p=9.13e-19, FDR=4.57e-18 **sig**
- Open Targets Pain: overlap 16/57 (expected 0.84), OR=27.712, p=1.02e-16, FDR=3.39e-16 **sig**
- Open Targets Schizophrenia: overlap 16/57 (expected 1.02), OR=22.327, p=2.45e-15, FDR=6.13e-15 **sig**
- Open Targets Respiratory depression: overlap 3/57 (expected 0.01), OR=nan, p=2.37e-08, FDR=4.74e-08 **sig**
- Open Targets Opioid use disorder: overlap 4/57 (expected 0.04), OR=162.969, p=4.6e-08, FDR=7.66e-08 **sig**
- Open Targets Peripheral nervous system disorder: overlap 11/57 (expected 2.18), OR=6.087, p=8.82e-06, FDR=1.26e-05 **sig**
- Open Targets ADHD: overlap 7/57 (expected 0.8), OR=10.017, p=1.49e-05, FDR=1.86e-05 **sig**
- Open Targets Neuropathic pain: overlap 4/57 (expected 0.16), OR=29.272, p=1.86e-05, FDR=2.07e-05 **sig**
- Open Targets Substance use disorder: overlap 2/57 (expected 0.35), OR=5.905, p=0.0488, FDR=0.0488 **sig**
- ClinicalTrials.gov: 695 psychiatric trials; 292 (42.0%) exclude opioid/benzodiazepine/SUD co-use - the at-risk population is largely untested

## 7. FAERS stress tests (incl. negative control `rash`)

Primary metric, fixed: **class-restricted ROR [95% CI] + all-reports ROR [95% CI] + absolute reporting rates f11/f10/f01/f00**. Absolute rates are shown for the class-restricted universe. Omega is the corrected Noren (2008) estimator over the four mutually exclusive exposure strata; every row's 4 cells partition the universe exactly (`cell_partition_delta = 0`).

| pair | AE | class-restr. ROR [95% CI] | all-reports ROR [95% CI] | f11 | f10 | f01 | f00 | O025 cls | O025 all |
|---|---|---|---|---:|---:|---:|---:|---:|---:|
| FENTANYL + BUPRENORPHINE | respiratory depression | 1.379 [0.966, 1.969] | 14.346 [10.329, 19.926] | 0.9086% | 0.9607% | 0.3690% | 0.6474% | -0.679 | -1.172 |
| FENTANYL + BUPRENORPHINE | rash (NEG CTRL) | 0.256 [0.191, 0.344] | 0.33 [0.246, 0.442] | 1.3189% | 2.3439% | 6.5194% | 5.6243% | -2.788 | -2.836 |
| METHADONE + FLUOXETINE | serotonin syndrome | 1.42 [0.197, 10.257] | 15.8 [10.043, 24.856] | 1.6393% | 1.5873% | 1.6372% | 1.1148% | -4.033 | -1.517 |
| METHADONE + FLUOXETINE | rash (NEG CTRL) | 1.046 [0.255, 4.284] | 0.754 [0.531, 1.071] | 3.2787% | 0.5291% | 2.3616% | 3.2342% | -2.577 | -0.983 |
| FENTANYL + LORAZEPAM | respiratory depression | 0.795 [0.56, 1.128] | 9.441 [6.801, 13.107] | 0.5294% | 0.9865% | 0.4339% | 0.5554% | -1.477 | -1.835 |
| FENTANYL + LORAZEPAM | rash (NEG CTRL) | 0.615 [0.531, 0.712] | 0.983 [0.854, 1.132] | 3.1100% | 2.2576% | 9.3390% | 5.7217% | -1.825 | -0.696 |
| PHENTERMINE + FLUVOXAMINE | respiratory depression | not estimable (0 co-exposed) | not estimable (0 co-exposed) | nan% | nan% | nan% | nan% | nan | -10.352 |
| PHENTERMINE + FLUVOXAMINE | rash (NEG CTRL) | not estimable (0 co-exposed) | not estimable (0 co-exposed) | nan% | nan% | nan% | nan% | nan | -10.495 |

- **Omega status: `validated_both_universes`.** Negative control `rash`, criterion Omega025 <= 0. all reports: 4/4 pass ({'FENTANYL + BUPRENORPHINE': -2.836, 'METHADONE + FLUOXETINE': -0.983, 'FENTANYL + LORAZEPAM': -0.696, 'PHENTERMINE + FLUVOXAMINE': -10.495}); class-restricted: 3/3 pass ({'FENTANYL + BUPRENORPHINE': -2.788, 'METHADONE + FLUOXETINE': -2.577, 'FENTANYL + LORAZEPAM': -1.825}). Invariants g11 >= f00, f10, f01 asserted and held on 14/16 rows.

- GTEx v8: PK genes liver-enriched 11/12; PD genes CNS-enriched 34/51; ABCB1 call = CNS-enriched

## 8. Risks the reviewer should attack first

- **Two of the four portfolio roles are declared overrides, not argmax picks.** focus_pair_2 and comparator_3 were imposed on pharmacologic grounds after review; the pairs they displaced are kept in full under `portfolio.caveat_*` with their exclusion reasons. A reviewer should check whether those reasons are accepted, because the selection is no longer purely data-driven.
- **Omega is now the published Noren (2008) estimator and passes its negative control, but it had to be rebuilt to get there.** The earlier version computed E111 from a multiplicative product over non-exclusive marginals and returned E111 = 1741 against 116 observed co-exposed reports. The corrected four-stratum estimator returns E111 = 180.8 for the same cell. Any downstream text written against the old numbers is wrong.
- **Even corrected, Omega and the ROR disagree in direction for fentanyl + midazolam.** all-reports ROR 21.7 with Omega025 -0.945, class-restricted ROR 1.82 with Omega025 -0.008. The ROR compares the pair against the whole universe while Omega compares it against its own single-drug strata, which already report respiratory depression at ~1% each. The honest reading is that co-exposure is not clearly worse than either drug alone in FAERS, and the large all-reports ROR is a channelling artefact.
- **Comparator 3 (fentanyl + lorazepam) achieves S_PK = 0 by design, but its PD liability is NOT removed.** Swapping midazolam for UGT-cleared lorazepam deletes the CYP3A4 competition only; opioid + benzodiazepine respiratory depression is additive at the receptor level and survives the swap. It is a PK-sparing control, never a safety claim. Its S_conv is 4.60 (rank 1,033/1,261), so it also sits near the floor of the score distribution and should not be read as a scored finding.
- Axis normalisation is min-max within this 1,261-pair run, so S_conv is a *relative* rank, not an absolute risk; any pair set change re-scales every score.
- Open Targets disease gene lists were truncated to the top 1500 targets per disease, so Fisher K is a lower bound and the odds ratios are optimistic.
- LINCS concordance uses CD up/down gene sets; most pool compounds have signatures only in non-neural cell lines, so Axis 3 leans on fallback cells for several pairs.
- FAERS counts are reports, not patients; co-prescription channelling and notoriety bias survive disproportionality - the class-restricted universe only partly controls them.
- Rodent GEO -> human ortholog edges stay Tier 3 even at 1:1 homologene mapping; dosing in the source studies is supratherapeutic relative to clinical exposure.
- Substrate relations are inferred from ClinPGx annotations plus CTD 'metabolic processing' rows, not from a curated DDI table, so a missing annotation silently zeroes Axis 1.
- Only 2 of 1,261 pairs reached the antagonism cut (LINCS concordance <= -0.15) and they drew their signature only from non-neural cancer lines, so that criterion no longer selects a portfolio role. The pipeline consequently has **no antagonism/mitigation comparator at all** - a gap, not a solved problem. Interaction direction is still reported per pair in `interaction_direction`, and Track 1 selection is direction-agnostic (a potentiating and an opposing pair compete on the same score).
- Cross-MIE AOP convergence, the mechanistic centrepiece of Axis 2, does essentially no ranking work: 0 of 215 S_base-zero cross-MIE pairs reach the S_indirect top-50. The upper ranks are carried by PK inhibition and ClinPGx evidence instead.
- GTEx places ABCB1 as CNS-enriched rather than liver-enriched, and 17 of 51 PD genes are not CNS-enriched; the spatial check therefore does not cleanly confirm the liver-PK / brain-PD split the design assumed.
- BindingDB is recovered through the official REST endpoint and joined to ChEMBL at record level (709 agreeing target+PMID+assay+value records over 10 shared targets), but the two sources curate from overlapping primary literature, so agreement is a consistency check, not an independent replication.

Safety scope: public-data computational analysis for adverse-event prevention and mechanistic hypothesis generation. No dosing, synthesis, procurement or toxicity-enhancing guidance is produced anywhere in this pipeline. All convergence results are Tier 4 hypotheses requiring experimental validation.