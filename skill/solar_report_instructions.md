# Skill: Reproducible Scientific Report Generation (`report/final_report.md`)

## 1. Purpose and Scope
This skill governs deterministic generation of a publication-grade English research report at `report/final_report.md` that compiles to **13-15 A4 pages** (at most 20 is the hard requirement; 13-15 is also the recommended band and 21 or more is a hard failure, as is 9 or fewer). The compiled body is gated at 2,900-5,200 words with a recommended band of 3,300-5,100; the recommended ceiling is held strictly below the hard ceiling, so no draft can be inside the recommended band and outside the hard bound at the same time and passes every automated QA gate in `skill/validate_and_build.py` on the first execution.

The manuscript reports a **two-stage study** in **five numbered sections**. The model writes prose and table placeholders only; the 17 tables are injected from `skill/report_tables.py`:
- **Stage 1 (Sections 2-3)**: objective Stage-0 funnel screening of the entire INCB Yellow List 65th + Green List 36th (`354` unique entries -> `35` excluded -> `319` single PubChem CID -> `50` surviving under Option 2 `openfda.generic_name` mechanistic >= 1 AND clinical >= 1 cutoff: `17` Yellow, `33` Green) paired with `14` psychiatric co-medications (`64` compounds, `1,261` candidate pairs: `561` Yellow x Green + `700` INCB x psychiatric) - integration of 22/22 databases (249,554 integrated pipeline rows plus 27 TWOSIDES core-endpoint rows after recovering BindingDB via official REST), Evidence Tier definition, edge filtering, four-axis convergence scoring, a circularity-free ablation, and the pharmacological filtering that removes self-contradictory or experimentally unsupported candidates.
- **Stage 2 (Section 4)**: a mechanistic, clinical, pharmacogenomic and post-marketing deep dive into the **three selected core two-drug combinations** - `METHADONE + FLUOXETINE`, `FENTANYL + BUPRENORPHINE`, and the PK-sparing contrast `FENTANYL + LORAZEPAM`.
- **Section 5** bounds the evidence: consolidated limitations and the Tier 4 safety scope.

The eight-section layout of earlier revisions is retired. A manuscript containing `## 6.`, `## 7.` or `## 8.` headings fails the build.

Companion specifications (load both before drafting):
- `skill/report_schema.md`: the five-section skeleton, locked validation anchors, the **17 table placeholders** and what each injected table contains, figure placement, INCB metadata, bracket-numbered citations `[1]`-`[32]` with verified `PMID:` entries, and exclusion audit mapping.
- `skill/style_and_length_rules.md`: prose budget (103-113 sentences of at most 26 words, 2,870-3,070 words, which the injected captions and footnotes bring to a 3,350-3,550-word body; the build warns outside 3,300-3,600 words and the shipped PDF is 13-14 pages), paragraph rhythm rules (3 sentences / 68-88 words for core paragraphs; 2-3 sentences / 36-58 words permitted for section opening/closing paragraphs), Evidence Tier verb matrix, anti-exaggeration rules, and notation rules.

---

## 2. Top-Priority Rule: Zero Prompt Leakage and Zero Internal-Key Leakage (Gate A)
The generated manuscript must read purely as a finished peer-reviewed article. Any instruction artefact, drafting note, self-referential meta-text, internal data-structure key, or raw missing value causes immediate Gate A failure.

Prohibited output tokens (case-insensitive; never emit in prose, headings or anywhere else):

**2.1 Drafting / placeholder markers**
`TODO`, `TBD`, `placeholder`, `lorem ipsum`, `XXX`, `[insert...]`, `insert here`

**2.2 Meta-instruction echoes**
`name Table`, `name Figure`, `End with`, `word limit`, `word budget`, `section budget`, `<= N words`, `prompt:`

**2.3 Agent / file self-references**
`as an AI`, `I cannot`, `SKILL.md`, `solar_report_instructions.md`

**2.4 Internal JSON keys and file-structure references (never surface these in the manuscript)**
- `verified_facts` (and `verified_facts.json`, `verified_facts.portfolio`)
- `focus_pair_1`, `focus_pair_2`, or any `focus_pair_` key
- `comparator_3`, `comparator_4`, or any `comparator_` key
- `caveat_pk_pd_conflict`, `caveat_retired_antagonism_pick`, or any `caveat_` key
- Write these in natural prose instead: *the first core pair*, *the second core pair*, *the PK-sparing contrast*, *the filtered counterexample*, *the excluded rank-1 pair*, *the discarded antagonism candidate*.

**2.5 Raw missing values and encoding artefacts**
- The literal token `nan` must never appear. Source tables contain `nan` where INCB prints no CAS number or no IDS code; render these as `not listed` or an em-dash `-`.
- **No Korean or other non-Latin characters anywhere.** The manuscript is English only.
- No broken Markdown table delimiters. A delimiter row must be exactly `|---|---|...|` with one dash group per column; the sequence `||` (two adjacent pipes with nothing between them) must never appear. Empty cells are written as `-`, never as `||`.

---

## 3. Authorized Data Sources (Strict Fact-Locking)
Every quantitative value, rank, score, gene symbol, p-value, odds ratio, ROR, Omega statistic, INCB IDS code, Schedule, PDF page, PubChem CID, query date (`2026-12-14`), and PMID must originate exclusively from the supplied verified fact digest and the supplied source tables (`table1`-`table6`) plus the data provenance record.

Strict provenance constraints:
- Never invent, extrapolate, or memory-fill missing statistics, PMIDs, or database counts.
- Never alter decimal precision beyond the rounding rules in `skill/report_schema.md` Section 2.
- Preserve all negative results, declared overrides, unavailable-database notices, and filtered candidates verbatim in meaning and magnitude.
- Where the UniProt target set (10 targets) or any other list is only partially enumerated, the enumeration must be introduced with `e.g.,`.

---

## 4. Execution Workflow
1. **Load Inputs**: Read the verified fact digest, the source tables, and the provenance record. All six figures exist under `experiment/figures/`.
2. **Draft by Schema**: Write the manuscript following the exact **five-section** blueprint, the literal table templates, and the per-section word budgets in `skill/report_schema.md` and `skill/style_and_length_rules.md`.
3. **Place Table Placeholders and Embed Figures**:
   - Write the 17 placeholders of `skill/report_schema.md` Section 1.3, one per line, each in the section the manifest assigns it. The tables themselves are injected afterwards.
   - **Write no pipe table, no `**Table ...**` caption, no table footnote and no `|` character.** A hand-drawn table is a hard gate failure, and so is an un-substituted `<<TABLE_...>>` reaching the compiled manuscript.
   - Prose must never narrate the table's own structure (which columns it has, what the specification requires). State findings; let the table show the data.
   - **Every placeholder sits inline inside its own body section (Sections 2-5).** Placing one after `## References` is an absolute prohibition and a hard gate failure.
   - Embed all six figures as real Markdown image tags, each on its own line:
     `![Fig1: caption](experiment/figures/fig1_pipeline_coverage.png)` ... `![Fig6: caption](experiment/figures/fig6_faers_stress_evidence_tiers.png)`
     A textual mention of a figure does **not** satisfy the gate; the `![` image tag must be present for all six.
4. **Pre-Flight Self-Audit** (run every item before emitting the final answer):
   - [ ] **Line 1 is an H1 title** beginning with `# `. The first two characters of the whole reply are `#` and a space. A bare title line, a bold title, or a title preceded by any other text fails the build.
   - [ ] **Exactly five numbered H2 sections**, in this order and with these numbers: `## 1. Introduction`, `## 2. Multi-Database Integration and Screening Pipeline`, `## 3. Cohort-Wide Screening and Selection of Three Core Pairs`, `## 4. Deep-Dive Mechanistic and Clinical Validation of the Three Core Pairs`, `## 5. Limitations, Evidence Boundaries and Safety Scope`, preceded by `## Abstract` and closed by `## References`. No `## 6.`, `## 7.` or `## 8.` heading exists anywhere.
   - [ ] **Section 4 carries the four subsections** `### 4.1`, `### 4.2`, `### 4.3`, `### 4.4`, and Section 2 carries `### 2.1`, `### 2.2`, `### 2.3`.
   - [ ] **All six image tags present**: count the lines starting with `![` - exactly 6, namely `![Fig1:`, `![Fig2:`, `![Fig3:`, `![Fig4:`, `![Fig5:`, `![Fig6:`. Fig1 in Section 2, Fig2 in Section 3, Fig3 in 4.1, Fig4 in 4.2, Fig5 in 4.3, Fig6 in 4.4. Check `![Fig5:` explicitly.
   - [ ] **Exactly 17 placeholder lines**, all different, all inline in body sections, placed exactly as the manifest in 4.1 assigns them, none after `## References`. Zero pipe characters in the whole reply.
   - [ ] **No meta-commentary about the specification.** Never write sentences such as "the prose matches Table 4a", "rather than re-listing them", or any remark about columns that were dropped or about word or row budgets. The manuscript describes science, not its own drafting rules.
   - [ ] Zero tokens from Section 2 above (leakage, internal keys, `nan`, Hangul, `||`).
   - [ ] **Paragraph rhythm & length**: core analytical paragraphs are 3 sentences (68-88 words); each section's opening and closing paragraphs may be 2-3 sentences (36-58 words) for readability (Abstract: one paragraph, 8 sentences, 185-205 words). Your prose lands inside 2,870-3,070 words over 103-113 sentences, none longer than 26 words - the one exception being the Section 2.1 sentence enumerating the composition of the `14` psychiatric co-medications, which may run to 45 words; the injected captions and footnotes add about 480 more, giving a compiled body of 3,350-3,550 words.
   - [ ] **Bracket-numbered citations & PMIDs**: at least **15** inline bracketed numeric citations (`[1]`, `[2, 3]`) appear in the body prose matching the 32 `[1]`-`[32]` entries in `## References`, and at least **5** PubMed-verified `PMID: XXXXXXXX` entries from `clinical_literature` appear in the manuscript.
   - [ ] **No stale references to retired figure panels**: never cite a Fig1 DB-architecture panel (cite `Table 1a`), `Fig2 Panel C` (cite `Table 3d`), `Fig5 Panel B` (cite `Table 4a`) or `Fig5 Panel C` (cite `Table 6a`).
   - [ ] **Open Targets without self-contradiction**: Section 4.3 introduces Open Targets directly as a 63-gene panel-background consistency check (`46/57` network genes pre-declared; `0/10` nervous-system terms `p < 0.05`; `Table 4b`, `Fig5`) and anchors psychiatric disease linkage primarily to DailyMed, CTD and ClinicalTrials.gov (`42.0%` co-use exclusion, `262` suicidality exclusion).
   - [ ] **Section 4.3 carries the single-patient convergence bridge**: 2-3 sentences (50-70 words) directly after the paragraph that introduces Table 4d, reading one `CYP2B6\*6/\*6` homozygote who is also a `CYP2D6` reduced-function or phenoconverted metaboliser, in whom fluoxetine slows `(S)-methadone` clearance (the enantiomer with the stronger hERG block and longer QTc) while blocking the `CYP2D6`, `CYP2C19` and `CYP3A4` routes that clear both `(R)`- and `(S)-methadone`, so the two pharmacogenes are not independent at the patient level. Qualitative only: no QTc value, C/D ratio, `S_PK` score or cell count already printed by Table 4a or Table 4d, and no claim about event rates or patient numbers.
   - [ ] **Section 5 carries the excluded-class scope control**: one 80-100-word paragraph after `<<TABLE_6b>>` and before the closing safety-scope paragraph, stating that the omitted mood stabilisers and anticonvulsants (lithium, valproate, carbamazepine, lamotrigine) include CYP inducers that would move `S_PK` in the opposite direction from the inhibitors analysed here - lower substrate exposure, or increased formation of active metabolites - and that the network score admits `inhibition` edges only, so `induction` is excluded structurally as a declared control on the analysed scope (Table 6b). Direction is qualitative; no induction magnitude, fold-change or clearance value is invented.
   - [ ] **Section 4.3 connects ClinPGx phenoconversion to empirical patient cohorts**: the ClinPGx `IM/NM -> PM` phenoconversion paragraph links directly to the verified `CYP2B6*6/*6` methadone patient cohort measurements (`PMID: 17329992`, `PMID: 28723731`).
   - [ ] After injection the document carries 121 pipe rows and no table exceeds **10 columns** - both are guaranteed by `skill/report_tables.py` and are not your concern.
   - [ ] All locked anchor values, 5 INCB metadata keys (`IDS code`, `Schedule`, `PDF p.`, `CID`, `2026-12-14`), Stage-0 funnel counts (`354 -> 319 -> 50`), and the `rash` negative control (`3/3` estimable core pairs passing in the class-restricted universe, `4/4` all-reports) appear verbatim.
   - [ ] **Every data figure is an Arabic numeral**, in the Abstract and in the body, including at the start of a sentence: `354 unique INCB entries`, `319 single-CID entities`, `50 INCB substances`, `14 psychiatric co-medications`, `64 compounds`, `1,261 pairs`, `249,554 rows`, `34,623 -> 1,177`, `96.6%`, `42.0%`. Search your draft for `thirteen`, `fourteen`, `eighteen`, `twenty`, `twenty-four`, `forty`, `forty-six`, `forty-eight`, `fifty`, `sixty`, `sixty-four`, `hundred`, `thousand` and `point five` - each occurrence is a build failure. Words for 1-12 are allowed only where they are structural (*two-stage design*, *three core pairs*), never where they report data.
   - [ ] **The Abstract states the objective Stage-0 funnel (`354` unique INCB entries -> `319` single PubChem CID -> `50` surviving INCB substances: `17` Yellow, `33` Green) paired with `14` psychiatric co-medications, giving `64` compounds and `1,261` candidate pairs.** Stale `24 INCB`, `38 compounds`, `46 INCB`, `48 INCB`, `60 compounds`, `480 pairs` or `1,109 pairs` are factually wrong and fail the build.
   - [ ] **The Abstract's ablation sentence runs in the right direction**: of the `215` `S_base = 0` cross-MIE pairs, `0/215` enter the `S_indirect` Top-50 and `5/215` the Top-100, so cross-MIE convergence alone cannot reach the upper ranks, which PK inhibition and ClinPGx evidence drive. No double negative such as "zero baseline pairs did not enter the indirect top fifty".
   - [ ] **No pipe character anywhere**: write `abs(log2FC)` not `|log2FC|`, and `FLUOXETINE inhibits CYP2D6` not `FLUOXETINE -| CYP2D6`, in prose as well.
   - [ ] **The three named frames are present, once each, where `skill/report_schema.md` section 3.0 assigns them** (Frame A in 4.3 paragraph 2, Frame B in 4.1 paragraphs 1-2, Frame C in Section 5 paragraph 1), each inside its own prohibitions, and **no `2 x 2` PK-by-PD decomposition is claimed anywhere** - Table 3d's quadrant map is descriptive of the cohort and names no antagonistic, protective or PD-sparing quadrant.
   - [ ] **The two residual errata of version 4 are absent**: the INCB sources are the `Yellow List` and the `Green List` (the word `Ladder` appears nowhere), and every metaboliser phenotype is upper case (`IM/NM`, `PM`, `UM`, `IM/NM -> PM`, `UM -> IM`) and none of the Table 4a matrix accounting (`6 unique pharmacogenes`, `216 allele-annotation rows`, `9 of 56 cells`) is written by you - it belongs to that table's injected footnote. Every converting cell of Table 4a is a `METHADONE` row, so no sentence claims that fentanyl's `CYP3A4` converts under midazolam; Table 6b declares **six** limitation classes, not four; and no `Supplementary Table S*` is cited, because none ships.
   - [ ] **The three residual errata of version 5 are absent**: no drafting instruction appears as text (Section 4.3 names the enriched disorders and never says how many of them it is allowed to name; the word `illustrative` appears nowhere), the database is written `CTD` and never `CDT`, and the Noren stratum size is written `n11_tot` and never `n111_tot`.
   - [ ] **The four residual errata of version 6 are absent**: (a) the Abstract names `S_TX` as the **transcriptomic** axis, never a toxicity axis; (b) no sentence says the score weights pharmacokinetic amplification most heavily - the largest weight is `0.30` on `S_PD_AOP`; (c) Section 2.1 holds `<<TABLE_1a>>`-`<<TABLE_1c>>` only and states nothing about CTD filtering, the GEO cuts or `GDS5047`, all of which belong to 2.2 with Tables 2a and 2b; (d) no sentence contains `merged row` or any other parenthetical about how a row or a table came to exist.
   - [ ] **`S_base` is written as a `0-6 integer scale`**; the upper bound printed by versions 1-6 was one too low, and any scale ending at 5 now fails the build.
   - [ ] Potency is written `pChEMBL = X`, never `p = X`. LINCS `0.000` is described as `null/zero`, never `negative`.
   - [ ] The four declared limitations (`BindingDB` REST recovery boundary, LINCS non-neural coverage, Open Targets top-1,500 truncation & panel background, FAERS channelling) are **interpreted only in Section 5** - named once where their result appears, never re-argued in Sections 2-4.

### 4.1 Output Manifest (count these in your draft before answering)
Exactly 17 table **placeholders**, one per table, each written once, on a line of its own:

| Placeholder | Table | Section | Data rows | Columns |
|---|---|---|---:|---:|
| `<<TABLE_1a>>` | Database provenance by functional group (22 DBs) | 2.1 | 6 | 5 |
| `<<TABLE_1b>>` | Verified INCB registry (substances analysed) | 2.1 | 7 | 6 |
| `<<TABLE_1c>>` | Exclusion and trap audit | 2.1 | 4 | 5 |
| `<<TABLE_2a>>` | Edge definition, evidence tier and portfolio use | 2.2 | 5 | 4 |
| `<<TABLE_2b>>` | Filtering and ortholog bridge | 2.2 | 3 | 5 |
| `<<TABLE_3a>>` | Cohort screening outcome and the three core pairs | 3 | 6 | 9 |
| `<<TABLE_3b>>` | Ablation key metrics and TWOSIDES cohort benchmark | 3 | 5 | 2 |
| `<<TABLE_3c>>` | Weight sensitivity (leave-one-axis-out) | 3 | 4 | 6 |
| `<<TABLE_3d>>` | `S_PK` by `S_PD_AOP` quadrant map | 3 | 2 | 3 |
| `<<TABLE_3e>>` | Quantitative mitigation matrix across 14 psychiatric partners of METHADONE | 4.1 | 14 | 9 |
| `<<TABLE_4a>>` | ClinPGx phenoconversion | 4.3 | 3 | 6 |
| `<<TABLE_4b>>` | Open Targets 63-gene panel check | 4.3 | 4 | 5 |
| `<<TABLE_4c>>` | ClinicalTrials.gov audit | 4.3 | 1 | 4 |
| `<<TABLE_4d>>` | CYP2B6 genotype by methadone co-medication stratification (with metabolites and population frequencies) | 4.3 | 5 | 5 |
| `<<TABLE_5a>>` | FAERS primary metrics (with the supplementary QT row) | 4.4 | 7 | 9 |
| `<<TABLE_6a>>` | GTEx liver, CNS and Heart_Left_Ventricle compartmentalisation | 4.4 | 5 | 8 |
| `<<TABLE_6b>>` | Declared limitations & Independent Action / SIDER 4.1 boundary | 5 | 6 | 3 |

Total after injection: 87 data rows + 34 header/delimiter lines = **121 pipe rows**. The build is rejected below 105 or above 125.

**The evidence-tier ladder has no table of its own**: it is Table 2a's fourth column plus a Tier-1 row. **Table 4d is new**, in Section 4.3 after Table 4c, and crosses the `CYP2B6` genotype of the methadone patient with the SSRI co-medication.

**Each placeholder appears exactly once in the whole document**, in the section this manifest assigns it, directly under the paragraph that first discusses its table. Printing `<<TABLE_2a>>` a second time in Section 3 breaks both the table count and the row budget.

**The reply contains the manuscript and nothing else.** Run the Pre-Flight Self-Audit silently; never append a self-audit, checklist, compliance note or summary of the rules after the reference list.

**You write no table, no table caption and no table footnote, and no pipe character `|` anywhere.** Captions, pipe tables and footnotes are injected from `skill/report_tables.py` after you answer, which is why column counts, delimiter widths and cell alignment can no longer fail. Your job is the prose around them: state the finding and cite the table by name (`(Table 3a)`). Never describe a table's columns, never say a table is inserted or generated, and never write the word `placeholder`.

**Placement is part of the manifest.** There is no appendix, no 'Tables' section and no 'Figures' section. The document ends with the numbered References list; nothing whatsoever follows it.

Exactly 6 image lines, one per figure: **Fig1 in Section 2.1, Fig2 in Section 3, Fig3 in Section 4.1, Fig4 in Section 4.2, Fig5 in Section 4.3, Fig6 in Section 4.4.** Place each image line after the first paragraph of its (sub)section - **never directly under the heading**, and never before any prose of that section. The same holds for placeholders: no section opens on `<<TABLE_...>>`, and Sections 2.2 and 5 in particular each carry 1-2 sentences of introduction before their first table.

Each figure line begins with `![` and ends with `.png)`. A bold caption paragraph (`**Fig5: ...**`) is not a figure and fails the build. Before answering, count the lines in your draft that begin with `![`. The count must be exactly 6. Citing a figure in text (`(Fig5, Table 4a)`) does **not** satisfy this - Fig5 is the one most often cited but never embedded, so verify it specifically.

5. **Run Automated QA and PDF Build**:
   ```powershell
   python skill/validate_and_build.py --input report/final_report.md --facts experiment/verified_facts.json --output report/final_report.pdf --docx report/final_report.docx
   ```
   `--docx` writes the Word submission from the same markdown, with A4 paper, 20 mm margins and
   the same proportional column widths the PDF uses, so the nine-column Tables 3a and 5a do not
   collapse to a uniform 15.5 mm under Word's autofit.

   The manuscript prose is generated by one direct call to the Upstage chat-completions
   endpoint (`https://api.upstage.ai/v1/chat/completions`, model `solar-pro4`), with the key
   read from `UPSTAGE_API_KEY` and never written to a log or a receipt. `solar_generation_receipt.json` records
   `model_source: "response_model"`, meaning the model string is the `model` field of the
   provider's own response object (for example `solar-pro4-260806`), alongside that response's
   `id` - not an echo of the requested argument.

   Publish the chosen run and its receipt with:
   ```powershell
   python skill/run_solar_report.py --ship <run-id>
   ```
   which writes `report/final_report.md` and `report/solar_frozen_prompt.md` with LF endings and
   rewrites `report/solar_generation_receipt.json` so `markdown_sha256` and `prompt_sha256` are taken from the
   bytes on disk and reproduce under `Get-FileHash -Algorithm SHA256`.
6. **Verify Pass Criteria**: exit code `0`, `RESULT: PASSED`, zero errors across all gates, body inside 2,900-5,200 words (3,300-5,100 recommended) and PDF length **at most 20 pages** (13-15 recommended; version 18 ships 13-15). If any gate fails, compress tables and tighten prose and re-run; never pad text to reach a page count.

---

## 5. Mandatory Honesty and Scientific Integrity Checklist
- **LINCS Concordance**: Report `0.000` AOP x LINCS concordance across all three core pairs as a **null/zero** result (never `negative`), and note the non-neural cancer cell-line coverage limit (`VCAP`, `CONSENSUS`, `A549`, `MCF7`). Never claim positive transcriptomic concordance. State this once, in Section 4.2.
- **Ablation and Indirect Discovery**: Report `Spearman(S_base, S_indirect) = 0.5861` (`Spearman(S_conv, S_indirect) = 0.9936`) and the negative indirect-discovery result: `0/215` (`0.0%`) of `S_base = 0` Cross-MIE pairs enter the `S_indirect` Top-50 and only `5/215` (`2.3%`) enter Top-100 (best: `ZOLPIDEM + DULOXETINE`, `S_indirect = 38.883`), showing PK and ClinPGx drive the upper ranks.
- **GEO sensitivity, stated without self-contradiction**: global rank stability (`Spearman = 0.9378`) and local Top-50 instability (`Jaccard = 0.6129`, `1,071` pairs shifting more than 10 ranks) are two different statements and must be contrasted explicitly, never merged into a single claim of full robustness.
- **GEO dataset provenance**: `GDS1608` and `GDS2815` are the rodent Tier-3 DEG datasets; `GDS5047` is a **human** GEO dataset and must never be presented as a rodent Tier-3 source.
- **Selection transparency (Stage 1)**: the data-driven rank-1 pair `MDMA + FLUOXETINE` (`S_conv = 66.246`, `S_base = 5`) is excluded for a PK-PD self-contradiction (SERT blockade counteracting SERT-dependent neurotoxicity, `0` shared pharmacogenes, `0` FAERS co-reports); `PHENTERMINE + FLUVOXAMINE` (rank `512/1,261`, `S_conv = 16.671`) is the experimental-filtering counterexample (CTD `3 -> 0`); `MIDAZOLAM + RISPERIDONE` (rank `434/1,261`, `S_conv = 18.514`) is discarded on a non-neural LINCS concordance of `-0.1667` in `A549`/`VCAP`, leaving no validated antagonism comparator. All three are reported, not deleted.
- **FAERS Interpretation**: FAERS is **not** an input to any Stage-1 axis, so Section 4.4 is a post-hoc check on pairs that were ranked without it - say so in one clause. Highlight that all **`3/3` estimable core pairs** pass the `rash` negative control (`Omega025 <= 0`) in the class-restricted universe (`-2.788`, `-2.577`, `-1.825`) and all `4/4` rows pass in the all-reports universe (`-2.836`, `-0.983`, `-0.696`, `-10.495`), with `14/16` rows invariant-checked and `cell_partition_delta = 0`; the filtered counterexample `PHENTERMINE + FLUVOXAMINE` has `0` co-exposed reports and **no estimable Omega** in the class-restricted universe, which is reported as not estimable, never as a pass. The licensed comparison is class-restricted: `FENTANYL + BUPRENORPHINE` (`ROR = 1.379`, `95% CI 0.966-1.969`, `Omega = -0.079`, `Omega025 = -0.679`, `n111 = 31` vs `E111 = 32.78`, no super-additivity) against PK-sparing `FENTANYL + LORAZEPAM` (`ROR = 0.795`, `Omega = -0.888`, `Omega025 = -1.477`, `n111 = 32` vs `E111 = 59.63`). Explain the all-reports `FENTANYL + BUPRENORPHINE` divergence (`ROR = 14.346` vs `Omega025 = -1.172`) by single-drug baseline rates and channelling, and report `METHADONE + FLUOXETINE` serotonin syndrome as too sparse to evaluate in the restricted class (`n111 = 1`, `Omega025 = -4.033`), never as a negative finding.
- **ClinPGx direction accuracy**: `ABCB1` is an **efflux transporter, not a metabolising enzyme**; the measured direction is `METHADONE -| ABCB1 -> FLUOXETINE` (`pChEMBL = 5.1`). The phenoconversion matrix covers `12` cells over four drug x gene groups (`METHADONE` x `CYP2D6`, `CYP2C19`, `CYP3A4`; `FENTANYL` x `CYP3A4`). Never assert an `ABCB1` phenoconversion, and never assert a phenoconversion that Table 4a does not show.
- **Two-compartment claim boundary**: the hepatic CYP edges and the CNS-enriched `ABCB1` efflux edge may be presented as interference in two different compartments (`skill/report_schema.md` section 3.0, Frame B), but GTEx v8 measures tissue mRNA abundance, not transport flux - so no blood-brain-barrier permeability claim, no brain-concentration or CNS-exposure magnitude, and no assertion that the two compartments multiply or cascade quantitatively.
- **Frame limits**: the three failure modes of automated interaction mining were each observed once in this cohort and are offered as an audit checklist, never as validated, general or exhaustive findings. The trial-exclusion gap and the phenoconversion matrix are two coinciding blind spots, with no claim about patient numbers or event rates. No `2 x 2` PK-by-PD decomposition may be claimed: no PD-sparing comparator survived, so two of its four cells are empty.
- **PK-sparing contrast**: `FENTANYL + LORAZEPAM` (`S_PK = 0.0`, lorazepam `0` Tier-2 edges) isolates the pharmacokinetic contribution; its receptor-level opioid plus benzodiazepine respiratory-depression liability remains intact and it is never presented as a safe clinical alternative.
- **Declared data boundaries, consolidated once**: `BindingDB` legacy SOAP 404 recovered via official REST (`22/22` databases usable including `TWOSIDES`, `78,738` target-level rows across 10 UniProt targets, compound-level scoring anchored to ChEMBL + PubChem BioAssay), LINCS non-neural/non-cardiac coverage, Open Targets 63-gene panel check / top-1,500 truncation and FAERS spontaneous-reporting/channelling bias are named where their result appears and interpreted only in Section 5.
- **Safety Scope**: Frame all network convergence findings strictly as Tier 4 computational hypotheses for adverse-event prevention - never clinical prescribing advice or validated antidotes.
