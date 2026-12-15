# Report Schema: `report/final_report.md`

This schema defines the exact structure, locked validation anchors, figure/table bindings, compressed table templates, and required audit disclosures. Every item below aligns 1:1 with `skill/validate_and_build.py`.

**The narrative is a two-stage study.** Stage 1 screens the full INCB Yellow List 65th + Green List 36th population through an objective Stage-0 funnel (`354` unique entries -> `35` excluded -> `319` single PubChem CID -> `50` surviving under Option 2 `openfda.generic_name` mechanistic >= 1 AND clinical >= 1 cutoff: `17` Yellow, `33` Green) paired with `14` psychiatric co-medications (`64` compounds, `1,261` candidate pairs: `561` Yellow x Green + `700` INCB x psychiatric) across 22/22 databases (`249,554` retained rows across the 21 integrated pipeline sources plus 27 core-endpoint rows from TWOSIDES post-hoc cross-check, after BindingDB recovery via official REST) and filters out pharmacologically self-contradictory or experimentally unsupported candidates (Sections 2-3). Stage 2 dissects the three surviving core two-drug combinations - `METHADONE + FLUOXETINE`, `FENTANYL + BUPRENORPHINE`, and the PK-sparing contrast `FENTANYL + LORAZEPAM` - mechanistically, clinically and pharmacogenomically (Section 4). Every section must serve that arc: Sections 2-3 narrow, Section 4 deepens, Section 5 bounds.

---

## 0. Document Skeleton (absolute, hard-gated)

```
# <H1 title>                       <- line 1 MUST start with "# "
## Abstract
## 1. Introduction
## 2. Multi-Database Integration and Screening Pipeline      <- Table 1a/1b/1c, 2a/2b, Fig1
### 2.1 Registry, identity audit and database integration
### 2.2 Evidence tiers and edge filtering
### 2.3 Four-axis convergence scoring and circularity-free ablation
## 3. Cohort-Wide Screening and Selection of Three Core Pairs <- Table 3a/3b/3c/3d, Fig2
## 4. Deep-Dive Mechanistic and Clinical Validation of the Three Core Pairs
### 4.1 High-risk psychiatric co-medication: METHADONE + FLUOXETINE          <- Fig3, Table 3e
### 4.2 Cross-MIE convergence versus PK-sparing contrast: FENTANYL + BUPRENORPHINE
      versus FENTANYL + LORAZEPAM                                            <- Fig4
### 4.3 Psychiatric linkage, trial gap and pharmacogenomic phenoconversion   <- Fig5, Table 4a/4b/4c/4d
### 4.4 Post-marketing FAERS stress test and GTEx spatial check               <- Fig6, Table 5a, 6a
## 5. Limitations, Evidence Boundaries and Safety Scope       <- Table 6b
## References                      <- numbered list only; ZERO Markdown tables
```

Hard rules:
1. **Line 1 is an H1** (`# ` + title). An untagged bare title line fails the build.
2. **There are exactly five numbered H2 sections** (`## 1.` to `## 5.`), plus `## Abstract` and `## References`. A `## 6.`, `## 7.` or `## 8.` heading is a hard failure: the former eight-section layout is retired.
3. **No table placeholder may appear after the `## References` heading.** All 17 tables are injected inline in Sections 2-5, where their placeholders stand.
4. All six figures appear as real `![FigN: ...](experiment/figures/...)` image tags, one per line.
5. **Nothing follows the References list.** No appendix, no collected table section, no figure index.
6. A literal `|` inside a table cell is escaped as `\|`.

---

## 1. Structural Requirements

### 1.1 Mandatory Figures (exact paths and regex tokens)
`validate_and_build.py` checks disk presence, a word-bounded regex `\bfig[1-6]\b`, **and** the presence of an actual `![` image tag for each of `fig1`-`fig6`.

| Key | Markdown Image Path | Required Panel Coverage | Target Section |
|---|---|---|---|
| `fig1` | `experiment/figures/fig1_pipeline_coverage.png` | A: per-compound record coverage across databases; B: CTD noise filtering (`34,623 -> 1,177`, `96.6%`). (Database provenance lives in `Table 1a`, not Fig1.) | Section 2 |
| `fig2` | `experiment/figures/fig2_discovery_ablation_volcano.png` | A: 1,261-pair ablation (`S_base` vs `S_indirect`); B: GEO neurotoxicity volcano (`\|log2FC\| >= 1.0` and `0.5`, MyGene.info orthologs). (The `S_PK` x `S_PD_AOP` quadrant landscape lives in `Table 3d`, not Fig2.) | Section 3 |
| `fig3` | `experiment/figures/fig3_integrated_aop_ppi_network.png` | A: `FENTANYL + BUPRENORPHINE` shared opioid-receptor and hERG MIEs with no measured PK edge; B: `METHADONE + FLUOXETINE` triple CYP inhibition + ABCB1 efflux + STRING/KE | Section 4.1 |
| `fig4` | `experiment/figures/fig4_assays_lincs_concordance.png` | A: ChEMBL + PubChem BioAssay + BindingDB human potency (`59,049` Tier-2 edges across `55` compounds with targets); B: top-down AOP/pathway vs bottom-up LINCS L1000 (`0.000` concordance) | Section 4.2 |
| `fig5` | `experiment/figures/fig5_psych_clinpgx_gtex.png` | Single panel: Open Targets 10-term consistency check on the 63-gene pre-declared CNS/PK panel (`46/57` network genes pre-declared; `0/10` significant at `p < 0.05`). (ClinPGx phenoconversion lives in `Table 4a` and GTEx compartmentalisation in `Table 6a`, not Fig5.) | Section 4.3 |
| `fig6` | `experiment/figures/fig6_faers_stress_evidence_tiers.png` | A: openFDA FAERS all-reports vs class-restricted ROR and Noren Omega (`rash` negative control passing `3/3` estimable core pairs class-restricted and `4/4` all-reports rows; `PHENTERMINE + FLUVOXAMINE` has no co-exposed class-restricted report and is not estimable); B: evidence-tier composition of the three core pairs and the excluded caveat pair | Section 4.4 |

#### The six image lines (reproduce verbatim, one per subsection as marked)
```
![Fig1: Per-compound database record coverage across ChEMBL, PubChem BioAssay, CTD (raw and experimentally filtered), LINCS L1000, PubMed and DailyMed (Panel A), and CTD literature noise reduction from 34,623 to 1,177 experimentally supported rows (96.6%, Panel B).](experiment/figures/fig1_pipeline_coverage.png)
![Fig2: Circularity-free ablation across 1,261 candidate pairs comparing S_base against S_indirect (Spearman 0.586, 726 pairs tied at zero, Panel A) and the Tier-3 GEO neurotoxicity volcano at primary (1.0) and sensitivity (0.5) log2 fold-change cuts with MyGene.info human orthologs (Panel B).](experiment/figures/fig2_discovery_ablation_volcano.png)
![Fig3: Integrated AOP and PPI networks for FENTANYL + BUPRENORPHINE (shared opioid-receptor and hERG molecular initiating events with no measured pharmacokinetic edge, Panel A) and METHADONE + FLUOXETINE (triple CYP inhibition, ABCB1 efflux, STRING and key-event convergence, Panel B).](experiment/figures/fig3_integrated_aop_ppi_network.png)
![Fig4: Human potency edges from ChEMBL, PubChem BioAssay and BindingDB (59,049 Tier-2 edges across 55 compounds with targets, Panel A) contrasted with top-down AOP/pathway evidence versus bottom-up LINCS L1000 signatures showing 0.000 concordance across all three core pairs (Panel B).](experiment/figures/fig4_assays_lincs_concordance.png)
![Fig5: Open Targets 10-term nervous-system consistency check refitted against the pre-declared 63-gene CNS/PK panel background (46/57 network genes pre-declared; 0/10 terms reach p < 0.05).](experiment/figures/fig5_psych_clinpgx_gtex.png)
![Fig6: openFDA FAERS dual-universe forest plot (all-reports versus class-restricted ROR with Noren Omega and the rash negative control passing 3/3 estimable core pairs class-restricted and 4/4 all-reports rows, Panel A) and evidence-tier composition of the portfolio (Panel B).](experiment/figures/fig6_faers_stress_evidence_tiers.png)
```
Fig1 belongs in Section 2, Fig2 in Section 3, Fig3 in Section 4.1, Fig4 in Section 4.2, Fig5 in Section 4.3, Fig6 in Section 4.4. All six are mandatory and each appears exactly once.

**No image line and no placeholder line may sit directly under a heading.** Each section opens with prose. The literal line order for the two places this is failed most often:

```
## 3. Cohort-Wide Screening and Selection of Three Core Pairs
                                   <- blank line
<the opening paragraph of Section 3, in prose>
                                   <- blank line
![Fig2: ...](experiment/figures/fig2_discovery_ablation_volcano.png)
```

```
### 2.1 Registry, identity audit and database coverage
                                   <- blank line
<the first paragraph of 2.1, in prose>
                                   <- blank line
![Fig1: ...](experiment/figures/fig1_pipeline_coverage.png)
```
 **Do not reference the four retired panels** (`Fig1` database-architecture panel -> cite `Table 1a`; `Fig2 Panel C` -> cite `Table 3d`; `Fig5 Panel B` -> cite `Table 4a`; `Fig5 Panel C` -> cite `Table 6a`).

```
WRONG: ... mapped pair by pair in Fig2 Panel C ... or shown in Fig5 Panel B and Fig5 Panel C.
RIGHT: ... summarized in Table 3d ... ClinPGx phenoconversion in Table 4a and GTEx compartmentalisation in Table 6a.
WRONG: The quadrant landscape is given in Table 3d (never cite Fig2 Panel C, which has been retired).
RIGHT: The quadrant landscape is given in Table 3d.
```

A figure is a **Markdown image**, not a bold caption. Compare:

```
WRONG (a bold paragraph - fails the build):
**Fig1: Per-compound database record coverage (Panel A) and CTD literature noise reduction (Panel B).**

RIGHT (a Markdown image - passes):
![Fig1: Per-compound database record coverage (Panel A) and CTD literature noise reduction (Panel B).](experiment/figures/fig1_pipeline_coverage.png)
```

Table captions are bold (`**Table 1a. ...**`); figure captions are **never** bold - they live inside the `![...]` alt-text. The figure line stands alone, starting at the very first character with `![` and ending with `.png)`. Wrapping it in `**` makes the renderer print raw text and fails the build. Do not add a separate caption paragraph.

### 1.2 Global Table Compression Budget (hard-gated)
The six source tables under `experiment/tables/` are **reference data, not the manuscript layout**. They must be compressed to the templates in Section 1.3.

| Constraint | Limit |
|---|---|
| Total Markdown pipe rows in the whole document (headers + delimiters + data) | `<= 125` (planned total: 121 = 87 data rows + 17 header/delimiter pairs) |
| Data rows only (excluding header/delimiter lines) | `<= 90` (planned total: 87, over exactly 17 tables) |
| Columns per table | `<= 10` |
| Tables after `## References` | `0` |

There is no supplementary volume: never write `Supplementary Table S1`, `S4`, `S6` or `Supplementary Sensitivity Archive`, because no such table ships. Refer to a numbered table of this manuscript (`Table 1b`, `Table 3e`, `Table 4a`, `Table 6a`) instead. The repository paths `experiment/tables/table1_incb_database_provenance.md`-`table6_gtex_spatial_limitations.md` and `experiment/sensitivity_and_audit_analyses.json` are cited only inside the injected table footnotes, which you do not write; keep them out of your prose.

### 1.3 Table Placeholders (the manuscript contains no hand-written table)

**You do not write tables.** Every pipe table, its bold `**Table Xy. ...**` caption and its footnote are injected after drafting by `skill/run_solar_report.py`, from the verified blocks in `skill/report_tables.py`. Your draft contains **no pipe character at all**, no table caption and no table footnote.

Where a table belongs, write its placeholder **alone on its own line**, with a blank line above and below:

```
The Stage-0 cutoff retains 50 INCB substances across all four Schedules, each resolved to a single PubChem CID on 2026-12-14 (Table 1a).

<<TABLE_1a>>

The registry metadata of the substances carried into Sections 3-4 is given in Table 1b.

<<TABLE_1b>>
```

The prose around a placeholder is written exactly as it would be around a printed table: it states the finding and cites the table by name. It never describes the table's columns, never says a table is inserted, injected or generated, and never uses the word `placeholder`.

#### Placeholder manifest (17 placeholders, each written exactly once)

| Placeholder | Table | Section | Data rows | Columns | Footnote |
|---|---|---|---:|---:|---|
| `<<TABLE_1a>>` | Database provenance by functional group (22 DBs) | 2.1 | 6 | 5 | yes |
| `<<TABLE_1b>>` | Verified INCB registry (substances analysed) | 2.1 | 7 | 6 | yes |
| `<<TABLE_1c>>` | INCB exclusion and trap audit | 2.1 | 4 | 5 | - |
| `<<TABLE_2a>>` | Edge definition, evidence tier and portfolio use | 2.2 | 5 | 4 | - |
| `<<TABLE_2b>>` | Filtering and ortholog bridge | 2.2 | 3 | 5 | - |
| `<<TABLE_3a>>` | Cohort screening outcome and the three core pairs | 3 | 6 | 9 | yes |
| `<<TABLE_3b>>` | Ablation key metrics + TWOSIDES cohort benchmark | 3 | 5 | 2 | yes |
| `<<TABLE_3c>>` | Weight sensitivity (leave-one-axis-out) | 3 | 4 | 6 | yes |
| `<<TABLE_3d>>` | `S_PK` by `S_PD_AOP` quadrant map | 3 | 2 | 3 | yes |
| `<<TABLE_3e>>` | Quantitative mitigation matrix across 14 psychiatric partners of METHADONE | 4.1 | 14 | 9 | yes |
| `<<TABLE_4a>>` | ClinPGx phenoconversion | 4.3 | 3 | 6 | yes |
| `<<TABLE_4b>>` | Open Targets 63-gene panel check | 4.3 | 4 | 5 | yes |
| `<<TABLE_4c>>` | ClinicalTrials.gov audit | 4.3 | 1 | 4 | - |
| `<<TABLE_4d>>` | CYP2B6 genotype x SSRI stratification with stereoselective/metabolite context and population frequencies | 4.3 | 5 | 5 | yes |
| `<<TABLE_5a>>` | FAERS primary metrics, including the supplementary QT row | 4.4 | 7 | 9 | yes |
| `<<TABLE_6a>>` | GTEx v8 liver, CNS and Heart_Left_Ventricle compartmentalisation | 4.4 | 5 | 8 | yes |
| `<<TABLE_6b>>` | Declared limitations & Independent Action / SIDER 4.1 boundary | 5 | 6 | 3 | - |

Total: 87 data rows + 17 header rows + 17 delimiter rows = **121 pipe rows**, within the hard gate of 125.

#### Two changes against earlier versions

- **The evidence-tier ladder has no table of its own.** Tier 1 to Tier 4, with the portfolio use of each tier, is Table 2a's fourth column plus a Tier-1 row. Section 5 carries the declared limitations as Table 6b alone.
- **Table 4d is new, in Section 4.3, after Table 4c.** It crosses the CYP2B6 genotype of the methadone patient (`CYP2B6 \*1/\*1`, `\*1/\*6`, `\*6/\*6`) with the co-medication (baseline clinical context, `FLUOXETINE` with triple CYP inhibition, `SERTRALINE` at the identical `S_PK` of `73.077`, `ESCITALOPRAM` with its single CYP2C19 edge). Every cell is an already-locked measurement: the `439` vs `421` ms QTc contrast, `OR = 4.5`, the `1.93`-fold C/D ratio, the `9` against `3` phenoconversion cells, and `S_PK` `73.077` against `15.385`. No new measurement is introduced by this table and none may be inferred from it.

The paragraph that introduces Table 4d states what the stratification shows - the same pharmacokinetic pressure lands on a genotype stratum whose untreated QTc and clearance already differ - and cites it as `(Table 4d)`, and ends there.

#### Record-level cross-source agreement (Section 2.1, one sentence)

Section 2.1 names one concrete record on which two independent databases agree, which is what makes the record-level integration claim checkable rather than rhetorical. The values are locked in `cross_source_join` and are written as supplied: the UniProt target, the compound, the shared `PMID:` and the identical measured affinity. The sentence sits inside the existing integration paragraph, generalises nothing, and reports no count of such agreements.

### 1.4 Mandatory Bracketed Numeric Citations and Verified PMIDs (hard-gated)
Every database, scoring methodology, and clinical or pharmacogenomic study referenced in the body MUST carry an inline bracketed numeric citation (`[1]`, `[2, 3]`, `[23, 24]`) matching the numbered `[1]`-`[32]` entries in `## References`.
- **Hard gate (`validate_and_build.py`):** at least **15** inline bracketed numeric citations (`[N]` or `[N, M]`) in the body prose, and at least **5** verified `PMID: XXXXXXXX` entries across the manuscript (drawn exclusively from the 8 PubMed-verified studies locked in `clinical_literature`: `PMID: 10950475`, `PMID: 24306340`, `PMID: 2122773`, `PMID: 35224799`, `PMID: 15961980`, `PMID: 6106621`, `PMID: 17329992`, `PMID: 28723731`).
- Never fabricate a PMID, author name, journal, or empirical clinical statistic.

```
WRONG (no inline numeric citations): ChEMBL and CTD were integrated, and fluoxetine elevates methadone concentrations in patients.
RIGHT (numbered bracket citations matching ## References): ChEMBL [6] and CTD [8] were integrated, and fluoxetine selectively elevates (R)-methadone plasma concentrations in maintained patients [23].
```

---

## 2. Locked Fact Synchronization Map (26 Anchors + INCB Metadata)

### 2.1 Five required INCB metadata keys
**Naming (hard-gated):** the two INCB publications are the **`Yellow List` (65th edition)** and the **`Green List` (36th edition)**, and the two pair tracks are `Yellow List x Green List` (561 pairs) and `INCB x psychiatric` (700 pairs). `Yellow-Ladder`, `Green-Ladder` and any other use of the word `Ladder` are a build failure.

Each must appear in Table 1b and/or Section 2 prose, backed by verified registry values:
1. **IDS code** (e.g., `NM 002` methadone, `NF 001` fentanyl, `PM 016` midazolam, `PL 004` lorazepam, `NO 002` oxycodone, `PM 007` methylphenidate, `PM 011` MDMA)
2. **Schedule** (`Schedule I`, `Schedule II`, `Schedule III`, `Schedule IV`)
3. **PDF page** (written as `PDF p. 5`, `p. 7`, `p. 11`)
4. **PubChem CID** (e.g., `CID 4095`, `CID 3345`, `CID 4192`, `CID 3958`, `CID 5284603`, `CID 4158`, `CID 1615`)
5. **Query date** (`2026-12-14`)

### 2.2 Locked anchor values (1,261-pair cohort)
| # | Anchor Label | Exact Accepted String(s) | Primary Section |
|---|---|---|---|
| 1 | Databases ok / attempted | `22/22` (or `22 of 22`, incl. TWOSIDES) | Abstract, Sec 2, Table 1a |
| 2 | BindingDB recovered via REST | `BindingDB` (78,738 rows; total 249,554) | Abstract, Sec 2, Sec 5, Table 1a |
| 3 | CTD noise reduction % | `96.6` | Abstract, Sec 2, Table 2b |
| 4 | CTD raw rows | `34,623` or `34623` | Sec 2, Table 2b |
| 5 | CTD filtered rows | `1,177` or `1177` | Sec 2, Table 2b |
| 6 | Screening pool size | `64` (`50` INCB + `14` psych) | Abstract, Sec 2, Table 1b footnote |
| 7 | Candidate pairs | `1,261` or `1261` (`561` Y x G + `700` INCB x psych) | Abstract, Sec 2, Sec 3, Table 3a |
| 8 | Core pair 1 | `FENTANYL` and `BUPRENORPHINE` | Abstract, Sec 3, Sec 4.2, Table 3a |
| 9 | Core pair 1 `S_conv` | `32.199` or `32.20` | Abstract, Sec 3, Table 3a |
| 10 | Core pair 2 | `METHADONE` and `FLUOXETINE` | Abstract, Sec 3, Sec 4.1, Table 3a |
| 11 | Core pair 2 `S_conv` | `60.178` or `60.18` | Abstract, Sec 3, Table 3a |
| 12 | Core pair 3 | `LORAZEPAM` (with `FENTANYL`) | Sec 3, Sec 4.2, Sec 4.4, Table 3a |
| 13 | Filtered counterexample | `PHENTERMINE` and `FLUVOXAMINE` | Sec 3, Table 3a |
| 14 | Ablation Spearman (`S_base` vs `S_indirect`) | `0.5861` or `0.586` | Abstract, Sec 3, Table 3b |
| 15 | Pairs tied at zero baseline | `726` | Sec 3, Table 3b |
| 16 | GEO primary cut | `1.0` | Sec 2, Sec 3, Table 2b |
| 17 | GEO sensitivity cut | `0.5` | Sec 2, Sec 3, Table 2b |
| 18 | GEO mapped human orthologs (primary) | `11` | Sec 2, Sec 3, Table 2b |
| 19 | FAERS negative control | `rash` | Abstract, Sec 4.4, Table 5a |
| 20 | FAERS Omega negative-control status | `3/3` estimable core pairs pass in the class-restricted universe (`4/4` all-reports) | Abstract, Sec 4.4, Table 5a |
| 21 | Weight sensitivity, worst leave-one-axis-out Spearman | `0.8672` | Sec 3, Table 3c |
| 22 | Weight sensitivity, worst grid Spearman | `0.9782` | Sec 3, Table 3c footnote |
| 23 | Pairs with both `S_PK > 0` and `S_PD_AOP > 0` | `220` | Sec 3, Table 3d |
| 24 | Pairs with `S_PK = 0` and `S_PD_AOP > 0` | `684` | Sec 3, Table 3d |
| 25 | METHADONE partner alternative | `ESCITALOPRAM` | Sec 4.1 |
| 26 | That alternative's `S_conv` | `29.934` | Sec 4.1 |
| 27 | Top-50 pairs in the `S_PK > 0`, `S_PD_AOP > 0` quadrant | `43 of 50` (or `43/50`) | Sec 3, Table 3d |
| 28 | Contrast pair rank | `168/1,261` (or `rank 168`) | Sec 4.1 |
| 29 | Contrast pair `S_PK` | `15.385` | Sec 4.1 |
| 30 | Contrast pair FAERS co-exposed reports (all-reports universe) | `396` | Sec 4.1 |
| 31 | FAERS-free Stage-1 scoring | `S_ClinPGx` carries **no** FAERS term; sub-weights `0.40/0.75` and `0.35/0.75` | Sec 2.3, Sec 3, Table 3b |
| 32 | FAERS leakage sensitivity | `0.9985`, `49` of the Top-50, `12` of `1,261` pairs | Sec 3 |
| 33 | Demoted FAERS-term carrier | `FENTANYL + MIDAZOLAM` at rank `256`, would be `117` with the term restored | Sec 3 |
| 34 | Inline numeric citations in body | `>= 15` occurrences of `[N]` / `[N, M]` | Sec 1-5 |
| 35 | Verified clinical/PGx PMIDs | `>= 5` `PMID: XXXXXXXX` entries from locked `clinical_literature` | Sec 4, References |
| 36 | Stage-0 INCB full-population funnel | `354` -> `319` -> `50` (`17` Yellow, `33` Green) | Abstract, Sec 2.1, Table 1b |

---

## 3. Section-by-Section Content Blueprint

**Priority rule: the paragraph and sentence counts in `skill/style_and_length_rules.md` section 1.1 override everything in this blueprint.** If the content listed for a section does not fit in its allotted paragraphs, compress the content - merge clauses, move numbers into the table, drop the least decisive detail. Never add a paragraph or a sentence beyond the budget.

Each section below gives its sentence budget, the claims it must make, and **the only numbers prose may cite**. Every other number in that section's tables stays in the table. If a figure is not on the section's cite list, do not put it in a sentence.

### 3.0 The three named analytical frames (adopted) and the one rejected frame

The manuscript's argument is carried by three frames. **They add no paragraph, no sentence and no number**: each one re-frames results that the blueprint below already requires, so that a reader meets a stated problem rather than a list of findings. A frame is stated once, in the place assigned here, and is not re-argued elsewhere.

**`Frame A`, `Frame B` and `Frame C` are labels internal to this specification and must never appear in the manuscript.** Write the science; do not announce the frame. `Frame A names the coincidence that matters here: ...` and `the three failure modes are reported as an audit protocol rather than as three apologies` are both gate failures - the first because the label is internal, the second because it is this specification's wording about its own rhetoric rather than a scientific statement. State the finding directly instead: `The trial-exclusion gap and the phenoconversion matrix are two independent gaps that fall on the same co-exposed patients.`

**Frame A - the double blind spot (Section 4.3, named in its second paragraph; set up by Introduction paragraph 1).** Two independent gaps fall on the same patients. ClinicalTrials.gov excludes opioid/benzodiazepine/SUD co-use in `292` of `695` trials (`42.0%`) and suicidality in `262`, so the co-exposed population is structurally outside the trial evidence. Independently, `9` of the `56` ClinPGx matrix cells convert a genotypic normal or intermediate metaboliser into a functional poor metaboliser by co-medication alone (`IM/NM -> PM`, `UM -> IM`), so genotype-guided dosing does not see the risk either. Permitted claim: these are two separate blind spots that coincide on the same co-exposed patients, which is why a database-side convergence screen has something to contribute. Forbidden: any claim about outcome rates, harm frequency, or how many real patients fall in the overlap - neither source measures that.

**Frame B - the two-compartment sequence (Section 4.1, paragraphs 1-2).** `METHADONE + FLUOXETINE` carries measured interference in two anatomically distinct compartments. Hepatic: triple CYP inhibition (`FLUOXETINE -| CYP2D6`, `pChEMBL = 6.2`; `CYP2C19`, `7.4`; `CYP3A4`, `5.4`), the three strongest contributors to `S_PK = 73.077`, which raises systemic methadone exposure. Distributional: the separate efflux edge `METHADONE -| ABCB1 -> FLUOXETINE` (`pChEMBL = 5.1`) acts on a transporter that GTEx v8 places in the CNS rather than the liver (CNS-enriched, one of the two declared GTEx exceptions). The numeric `log2` liver/CNS value is printed only in Section 4.4 beside Table 6a; Section 4.1 cites `(Table 6a)` with no number and no parenthetical about where the number is, for example `GTEx v8 places ABCB1 in the CNS rather than the liver (Table 6a)`. Permitted claim: the two measured edges act on different compartments, and the CNS-enriched localisation of the efflux target is why the distributional edge cannot be folded into the hepatic one. **Three hard prohibitions:** (i) `ABCB1` is an efflux transporter and carries no phenoconversion call of any kind - the efflux edge and the CYP inhibition edges stay two distinct mechanisms in every sentence; (ii) no blood-brain-barrier permeability, brain-concentration or CNS-exposure magnitude claim - GTEx measures tissue mRNA abundance, not transport flux; (iii) no claim that the two compartments multiply, potentiate or cascade quantitatively - the sequence is a Tier 4 hypothesis for experimental testing.

**Frame C - three failure modes of automated interaction mining (Section 5, paragraph 1; flagged as a secondary objective in Introduction paragraph 3).** The study's three honest negatives are set out as a reusable audit checklist, each with the step it implies:
1. **Direction blindness.** The data-driven rank-1 pair `MDMA + FLUOXETINE` (`S_conv = 66.246`, `S_base = 5`) scores highest because convergence counts shared mechanism without a sign: fluoxetine's `SLC6A4` blockade counteracts the SERT-dependent neurotoxicity its CYP inhibition would amplify. Audit step: check the sign of every top-ranked mechanism before promoting it.
2. **Assay-context mismatch.** All three core pairs record `0.000` AOP x LINCS concordance, a null result produced by L1000 coverage from non-neural cancer lines (`A549`, `VCAP`, `MCF7`, `CONSENSUS`) rather than by an absence of convergence. Audit step: read a null as uninformative until the assay's tissue context is shown to match the endpoint.
3. **Base-rate and channelling illusion.** `FENTANYL + BUPRENORPHINE` respiratory depression gives an all-reports `ROR = 14.346` while the same cell gives `Omega025 = -1.172`; the class-restricted comparison is the licensed one (`ROR = 1.379`, `95% CI 0.966-1.969`, `Omega025 = -0.679`), and it is not super-additivity. Audit step: never read a disproportionality ratio without its reference universe and an interaction measure.

Permitted claim: each pattern was observed once in this cohort, and the step it implies is stated as a check a later screen should apply. Forbidden: calling the set validated, general, exhaustive or a benchmark; claiming any frequency for the patterns; re-arguing them anywhere outside the place assigned; and any sentence about how they are being presented (`reported as an audit protocol rather than suppressed`, `rather than as three apologies`) - describe the failure, not the rhetoric.

**Still rejected - the `2 x 2` PK-by-PD risk decomposition as a *design*.** Table 3d now maps all 1,261 pairs onto the two axes, so the quadrant counts are reported as a **descriptive landscape of the cohort** in Section 3 and nothing more. The PK-isolation contrast still stays exactly as Section 4.2 and 4.4 specify, but it is now stated between the two benzodiazepine partners of fentanyl rather than against Core Pair 1: `FENTANYL + MIDAZOLAM` (in cohort at rank `256`, `S_PK = 23.077`, `1` cross-MIE link, `CYP3A4` competition) versus the shipped PK-sparing comparator `FENTANYL + LORAZEPAM` (`S_PK = 0.0`, `0` Tier-2 edges, `S_conv = 4.598`) is a **single-axis substitution that removes the pharmacokinetic contribution while the receptor-level liability remains intact**. Core Pair 1, `FENTANYL + BUPRENORPHINE`, is not part of that substitution and must never be written as though it were: it carries `S_PK = 0.0` itself, so there is no pharmacokinetic term in it to remove. Four prohibitions hold over Table 3d: (i) never present it as a validated risk-decomposition design or write the token `2 x 2`; (ii) no quadrant may be called antagonistic, protective or mitigating - the only antagonism candidate, `MIDAZOLAM + RISPERIDONE`, was discarded on a non-neural LINCS concordance of `-0.1667` and no validated antagonism comparator survives; (iii) `FENTANYL + LORAZEPAM` sits in the both-zero quadrant, which must be read as lorazepam's `0` Tier-2 affinity edges - missing data - and never as evidence that its pharmacodynamic liability is absent; (iv) `FENTANYL + BUPRENORPHINE` also sits at `S_PK = 0`, and that must be read as the genuine absence of a measured CYP or transporter edge between the two, not as a PK-sparing property of the combination.

### Title and Abstract (8 sentences, 185-205 words)
- **Title**: one `# ` H1 line, a specific formal academic title naming the two-stage design - full-population Stage-0 INCB screening paired with psychiatric co-medications, then mechanistic deep-dive validation of the selected combinations.
- **Every number in the Abstract is an Arabic numeral** (`skill/style_and_length_rules.md` 2.2). Two sentences are pinned verbatim in substance:
  - the cohort sentence must state **an objective Stage-0 screen of `354` unique INCB entries (`178` Yellow List 65th edition, `176` Green List 36th edition) -> `319` single PubChem CIDs -> `50` surviving INCB substances (`17` Yellow, `33` Green) paired with `14` psychiatric co-medications, giving a `64`-compound pool and `1,261` candidate pairs (`561` Yellow x Green + `700` INCB x psychiatric)**. Stale `24 INCB`, `38 compounds`, `46 INCB`, `60 compounds`, `480 pairs` or `1,109 pairs` fail the build.
  - the ablation sentence must read in this direction: **of the `215` `S_base = 0` cross-MIE pairs, `0/215` enter the `S_indirect` Top-50 and `5/215` the Top-100, so cross-MIE convergence alone cannot reach the upper ranks, which are driven by PK inhibition and ClinPGx evidence.** Never invert it into "zero baseline pairs did not enter the indirect top fifty".
- Claims, in order: (1) objective and the Stage-0 funnel (`354 -> 319 -> 50` INCB: `17` Yellow, `33` Green) plus `14` psychiatric co-medications giving `64` compounds and `1,261` pairs queried `2026-12-14`; (2) multi-database integration, `22/22` usable sources (including `TWOSIDES` post-hoc cross-check) retaining `249,554` integrated pipeline rows (after recovering `BindingDB` via official REST across 10 UniProt targets, `78,738` rows); (3) CTD filtering at `96.6%` and the four-axis convergence score, whose axes are named **pharmacokinetic, pharmacodynamic-AOP, transcriptomic and clinical-pharmacogenomic** - `S_TX` is the LINCS/GEO **transcriptomic** axis and calling it a toxicity axis is a build failure, and Axis 4 is scored **without any FAERS term** so that the Section 4.4 post-marketing check stays independent of the ranking; (4) the circularity-free ablation (`0.5861`) and its negative discovery result (`0/215` into the `S_indirect` Top-50); (5) Stage 1 screening filtered the data-driven rank-1 pair (`MDMA + FLUOXETINE`, `66.246`) for a PK-PD self-contradiction and retained three core two-drug combinations - `METHADONE + FLUOXETINE` (`60.178`), `FENTANYL + BUPRENORPHINE` (`32.199`) and the PK-sparing contrast `FENTANYL + LORAZEPAM` (`4.598`); (6) the deep dive: triple CYP inhibition and phenoconversion anchored to empirical `CYP2B6` patient cohorts, clinical psychiatric evidence and the trial-exclusion gap; (7) the FAERS class-restricted contrast with the `rash` negative control passing on `3/3` estimable core pairs in the class-restricted universe (`4/4` all-reports) and the null LINCS concordance (`0.000`); (8) Tier 4 framing, closing with the secondary methodological result in one clause - the cohort's three honest negatives identify three failure modes of automated interaction mining: direction blindness, assay-context mismatch, and base-rate with channelling illusion.
- Prose cites: `354`, `319`, `50`, `17`, `33`, `14`, `64`, `1,261`, `22/22`, `249,554`, `BindingDB`, `96.6%`, `0.5861`, `0/215`, `60.178`, `32.199`, `4.598`, `0.000`, `rash`, `3/3`, `2026-12-14`.

### 1. Introduction (3 paragraphs x 3 sentences, 210-250 words)
- **Paragraph 1**: the clinical and toxicologic burden of polypharmacy that combines INCB-scheduled narcotic and psychotropic substances (opioids, benzodiazepines, stimulants) with psychiatric medication - respiratory depression, serotonergic toxicity and QT liability in exactly the population least represented in trials. Its last sentence sets up **Frame A** (section 3.0) without numbers: the co-exposed population is the one that formal trial evidence and genotype-guided dosing are both least able to see.
- **Paragraph 2**: why naive single-target direct-overlap screening (`S_base`) fails - it ties non-overlapping mechanistic pairs at zero, ignores pharmacokinetic amplification, and cannot see downstream AOP or pathway convergence.
- **Paragraph 3**: the two-stage design of this study. Stage 1 applies an objective Stage-0 cutoff (`354 -> 319 -> 50` INCB substances) and screens all `1,261` pairs from the `64`-compound pool across four convergence axes with pre-declared Evidence Tiers 1-4, filtering pharmacologically self-contradictory or experimentally unsupported candidates. Stage 2 takes the three surviving core combinations through mechanism, pharmacogenomics, clinical-trial coverage, post-marketing disproportionality and spatial expression. Its last sentence states the secondary objective that **Frame C** (section 3.0) delivers: the same pipeline doubles as an audit of how automated interaction mining fails, and each failure mode it exposes is carried through to Section 5 as a check a later screen should apply.
- Prose cites: `354`, `319`, `50`, `64`, `1,261`. No other statistics in this section.

### 1.5 Star-allele genotypes are written with escaped asterisks
A bare `*` opens Markdown emphasis, so `CYP2B6*6/*6` renders as `CYP2B66/6` and the allele disappears from the PDF and the DOCX. Every star allele in prose is written with a backslash before each asterisk (a post-processing pass in `skill/run_solar_report.py` repairs any that are missed, and the injected tables are already escaped):
```
WRONG: CYP2B6*6/*6 slow metabolizers versus non-*6/*6 carriers, and UGT2B15*2/*2 clearance.
RIGHT: CYP2B6\*6/\*6 slow metabolizers versus non-\*6/\*6 carriers, and UGT2B15\*2/\*2 clearance.
```
This applies to `CYP2B6\*6/\*6`, `non-\*6/\*6`, `UGT2B15\*2/\*2` and any other `\*N` allele. An unescaped star allele fails the build.

### 2. Multi-Database Integration and Screening Pipeline (6 paragraphs x 3-4 sentences, 450-510 words)
Place `<<TABLE_1a>>`, `<<TABLE_1b>>` and `<<TABLE_1c>>` in Section 2.1, `<<TABLE_2a>>` and `<<TABLE_2b>>` in Section 2.2, and the `Fig1` image line after the first paragraph of Section 2.1 - never directly under the heading.

- **2.1 Registry, identity audit and database integration** (2 paragraphs):
  - Starting from all `354` unique entries in the INCB Yellow List 65th edition (`178` [2]) and Green List 36th edition (`176` [3]), the objective Stage-0 funnel removes `35` non-entity entries (`28` statistical reporting codes, `5` plant/process mixtures, `2` structural ambiguities; Table 1c) to yield `319` single-CID chemical entities (`145` Yellow, `174` Green), and applies the Option 2 (`openfda.generic_name`) dual-evidence cutoff requiring >= 1 mechanistic DB hit (`ChEMBL < 10 uM`, `PubChem BioAssay` human Active, or `BindingDB`) AND >= 1 clinical DB hit (`DailyMed`, `ClinPGx`, or `openFDA FAERS generic_name`). Exactly `50` INCB substances survive (`17` Yellow, `33` Green; deduplicated from 197 Yellow and 176 Green rows across Schedule I/IV overlaps, with 152 mechanistic-hit and 58 clinical-hit entities intersecting at 50), and pairing with `14` psychiatric co-medications gives the `64`-compound pool and `1,261` candidate pairs (`561` Yellow x Green + `700` INCB x psychiatric), queried `2026-12-14` via PubChem [5] and UniProt [4]. Each INCB entry is verified down to IDS code, Schedule, source PDF page and PubChem CID (Table 1b).
  - All `22` of `22` attempted databases (`22/22`, including `TWOSIDES` [31] for post-hoc external cross-checking) returned usable payloads retaining `249,554` integrated pipeline rows (plus `27` TWOSIDES core-endpoint rows; Table 1a [2-22, 31]); `BindingDB`'s legacy axis2 SOAP bridge returned HTTP 404 and was recovered via the official REST endpoint (`/rest/getLigandsByUniprots`, `cutoff <= 10,000 nM`, `78,738` target-level rows across 10 UniProt targets, queried `2026-12-14` [7]), while compound-level scoring edges remain anchored to ChEMBL [6] plus PubChem BioAssay [5]. (Drafting note, never printed: this boundary appears here once and again only in Section 5; write the sentence without any parenthetical about where it is stated.) Per-compound record coverage across databases is plotted in `Fig1`. One sentence of this paragraph names the record-level cross-source agreement that makes the integration claim checkable: on UniProt target `P31645` (`SLC6A4`), ChEMBL and the BindingDB REST recovery return `FLUOXETINE` from the same primary-publication identifier carried by both database records (`PMID: 9871604`) with the same measured `Kd` of `0.81 nM`. Write that PMID as the source identifier stored in those two records, never as a numbered reference of this manuscript: it is not in the `[1]`-`[32]` list and must carry no bracketed number. Generalise nothing from it, report no count of such agreements, and give it no paragraph of its own. The identity audit accounts for `35` Stage-0 entity exclusions plus `6` name-trap, CAS-typo and query-rule items, itemised in Table 1c.
  - The `Fig1` citation in this paragraph names no panel letter and no CTD figure:
```
WRONG: Per-compound coverage sits in Fig1 Panel A with the 22/22 database provenance, and the CTD noise reduction from 34,596 to 1,168 rows in Fig1 Panel B.
RIGHT: Per-compound record coverage across databases is plotted in Fig1, and database provenance by functional group is given in Table 1a.
```
  - **One sentence states why these `14` psychiatric co-medications and no others (paragraph 1, immediately after the pairing sentence).** Write it as a single compressed enumeration - this one sentence is allowed to run to 45 words, because it is a list and not an argument: the `14` comprise `10` major monoaminergic antidepressants (`6` SSRI, `2` SNRI, `1` NDRI, `1` TCA) and `4` representative antipsychotics (`1` FGA, `3` SGA), selected as the first-line clinical co-medication classes that map directly onto the `63`-gene CNS/PK panel and onto the CYP-inhibition, receptor and ion-channel axes (full 14-drug panel in Table 3e). Name no individual drug of the 14 in this sentence, give it no second sentence, and state no class count anywhere else in the manuscript.
```
RIGHT: These 14 comprise 10 monoaminergic antidepressants (6 SSRI, 2 SNRI, 1 NDRI, 1 TCA) and 4 representative antipsychotics (1 FGA, 3 SGA), the first-line clinical co-medication classes mapping directly onto the 63-gene CNS/PK panel and its CYP-inhibition, receptor and ion-channel axes (full 14-drug panel in Table 3e).
WRONG: The 14 psychiatric co-medications were chosen because they are commonly prescribed, and they include fluoxetine, sertraline, paroxetine and others.
```
  - **Stage-0 objective funnel statement (replaces the retired 24-compound purposive sampling).** State the funnel explicitly in 1-2 sentences in paragraph 1: `354` unique INCB entries (`178` Yellow, `176` Green) -> `35` exclusions -> `319` single PubChem CIDs (`145` Yellow, `174` Green) -> `50` surviving substances (`17` Yellow, `33` Green) meeting both mechanistic (`>= 1` of ChEMBL/BioAssay/BindingDB) and clinical (`>= 1` of DailyMed/ClinPGx/FAERS `generic_name`) criteria. Never call this cohort a "purposive clinical-core sample" and never cite the retired `24` / `38` / `46` / `60` / `480` / `1,109` counts.
  - Prose cites: `354`, `178`, `176`, `35`, `319`, `145`, `174`, `50`, `17`, `33`, `14`, `10`, `6`, `2`, `1`, `4`, `3`, `SSRI`, `SNRI`, `NDRI`, `TCA`, `FGA`, `SGA`, `63`, `64`, `1,261`, `561`, `700`, `2026-12-14`, `22`, `22/22`, `249,554`, `78,738`, `P31645`, `PMID: 9871604`, `0.81 nM`.
  - **2.1 holds exactly 3 placeholders - `<<TABLE_1a>>`, `<<TABLE_1b>>` and `<<TABLE_1c>>` - and ends there.** `<<TABLE_2a>>` and `<<TABLE_2b>>` belong to 2.2, never to 2.1. 2.1 also carries no sentence about CTD filtering, the GEO cuts or `GDS5047`: `34,596`, `1,168`, `96.62%`, the `1.0` and `0.5` cuts, `18`/`17`/`11`, `504`/`352` and `GDS5047` belong to 2.2 alone, and a second statement of any of those figures in 2.1 is a build failure.
- **2.2 Evidence tiers and edge filtering** (2 paragraphs). **This subsection opens on prose, never on a table:** write its first sentences, then `<<TABLE_2a>>`.
  - Tier 1 clinical labels and ClinPGx levels; Tier 2 human potency (`Ki/IC50/EC50/Kd < 10 uM` or Active BioAssay); Tier 3 rodent GEO DEG from `GDS1608` and `GDS2815` bridged by MyGene.info homologene; Tier 4 STRING v12 (`combined_score >= 700`), KEGG/Reactome and AOP-Wiki.
  - CTD literature-to-experimental filtering reduces `34,623` raw rows to `1,177` (`96.6%` noise reduction; unique chem-gene pairs `21,389 -> 236`). The GEO primary cut (`|log2FC| >= 1.0`) yields `18` probes, `17` native genes and `11` human orthologs; the sensitivity cut (`0.5`) yields `504` probes and `352` orthologs and is kept as a separate Axis-3 term. **`GDS5047` is a human Tier-2 GEO dataset (4 of the 18 primary probes: `EGR1`, `HSPA6`, `CCL2`, `CDKN1A`), separated by evidence tier from the rodent Tier-3 sources (`GDS1608`, `GDS2815`)** - reported that way and never listed among the rodent Tier-3 sources.
  - Prose cites: `10 uM`, `700`, `GDS1608`, `GDS2815`, `GDS5047`, `34,623`, `1,177`, `96.6%`, `1.0`, `0.5`, `18`, `11`, `504`, `352`.
- **2.3 Four-axis convergence scoring and circularity-free ablation** (2 paragraphs):
  - `S_base` is the naive direct-overlap count, an **integer on a 0-6 scale** (the observed range of the 1,261-pair cohort is `0` to `6`, the maximum being `FENTANYL + PAROXETINE` with 6 shared direct targets); `S_conv`, `S_indirect` and the four axis terms (`S_PK` pharmacokinetic, `S_PD_AOP` pharmacodynamic/AOP, `S_TX` **transcriptomic**, `S_ClinPGx` clinical-pharmacogenomic) are **min-max normalized to 0-100** across the 1,261-pair cohort, so the two scales are never compared numerically. `S_conv = 0.25 * S_PK + 0.30 * S_PD_AOP + 0.20 * S_TX + 0.25 * S_ClinPGx`.
  - **Axis 4 carries no FAERS term.** Where Section 2.3 defines Axis 4, write this as a plain statement about the score, for example: `Axis 4 (S_ClinPGx) contains no FAERS term.` `S_ClinPGx = norm((0.40/0.75) * norm(shared_pgx_genes_unique) + (0.35/0.75) * norm(psych_mean_score * psych_network_genes))`. FAERS co-reporting is the Stage-2 outcome (Section 4.4), so including it in the score that selects the pairs would make that check circular; `faers_log_couse` is computed and exported for the sensitivity analysis but never scored. Never write that Axis 4 contains, weights or is partly built from FAERS.
  - **The Open Targets layer behind `psych_network_genes` spans the whole nervous system, not psychiatry alone**: `10` disease terms in three classes - central psychiatric/addiction (`MDD`, `Schizophrenia`, `Bipolar disorder`, `ADHD`, `Substance use disorder`, `Opioid use disorder`), nociceptive (`Pain`, `Neuropathic pain`) and peripheral (`Peripheral nervous system disorder`), plus the shared depressant endpoint `Respiratory depression`. The interactions screened here act centrally and peripherally and can change analgesia in either direction, so this panel spans the nervous system rather than psychiatry alone.
  - **State the weighting correctly or not at all.** The largest weight is `0.30` on `S_PD_AOP`, so the score weights pharmacodynamic and AOP convergence most heavily; `S_PK` and `S_ClinPGx` follow at `0.25` each and `S_TX` is lowest at `0.20`. Any sentence claiming that the score weights pharmacokinetic amplification, exposure, or any other axis most heavily contradicts the formula as printed and fails the build. The safe form is to print the formula and say that the four weights were fixed before scoring, with the pharmacodynamic/AOP axis carrying the largest single weight at `0.30`.
  - `S_indirect` replaces Axis 2 with `S_PD_AOP_indirect`, which **drops the direct shared-target term and redistributes its entire weight across the three remaining Axis-2 components** - cross-MIE and shared key events, STRING PPI proximity, and shared KEGG/Reactome pathways. `S_base` enters nowhere in `S_indirect`, which is what makes the ablation circularity-free. The validation layers (ClinPGx phenoconversion, Open Targets one-sided Fisher with BH-FDR over the top `1,500` targets per disease, ClinicalTrials.gov exclusion audit, GTEx v8 liver vs CNS TPM, openFDA FAERS dual-universe ROR with the corrected four-stratum Noren Omega and the `rash` control) and the two pre-declared pharmacologic overrides are fixed before scoring, not post hoc.
  - Prose cites: `0-6`, `0-100`, the four weights, `1,500`, `rash`.

### 3. Cohort-Wide Screening and Selection of Three Core Pairs (7 paragraphs x 3 sentences, 460-520 words)
Place the `Fig2` image line after the first paragraph - never directly under the heading. The four placeholders of this section appear in manifest order, `<<TABLE_3a>>` first: `<<TABLE_3a>>` under the paragraph that first names the three selected pairs and the filtered candidates, then `<<TABLE_3b>>` under the ablation paragraph, then `<<TABLE_3c>>` under the robustness paragraph and `<<TABLE_3d>>` under the landscape paragraph. A section whose tables are printed 3b, 3c, 3d, 3a fails the build even though every table is present. Tables 2a and 2b belong to Section 2.2 - cite them, never place their placeholders again.

- **Paragraph 1 - what the naive baseline costs**: `S_base` ties `726` of `1,261` pairs at zero and `32` of the Top-50 `S_conv` pairs fall outside the `S_base` Top-50 (median rank gain `42.5`, max `491`), so direct target overlap discards most of the cohort's resolution.
- **Paragraph 2 - the circularity-free ablation and its honest negative result**: `Spearman(S_base, S_indirect) = 0.5861` against `0.6513` for `S_conv` and `0.9936` between `S_conv` and `S_indirect`; of `215` `S_base = 0` Cross-MIE pairs, `S_indirect` lifts `0/215` into the Top-50 and `5/215` into the Top-100 (best `ZOLPIDEM + DULOXETINE`, `S_indirect = 38.883`). PK inhibition and ClinPGx evidence, not Cross-MIE convergence alone, drive the upper ranks (Table 3b). **Then add exactly one or two sentences benchmarking the shipped score against an external post-marketing label**, still inside this paragraph and still citing Table 3b: labelling all `1,261` pairs by TWOSIDES [31] co-exposure (a condition at `PRR >= 2.0` with `5` or more co-exposed reports, `706` positives) gives `S_conv` an AUROC of `0.7017` against `0.6504` for `S_base`, a DeLong gain of `+0.0513` (`p = 4.015e-05`) that widens on the CNS, cardiac, respiratory, serotonergic, QT and overdose target endpoints. The confidence interval, AUPRC, precision at 50 and target-endpoint gain are printed by Table 3b and its footnote and stay there. Write it as an external concordance benchmark on a 2019 spontaneous-reporting snapshot, never as validation, ground truth or proof of the score.
- **Paragraph 3 - robustness of the ordering to both analytical choices, the mandatory non-contradictory contrast**: the GEO cut gives global rank stability (`Spearman = 0.9378`) against local Top-50 volatility (`Jaccard = 0.6129`, `1,071` pairs shifting more than 10 ranks); the axis weights give the same picture, with 4 leave-one-axis-out models at `Spearman 0.8672` to `0.9745` against the shipped ranking - the weakest when `S_PD_AOP` is dropped - and the 16-model `+/-0.10` grid never below `0.9782` (Table 3c). Reconcile the two in one sentence: neither choice drives the cohort ordering, but the head of the list does reshuffle, so `METHADONE + FLUOXETINE` staying inside ranks `1-17` is the robust claim while the mid-field `FENTANYL + BUPRENORPHINE` excursion of `79-294` and `FENTANYL + LORAZEPAM`'s `952-1,191` must not be over-read.
- **Paragraph 3b - the two audits of the ranking's own construction, 3 sentences, no table and no figure**: report both audits in full, including the one that qualifies the Stage-1 selection. Write the findings only, never a sentence about the reporting itself:
```
WRONG: This paragraph states both audits in full because either could have invalidated the Stage-1 selection.
RIGHT: FAERS is excluded from Stage-1 scoring, so the post-marketing check is independent of the ranking.
```
  - *Leakage, and how it was closed.* FAERS is the Stage-2 outcome, so any FAERS term inside the Stage-1 score would be a path from the outcome back into the ranking that chose the pairs. `S_ClinPGx` therefore carries **no FAERS term at all**: it is `(0.40/0.75) * norm(shared_pgx_genes_unique) + (0.35/0.75) * norm(psych_mean_score * psych_network_genes)`, and `faers_log_couse` is computed and reported but never scored. State the cost of that exclusion from the sensitivity analysis: the term would have been non-zero on only `12` of `1,261` pairs, and restoring it under the earlier `0.40/0.35/0.25` weighting leaves the ordering at `Spearman = 0.9985` with `49` of the Top-50 retained. Then state the one pair-level consequence that matters, without softening it: `METHADONE + FLUOXETINE` never carried the term and holds rank `3` of `1,261` either way, while `FENTANYL + MIDAZOLAM` did carry it - it sits at rank `256` under the shipped FAERS-free score and would sit at `117` with the term restored, which is why it is no longer a portfolio pair.
  - *What that means for the portfolio.* State Core Pair 1's selection basis as pharmacology and cross-MIE evidence: `FENTANYL + BUPRENORPHINE` is the top-ranked `Yellow List x Green List` pair under the direction-agnostic Track-1 rule, converging on `4` shared direct targets (`OPRM1`, `OPRK1`, `OPRD1` and `KCNH2`), `1` cross-MIE link and `21` shared key events, with `S_PK = 0.0` because no CYP or transporter edge between the two is measured. Say in the same sentence that the convergence is **bidirectional** - a full `OPRM1` agonist combined with a partial agonist/antagonist can both deepen the shared respiratory and `KCNH2` liability and blunt analgesia - and that Track 1 admits potentiating and opposing pairs on the same score, so the direction is reported rather than assumed. Write that basis positively and move on.
    - Do not write a sentence *about* the manuscript's own claims. In particular, never write a clause of the form `and no sentence anywhere may imply that it is`, `this report does not claim`, or `it is not presented as X` - say what the pair **is**, and the reader draws the rest.
    - WRONG: `FENTANYL + BUPRENORPHINE` is not presented as a synergy pair and no sentence anywhere may imply that it is.
    - RIGHT: `FENTANYL + BUPRENORPHINE` converges on `4` shared opioid-receptor and `KCNH2` targets with `1` cross-MIE link and `21` shared key events, and the direction of that convergence is reported per pair rather than assumed.
  - *Degree confounding.* A score assembled from database edge counts can simply reward the best-studied drugs: `S_conv` correlates with the raw target-degree product at `Spearman = 0.7342`, and an OLS on `log1p(n_targets_a)`, `log1p(n_targets_b)` and their interaction explains `57.75%` of its variance. Re-ranking all `1,261` pairs on that model's residuals leaves `METHADONE + FLUOXETINE` at rank `5` and moves `FENTANYL + BUPRENORPHINE` up to `85` (whole-cohort `Spearman = 0.4829`, `30` of the Top-50 retained), so neither core pair is an artefact of study intensity. `FENTANYL + LORAZEPAM` moves from `1,035` to `335`, which is the quantitative separation of the two causes of its low shipped rank: lorazepam's `0` Tier-2 target edges are missing evidence that the degree control removes, and only the remainder is genuine absence of convergence. Close the degree control with the normalisation check already computed: re-scoring the four axes as within-cohort percentiles instead of min-max reproduces the shipped ordering at `Spearman = 0.9624`, with `METHADONE + FLUOXETINE` at rank `3`, so the ranking is not an artefact of the min-max scale.
  - Prose cites: `12`, `1,261`, `0.9985`, `49`, `3`, `256`, `117`, `0.7342`, `57.75%`, `5`, `85`, `0.4829`, `30`, `1,035`, `335`, `0.9624`.
  - Three prohibitions: never call either audit a validation of the score; never write that the FAERS-restored or degree-controlled ranking is the correct one (both are sensitivity analyses on a frozen table); and never use the degree control to upgrade `FENTANYL + LORAZEPAM`, whose role stays the pre-declared PK-sparing contrast at its shipped rank of `1,033`.
- **Paragraph 4 - the two-axis landscape of the cohort**: of all `1,261` pairs, the `220` that score on both `S_PK` and `S_PD_AOP` hold `43` of the `50` highest ranks, against `6` of `50` for the `684` PK-free but PD-positive pairs, so pharmacokinetic amplification is what concentrates the head of the list (Table 3d). The group means are cells of Table 3d and stay there. Close on the honest reading: the map is descriptive of this cohort, names no antagonistic or protective quadrant, and both `FENTANYL + LORAZEPAM` and `FENTANYL + BUPRENORPHINE` sit at `S_PK = 0` - for lorazepam because it contributes `0` Tier-2 affinity edges, which is missing evidence rather than demonstrated absence of liability, and for buprenorphine because no CYP or transporter edge with fentanyl is measured.
- **Paragraph 5 - pharmacological filtering of three high-ranking candidates** (3 sentences, one per pair, ranks and scores left to Table 3a): the data-driven rank-1 pair `MDMA + FLUOXETINE` (`S_conv = 66.246`, `S_base = 5`) is excluded because fluoxetine's `SLC6A4` (SERT) blockade counteracts the SERT-dependent MDMA neurotoxicity that its CYP inhibition would amplify. `PHENTERMINE + FLUVOXAMINE` is the experimental-filtering counterexample, its CTD co-occurrence of `3` collapsing to `0` supported edges. `MIDAZOLAM + RISPERIDONE` is discarded because the only antagonism signal was a non-neural LINCS concordance of `-0.1667` in `A549`/`VCAP`, so no antagonism comparator survives.
- **Paragraph 6 - the three pairs carried into Stage 2**: `METHADONE + FLUOXETINE` (rank `3/1,261`, `S_conv = 60.178`, Strong) as the high-risk psychiatric co-medication. **One sentence must say why this pair and not the two that outrank it on the same track.** `FENTANYL + FLUOXETINE` (rank `2`) and `METHYLPHENIDATE + FLUOXETINE` (rank `6`) both score above or near it, but the fentanyl axis is already carried by Core Pair 1 and the PK-sparing comparator, so selecting `FENTANYL + FLUOXETINE` would spend two of three portfolio slots on the same opioid; `METHADONE + FLUOXETINE` is chosen instead because it is the only candidate that combines a measured triple CYP inhibition (`CYP2D6`, `CYP2C19`, `CYP3A4`) with a clinical QT and serotonin-syndrome cohort to anchor it. Write that as a declared selection with its reason, never as a data-driven rank; `FENTANYL + BUPRENORPHINE` (rank `127/1,261`, `1/561` Yellow x Green, `S_conv = 32.199`, Strong) as the direction-agnostic cross-MIE receptor-convergence case; and `FENTANYL + LORAZEPAM` (rank `1,033/1,261`, `S_conv = 4.598`, Weak) as the pre-declared PK-sparing contrast that isolates the pharmacokinetic contribution while leaving the receptor-level liability intact.

### 4. Deep-Dive Mechanistic and Clinical Validation of the Three Core Pairs (10 paragraphs x 3-4 sentences, 780-850 words)
This is the analytical core of the manuscript. Place `Fig3` and `<<TABLE_3e>>` in 4.1, `Fig4` in 4.2, `Fig5` with `<<TABLE_4a>>`, `<<TABLE_4b>>`, `<<TABLE_4c>>` and `<<TABLE_4d>>` in 4.3, and `Fig6` with `<<TABLE_5a>>` and `<<TABLE_6a>>` in 4.4. Each image line is preceded by prose of its own subsection; a heading is never followed directly by a figure or by a placeholder.

- **4.1 High-risk psychiatric co-medication: `METHADONE + FLUOXETINE`** (4 paragraphs): paragraphs 1-2 carry **Frame B** (section 3.0) - hepatic inhibition and CNS-side efflux interference as two measured edges in two compartments, with all three of Frame B's prohibitions in force.
  - Triple CYP inhibition raising methadone exposure: `FLUOXETINE -| CYP2D6` (`pChEMBL = 6.2`), `FLUOXETINE -| CYP2C19` (`pChEMBL = 7.4`), `FLUOXETINE -| CYP3A4` (`pChEMBL = 5.4`), the three strongest contributors to `S_PK = 73.077` [6]; anchor this directly to clinical patient evidence showing fluoxetine selectively elevates active `(R)`-methadone concentrations via CYP2D6 inhibition in `7` maintained patients [23] (PMID: 10950475) and to the `6,790`-inpatient psychiatric ECG cohort in which drug-induced long QT (`QTc >= 500 ms`, `0.9%`, `N = 62`, `5` sudden deaths, `7` torsades de pointes) significantly over-represented both methadone and fluoxetine [24] (PMID: 24306340).
  - The separate efflux interference `METHADONE -| ABCB1 -> FLUOXETINE` (`pChEMBL = 5.1`), which modulates distribution and is a mechanism distinct from metabolic-enzyme phenoconversion (write it that way, e.g. `a distributional mechanism distinct from metabolic-enzyme phenoconversion`); `ABCB1` is an efflux transporter and carries no phenoconversion call.
  - Pharmacodynamic convergence on `KCNH2` (hERG) and `OPRK1` as shared direct targets with `SLC6A4` among the `3` shared pharmacogenes (`ABCB1`, `CYP2D6`, `SLC6A4`), `15` shared key events [9], `14` shared pathways [12, 13] and `24` STRING edges [11] - a multi-route amplification in which exposure and cardiac/serotonergic liability rise together (`Fig3` Panel B).
  - Paragraph 4, the compressed within-cohort mitigation contrast (directly followed by `<<TABLE_3e>>`): of the `14` psychiatric co-medications paired with `METHADONE`, `0` are free of a PK edge (`11` carry CYP inhibition and `3` carry ABCB1 efflux only), and only `ESCITALOPRAM` (rank `168/1,261`, `S_conv = 29.934`, `S_PK = 15.385`, single `CYP2C19` edge at `pChEMBL = 5.5`) is simultaneously lower on PK, PD and ClinPGx than `FLUOXETINE`, whereas `SERTRALINE` matches `S_PK = 73.077` with higher `S_ClinPGx = 97.199` (full 14-partner quantitative matrix in Table 3e). State the `METHADONE + ESCITALOPRAM` post-marketing check (`2026-12-14`, `396` all-reports co-exposures with `2` serotonin-syndrome reports; `1/19` class-restricted; `Omega025 < 0` in both [18]) concisely as too sparse to evaluate, and close with the symmetry sentence: in both tracks the lower-burden partner removes pharmacokinetic edges while leaving receptor-level liability untouched.
  - Place `<<TABLE_3e>>` directly beneath Paragraph 4.
  - Prose cites: `6.2`, `7.4`, `5.4`, `5.1`, `15`, `14`, `24`, `3`, `KCNH2`, `OPRK1`, `SLC6A4`, `ABCB1`, `ESCITALOPRAM`, `29.934`, `168/1,261`, `15.385`, `5.5`, `CYP2C19`, `396`, `2026-12-14`, `SERTRALINE`, `97.199`, `[23]`, `[24]`.
- **4.2 Cross-MIE receptor convergence versus the PK-sparing contrast** (3 paragraphs):
  - `FENTANYL + BUPRENORPHINE`, Core Pair 1 and the top-ranked `Yellow List x Green List` pair under the direction-agnostic Track-1 rule: `4` shared direct human targets (`OPRM1`, `OPRK1`, `OPRD1`, `KCNH2`), `1` cross-MIE link [9], `21` shared key events and `16` shared pathways [12, 13], with `S_PK = 0.0` because no CYP or transporter edge between the two is measured (`Fig3` Panel A). State the direction explicitly and in both senses, because Track 1 is direction-agnostic: a full `OPRM1` agonist combined with a partial agonist/antagonist converges on the same receptors and the same `KCNH2` liability, and that convergence can act in either direction - deepening the shared respiratory and cardiac endpoint, or blunting fentanyl analgesia through receptor competition. The pair's `interaction_direction` is `undetermined` because no shared L1000 signature exists for it, which is an absent measurement and not evidence that the two effects cancel (write it as such, e.g. `the direction is undetermined because no shared L1000 signature was measured, which is not evidence that the effects cancel`). Anchor opioid plus sedative respiratory depression to human clinical data: in `12` volunteers, midazolam + fentanyl caused hypoxemia (`SpO2 < 90%`) in `11/12` and apnea (`>= 15 s`) in `6/12` versus `0/12` apnea with fentanyl alone [25] (PMID: 2122773), and in `37,879` Medicare beneficiaries, concurrent high-dose opioid + benzodiazepine trajectories reached `HR = 6.98` (`95% CI: 3.11-15.64`) for 6-month opioid overdose [26] (PMID: 35224799).
  - The controlled substitution compares the two benzodiazepine partners of fentanyl (Core Pair 1 is not one of its arms). Open with the science, for example `Within fentanyl's two benzodiazepine partners, FENTANYL + MIDAZOLAM ...`: `FENTANYL + MIDAZOLAM`, which sits in the cohort at rank `256/1,261` with `S_PK = 23.077` on a single `MIDAZOLAM -| CYP3A4 -> FENTANYL` edge at `pChEMBL = 7.3` [6], `1` cross-MIE link and `18` shared key events, is compared with the same opioid paired with UGT-glucuronidated `LORAZEPAM`, whose clearance is governed by `UGT2B15` (`UGT2B15\*2/\*2` showing `0.58`-fold lower clearance in `24` volunteers [27], PMID: 15961980) and spared by broad CYP inhibition with cimetidine in `8` subjects [28] (PMID: 6106621). The substitution removes the PK amplification entirely (`S_PK = 0.0`, `0` Tier-2 edges, `0` shared key events, `S_conv = 4.598`), isolating the pharmacokinetic term as the driver of the difference. Core Pair 1 is not part of this substitution: it carries `S_PK = 0.0` itself, so there is no pharmacokinetic term in it to remove.
  - The mandatory safety qualification: receptor-level additive opioid plus benzodiazepine respiratory depression remains fully intact, so `FENTANYL + LORAZEPAM` is a PK-sparing mechanistic contrast and never a safe clinical alternative. All three core pairs record `0.000` AOP x LINCS concordance (`Fig4` Panel B [10]) - a null/zero result from non-neural cancer-line coverage, neither negative concordance nor positive confirmation.
  - Prose cites: `4`, `OPRM1`, `OPRK1`, `OPRD1`, `KCNH2`, `1`, `21`, `16`, `S_PK = 0.0`, `256/1,261`, `23.077`, `7.3`, `18`, `0.58`, `4.598`, `0.000`, `11/12`, `6/12`, `6.98`, `[25]-[28]`.
- **4.3 Psychiatric linkage, trial gap and pharmacogenomic phenoconversion** (3 paragraphs):
  Paragraph 2 names **Frame A** (section 3.0) in its closing sentence: the trial-exclusion gap and the phenoconversion matrix are two separate blind spots that coincide on the same co-exposed patients, with no claim about how many patients or at what rate.
  The four placeholders of 4.3 are printed in manifest order - `<<TABLE_4a>>`, `<<TABLE_4b>>`, `<<TABLE_4c>>`, `<<TABLE_4d>>` - so the paragraph that reports phenoconversion comes first and Table 4c is placed where paragraph 2 cites it, never after Table 4d. A section whose tables are printed 4b, 4a, 4c, 4d fails the build.
  - **Paragraph 1 - ClinPGx phenoconversion directly linked to empirical patient cohort genotypes** (ends with `<<TABLE_4a>>`): State the ClinPGx predicted phenoconversion calls (methadone `CYP2D6`, `CYP2C19` and `CYP3A4` under fluoxetine, each shifting `IM/NM -> PM` and `UM -> IM`, converting a genotypic normal or intermediate metaboliser into a functional poor metaboliser by co-medication alone; Table 4a [14, 15]). **Empirically**, and without starting a new paragraph, connect those computational phenoconversion calls to the locked **empirical human cohort genotype measurements**: in `179` methadone-maintenance patients, `CYP2B6\*6/\*6` slow metabolizers (`n = 11`) had longer mean QTc (`439 +/- 25 ms` vs `421 +/- 25 ms` in `168` non-`\*6/\*6` carriers, `+18 ms`, `p = 0.017`) and `OR = 4.5` (`95% CI: 1.2-17.7`, `p = 0.03`) for prolonged QTc alongside `3.5`-fold stronger `(S)`-methadone hERG block [29] (PMID: 17329992), while in `62` maintenance patients (`155` steady-state serum samples), `CYP2B6\*6/\*6` homozygotes showed a `1.93`-fold higher methadone C/D ratio (`17.8` vs `9.2 nmol/L/mg`, `p < 0.001`) [30] (PMID: 28723731). Every converting cell in Table 4a is a `METHADONE` row, so never write that fentanyl's `CYP3A4` converts under midazolam. Close with the double blind spot sentence.
  - **Paragraph 2 - Open Targets panel-consistency check (no self-contradiction) + clinical psychiatric anchors** (carries `<<TABLE_4b>>`, then `<<TABLE_4c>>`): Report Open Targets concisely from the outset as a **63-gene panel-background consistency check**: `46` of the `57` network genes belong to the pre-declared `63`-gene CNS/PK panel, and refitting the one-sided Fisher test against that `63`-gene background leaves `0` of the `10` nervous-system terms significant at `p < 0.05` (Table 4b, `Fig5` [16]). The genome-wide gene-universe background and every odds ratio computed against it are retired: the panel-background refit is the only Open Targets result the manuscript carries, and no sentence anywhere may report a psychiatric disorder as enriched. The disorder-level odds ratios and the BH-FDR enrichment claim are build failures wherever they appear:
    - WRONG: Because 46 of the 57 network genes originate from the pre-declared 63-gene panel, Open Targets serves only as a consistency check in which 0 of 10 terms reach p < 0.05. All 10 nervous-system terms are enriched at BH-FDR < 0.05 in the 64-gene network, most strongly MDD and opioid use disorder.
    - RIGHT: Because 46 of the 57 network genes originate from the pre-declared 63-gene CNS/PK panel, Open Targets serves only as a panel-background consistency check in which 0 of 10 nervous-system terms reach p < 0.05 (Table 4b, Fig5 [16]). The primary clinical axis of psychiatric disease linkage is established from three direct evidence streams instead.
  - Immediately establish the primary clinical axis of psychiatric disease linkage from three direct evidence streams: **DailyMed** FDA psychiatric and pain indications/warnings [20], **CTD** curated therapeutic/mechanistic literature [8], and the **ClinicalTrials.gov** co-use exclusion audit (`292` of `695` psychiatric/SUD trials, `42.0%`, exclude opioid/benzodiazepine/SUD co-use and `262` exclude suicidality; Table 4c [17]) - placing the evidence gap directly on the co-exposed population.
  - **Paragraph 3 - the genotype-by-co-medication stratification** (2 sentences, then `<<TABLE_4d>>`): read the phenoconversion calls, empirical cohort measurements, and stereoselective/active-metabolite differences (`(R)`- vs `(S)`-methadone, fluoxetine's persistent `norfluoxetine`, and buprenorphine's `ABCB1`-substrate metabolite `norbuprenorphine`) in one frame by crossing the patient's `CYP2B6` genotype with the SSRI co-medication - the same pharmacokinetic pressure (`S_PK = 73.077` under `FLUOXETINE` and `SERTRALINE`, `15.385` under `ESCITALOPRAM`) lands on a `CYP2B6 \*6/\*6` stratum whose untreated QTc and clearance already differ from the non-`\*6/\*6` reference (Table 4d). The second sentence ends on that `(Table 4d)` citation and `<<TABLE_4d>>` follows directly; no third sentence is added.
  - Prose cites: `46`, `57`, `63`, `0`, `10`, `292`, `695`, `42.0%`, `262`, `179`, `439`, `421`, `4.5`, `17.8`, `9.2`, `1.93`, `73.077`, `15.385`, `[8]`, `[14]-[17]`, `[20]`, `[29]`, `[30]`.
- **4.4 Post-marketing FAERS stress test and GTEx spatial check** (2 paragraphs):
  - FAERS enters the study only here. It is not a term in any Stage-1 axis, so the FAERS check is independent of the ranking that chose the pairs; state that in one clause, for example `FAERS is not a term in any Stage-1 axis, so this is an independent post-hoc check on pairs ranked without it`. The corrected four-stratum Noren Omega [1] passes the `rash` negative control (`Omega025 <= 0`) on all `3/3` estimable core pairs in the class-restricted universe and all `4/4` rows in the all-reports universe in openFDA FAERS [18], which is what licenses the class-restricted comparison (`Fig6`, Table 5a); the filtered counterexample `PHENTERMINE + FLUVOXAMINE` has `0` co-exposed reports and no estimable Omega in the class-restricted universe, which is reported as not estimable rather than as a pass. The class-restricted reading is the decisive result: `FENTANYL + BUPRENORPHINE` respiratory depression is not super-additive (`ROR = 1.379`, `95% CI 0.966-1.969`, `Omega025 = -0.679`), the PK-sparing `FENTANYL + LORAZEPAM` cell is clearly below expectation, and `METHADONE + FLUOXETINE` serotonin syndrome is too sparse to evaluate (`n111 = 1`). Explain in one sentence that the all-reports `ROR = 14.346` for `FENTANYL + BUPRENORPHINE` alongside `Omega025 = -1.172` reflects single-drug baseline reporting and channelling rather than synergy. **Close the paragraph with one or two sentences on the supplementary QT row of Table 5a**, stated as stratum-dependent and not as a demonstrated interaction: `METHADONE + FLUOXETINE` QT prolongation is too sparse to evaluate in the SRI class-restricted universe (`2` of `61` co-exposed reports, `Omega025 = -2.954`), while an Opioid Agonist class-restricted sensitivity analysis (`18` of `228`) and the all-reports universe (`60` of `1,336`) both place it above expectation (`Omega025 = +1.337` and `+0.266`), and the TWOSIDES snapshot reports `PRR = 20.000` for QT prolongation and `100.000` for torsade de pointes [31]. Say in the same place that the disagreement between the two class-restricted universes is itself the result: the comparator class decides the signal, so the QT row is reported as supplementary and no synergy is claimed from it.
  - **One external cross-check, in two sentences, plus one Independent Action boundary sentence closing the FAERS paragraph.** TWOSIDES [31], the Tatonetti Lab's FAERS mining release, computes a proportional reporting ratio for a drug pair against a **propensity-score-matched control group**. Write: the published TWOSIDES PRRs for the three core cells - `FENTANYL + BUPRENORPHINE` respiratory depression `11.333`, `METHADONE + FLUOXETINE` serotonin syndrome `10.000`, `FENTANYL + LORAZEPAM` respiratory depression `5.926` - are elevated and preserve the rank order of the all-reports RORs in Table 5a, yet this 2019 snapshot is concordance of direction and ordering only, not a replication of Table 5a and no override of the class-restricted reading. Follow with one concise Independent Action sentence: formally classifying synergy or antagonism requires shared-cohort absolute risks (`p0`, `pA`, `pB`, `pAB`), excess risk `Ei = (pi - p0)/(1 - p0)`, and expected joint effect `EA + EB - EA * EB` against a prespecified margin `delta`, so spontaneous reports (`FAERS` [18], `TWOSIDES` [31]) and single-drug label frequencies (`SIDER 4.1` [32]) leave formal interaction status indeterminate (Table 6b).
  - GTEx v8 [19] spatial check (Table 6a): the expected compartmentalisation holds in aggregate (`11/12` PK genes liver-enriched, `34/51` PD genes CNS-enriched) with declared exceptions (`ABCB1` CNS-enriched; `17/51` PD genes not CNS-enriched), and adding `Heart_Left_Ventricle` confirms high cardiac `KCNH2` (hERG) expression (`26.58 TPM` vs `0.13 TPM` liver), directly explaining why non-neural, non-cardiac `LINCS` cancer lines (`A549`, `VCAP`, `MCF7`) return `0.000` concordance.
  - Prose cites: `rash`, `3/3`, `4/4`, `1.379`, `-0.679`, `n111 = 1`, `14.346`, `-1.172`, `11/12`, `34/51`, `26.58`, `0.13`, `[31]`, `[32]`.

### 5. Limitations, Evidence Boundaries and Safety Scope (2 paragraphs, 160-240 words)
**This section opens on prose, never on a table:** write paragraph 1 first, and place `<<TABLE_6b>>` after it. Table 6a stays in Section 4.4 - cite it, never place its placeholder twice.

- **De-duplication rule (binding):** this section is the single place where the six limitation classes of Table 6b are *interpreted*. `BindingDB`'s legacy SOAP 404 recovery via REST (target-level coverage while compound-level scoring stays on ChEMBL + PubChem BioAssay), the LINCS `0.000` null concordance from non-neural cancer lines, the Open Targets top-1,500 truncation and the FAERS spontaneous-reporting/channelling bias are each named once where their result is reported in Sections 2-4 and then consolidated here. Do not add a bullet list duplicating Table 6b. Section 5 states the limitations themselves and never describes how they are distributed across the document:
```
WRONG: The six declared limitation classes are consolidated here and none is re-argued in Sections 2-4.
RIGHT: The six declared limitation classes are consolidated here.
```
- **Paragraph 1** (4 sentences) carries **Frame C** (section 3.0): one sentence introducing the three observed failure modes of automated interaction mining as an audit protocol, then one sentence each for direction blindness (`MDMA + FLUOXETINE`), assay-context mismatch (LINCS `0.000` from non-neural lines) and the base-rate/channelling illusion (all-reports `ROR = 14.346` against `Omega025 = -1.172`), each ending in the audit step it implies. Frame C's prohibitions hold: observed once each in this cohort, offered as a checklist, never validated, general or exhaustive.
- **The limitation enumeration is carried by Table 6b alone.** Version 4 spent a whole paragraph restating the rows of that table in prose; that paragraph is removed. Do not reintroduce it.
- **Table 6b must carry these three cohort-boundary statements, stated plainly and without hedging.** They qualify the Stage-0 cutoff itself, so they belong in the table and nowhere else:
  1. *The clinical axis is a US labelling axis.* The clinical arm of the cutoff is `DailyMed` / `ClinPGx` / `openFDA FAERS generic_name`, all keyed to US FDA labelling, so benzodiazepines licensed only in Europe or Japan - `flunitrazepam`, `etizolam`, `nitrazepam`, `lormetazepam` - pass the mechanistic arm and fail the clinical one. They are absent from the cohort as an artefact of jurisdiction, not because of anything about their pharmacology.
  2. *`mech = 0` means no record, not no mechanism.* For the `8` borderline substances that cleared the identity arm and failed only the mechanistic one (`remifentanil`, `pentobarbital`, `difenoxin`, `heroin`, `dihydrocodeine`, `butalbital`, `clorazepate`, `phendimetrazine`), `mech = 0` records the absence of a human-sample potency measurement below `10 uM` in the queried databases. It is a statement about the evidence, never about the compound.
  3. *The psychiatric arm is bounded too.* Mood stabilisers and anticonvulsants (`lithium`, `valproate`, `carbamazepine`, `lamotrigine`), the atypical sedating antidepressants (`mirtazapine`, `trazodone`) and any interaction driven by CYP **induction** rather than inhibition lie outside the present `63`-gene, inhibition-centred screen. This row is carried by Table 6b's scoring-and-selection row; Section 5 prose never restates it.
- **Paragraph 2** (3 sentences): the safety scope. This is a public-data computational hypothesis-generation study for adverse-event prevention; it gives no clinical prescribing guidance, no validated antidote claim, no dosing, no synthesis and no toxicity-enhancing instruction, and every Tier 4 convergence finding - including all three core pairs - requires experimental and clinical validation before use.

### References (excluded from body word count)
Use the heading `## References`. **No Markdown table and nothing else after this point** - the reference list ends the document.

**Reproduce the 32 entries below verbatim, in this order, as a bracket-numbered list (`[1]` to `[32]`).** Cite them inline in the body using `[1]`, `[2, 3]`, `[23, 24]`, `[31, 32]` (at least 15 inline citations in body prose, and at least 5 clinical/PGx `PMID:` citations). Do not invent authors, volumes, page ranges, PMIDs or additional entries: a fabricated citation is a factual error of the same severity as a fabricated statistic.

Each reference entry stands alone, separated from the next by one blank line, so the list renders as 32 separate entries instead of one run-on paragraph:
```
WRONG (one run-on paragraph):
[1] Noren GN, ... Stat Med. 2008;27(16):3057-3070.
[2] International Narcotics Control Board. Yellow List ...

RIGHT (blank line between entries):
[1] Noren GN, ... Stat Med. 2008;27(16):3057-3070.

[2] International Narcotics Control Board. Yellow List ...
```

```

[1] Noren GN, Sundberg R, Bate A, Edwards IR. A statistical methodology for drug-drug interaction surveillance. Stat Med. 2008;27(16):3057-3070. https://doi.org/10.1002/sim.3247

[2] International Narcotics Control Board. Yellow List: List of Narcotic Drugs under International Control. 65th ed. Vienna: INCB. https://www.incb.org/incb/en/narcotic-drugs/Yellowlist/yellow-list.html

[3] International Narcotics Control Board. Green List: List of Psychotropic Substances under International Control. 36th ed. Vienna: INCB. https://www.incb.org/incb/en/psychotropics/green-list.html

[4] UniProt Consortium. UniProt: the Universal Protein Knowledgebase in 2023. Nucleic Acids Res. 2023;51(D1):D523-D531. https://doi.org/10.1093/nar/gkac1052. Accessed 2026-12-14.

[5] Kim S, Chen J, Cheng T, et al. PubChem 2023 update. Nucleic Acids Res. 2023;51(D1):D1373-D1380. https://doi.org/10.1093/nar/gkac956. Accessed 2026-12-14.

[6] Zdrazil B, Felix E, Hunter F, et al. The ChEMBL Database in 2023: a drug discovery platform spanning multiple bioactivity data types and time periods. Nucleic Acids Res. 2024;52(D1):D1180-D1192. https://doi.org/10.1093/nar/gkad1004. Accessed 2026-12-14.

[7] BindingDB. Binding affinity database, official REST API (/rest/getLigandsByUniprots). https://bindingdb.org. Accessed 2026-12-14.

[8] Davis AP, Wiegers TC, Johnson RJ, Sciaky D, Wiegers J, Mattingly CJ. Comparative Toxicogenomics Database (CTD): update 2023. Nucleic Acids Res. 2023;51(D1):D1257-D1262. https://doi.org/10.1093/nar/gkac833. Accessed 2026-12-14.

[9] AOP-Wiki. Adverse Outcome Pathway knowledge base, OECD and US EPA. https://aopwiki.org. Accessed 2026-12-14.

[10] Subramanian A, Narayan R, Corsello SM, et al. A Next Generation Connectivity Map: L1000 Platform and the First 1,000,000 Profiles. Cell. 2017;171(6):1437-1452.e17. https://doi.org/10.1016/j.cell.2017.10.049

[11] Szklarczyk D, Kirsch R, Koutrouli M, et al. The STRING database in 2023: protein-protein association networks and functional enrichment analyses for any sequenced genome of interest. Nucleic Acids Res. 2023;51(D1):D638-D646. https://doi.org/10.1093/nar/gkac1000. Accessed 2026-12-14.

[12] Kanehisa M, Furumichi M, Sato Y, Ishiguro-Watanabe M, Tanabe M. KEGG: integrating viruses and cellular organisms. Nucleic Acids Res. 2021;49(D1):D545-D551. https://doi.org/10.1093/nar/gkaa970. Accessed 2026-12-14.

[13] Milacic M, Beavers D, Conley P, et al. The Reactome Pathway Knowledgebase 2024. Nucleic Acids Res. 2024;52(D1):D672-D678. https://doi.org/10.1093/nar/gkad1025. Accessed 2026-12-14.

[14] Whirl-Carrillo M, Huddart R, Gong L, et al. An Evidence-Based Framework for Evaluating Pharmacogenomics Knowledge for Personalized Medicine. Clin Pharmacol Ther. 2021;110(3):563-572. https://doi.org/10.1002/cpt.2350

[15] ClinPGx. Pharmacogenomics knowledge resource, successor to PharmGKB. https://www.clinpgx.org. Accessed 2026-12-14.

[16] Ochoa D, Hercules A, Carmona M, et al. The next-generation Open Targets Platform: reimagined, redesigned, rebuilt. Nucleic Acids Res. 2023;51(D1):D1353-D1359. https://doi.org/10.1093/nar/gkac1046. Accessed 2026-12-14.

[17] ClinicalTrials.gov. National Library of Medicine (US), API version 2. https://clinicaltrials.gov/data-api/api. Accessed 2026-12-14.

[18] openFDA. US Food and Drug Administration Adverse Event Reporting System, drug/event endpoint. https://open.fda.gov/apis/drug/event/. Accessed 2026-12-14.

[19] GTEx Consortium. The GTEx Consortium atlas of genetic regulatory effects across human tissues. Science. 2020;369(6509):1318-1330. https://doi.org/10.1126/science.aaz1776

[20] DailyMed. National Library of Medicine (US) structured product labels, REST API version 2. https://dailymed.nlm.nih.gov/dailymed/. Accessed 2026-12-14.

[21] Barrett T, Wilhite SE, Ledoux P, et al. NCBI GEO: archive for functional genomics data sets--update. Nucleic Acids Res. 2013;41(D1):D991-D995. https://doi.org/10.1093/nar/gks1193. Datasets GDS1608, GDS2815 and GDS5047 accessed 2026-12-14.

[22] Xin J, Mark A, Afrasiabi C, et al. High-performance web services for querying gene and variant annotation. Genome Biol. 2016;17(1):91. https://doi.org/10.1186/s13059-016-0953-9. MyGene.info accessed 2026-12-14.

[23] Eap CB, Bertschy G, Powell K, Baumann P. Fluvoxamine and fluoxetine do not interact in the same way with the metabolism of the enantiomers of methadone. J Clin Psychopharmacol. 1997;17(2):113-117. https://doi.org/10.1097/00004714-199704000-00010. PMID: 10950475.

[24] Girardin FR, Gex-Fabry M, Berney P, Shah D, Gaspoz JM, Dayer P. Drug-induced long QT in adult psychiatric inpatients: the 5-year cross-sectional ECG Screening Outcome in Psychiatry study. Am J Psychiatry. 2013;170(12):1468-1476. https://doi.org/10.1176/appi.ajp.2013.12060860. PMID: 24306340.

[25] Bailey PL, Pace NL, Ashburn MA, Moll JW, East KA, Stanley TH. Frequent hypoxemia and apnea after sedation with midazolam and fentanyl. Anesthesiology. 1990;73(5):826-830. https://doi.org/10.1097/00000542-199011000-00005. PMID: 2122773.

[26] Lo-Ciganic WH, Hincapie-Castillo J, Wang T, Ge Y, Jones BL, Huang JL, et al. Dosing profiles of concurrent opioid and benzodiazepine use associated with overdose risk among US Medicare beneficiaries: group-based multi-trajectory models. Addiction. 2022;117(7):1982-1997. https://doi.org/10.1111/add.15857. PMID: 35224799.

[27] Chung JY, Cho JY, Yu KS, Kim JR, Jung HR, Lim KS, et al. Effect of the UGT2B15 genotype on the pharmacokinetics, pharmacodynamics, and drug interactions of intravenous lorazepam in healthy volunteers. Clin Pharmacol Ther. 2005;77(6):486-494. https://doi.org/10.1016/j.clpt.2005.02.006. PMID: 15961980.

[28] Patwardhan RV, Yarborough GW, Desmond PV, Johnson RF, Schenker S, Speeg KV. Cimetidine spares the glucuronidation of lorazepam and oxazepam. Gastroenterology. 1980;79(5 Pt 1):912-916. https://pubmed.ncbi.nlm.nih.gov/6106621/. PMID: 6106621.

[29] Eap CB, Crettol S, Rougier JS, Schläpfer J, Sintra Grilo L, Déglon JJ, et al. Stereoselective block of hERG channel by (S)-methadone and QT interval prolongation in CYP2B6 slow metabolizers. Clin Pharmacol Ther. 2007;81(5):719-728. https://doi.org/10.1038/sj.clpt.6100120. PMID: 17329992.

[30] Kringen MK, Chalabianloo F, Bernard JP, Bramness JG, Molden E, Høiseth G. Combined Effect of CYP2B6 Genotype and Other Candidate Genes on a Steady-State Serum Concentration of Methadone in Opioid Maintenance Treatment. Ther Drug Monit. 2017;39(5):550-555. https://doi.org/10.1097/FTD.0000000000000437. PMID: 28723731.

[31] Tatonetti NP, Ye PP, Daneshjou R, Altman RB. Data-driven prediction of drug effects and interactions. Sci Transl Med. 2012;4(125):125ra31. https://doi.org/10.1126/scitranslmed.3003377. PMID: 22422992. TWOSIDES release effect_nsides-2019-11-13, https://nsides.io/, queried 2026-12-14.

[32] Kuhn M, Letunic I, Jensen LJ, Bork P. The SIDER database of drugs and side effects. Nucleic Acids Res. 2016;44(D1):D1075-D1079. https://doi.org/10.1093/nar/gkv1075. https://sideeffects.embl.de/
```
