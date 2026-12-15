# Style, Evidence-Tier, and Length Rules (`report/final_report.md`)

## 1. Page-Count and Word-Budget Targets
Compiled PDF length: **13-15 A4 pages** is the shipped length and **at most 20 A4 pages** is the hard requirement. Recommended band 13-15; **21 pages or more is a build failure**, and so is 9 or fewer. The compiled body is gated at 2,900-5,200 words, recommended 3,300-5,100 (the recommended ceiling never exceeds the hard ceiling).

Target compiled body count (excluding `## References`, Markdown table rows, and image tags): **3,350-3,550 words** (nominal target **3,450**). Hard gate: 2,900-5,200, warning band 3,300-5,100, and the PDF must be at most 20 A4 pages.

**You write prose only.** The 17 tables, their bold captions and their footnotes are injected after drafting from `skill/report_tables.py`, and they add about **480 words** to the body the gate counts. So **your prose must land inside 2,870-3,070 words**, which compiles to a body of **3,350-3,550 words**; the build warns outside 3,300-3,600 words and ships at **<= 14 A4 pages**, so keep prose crisp and non-repetitive.

**Count sentences, not words.** The body is **103-113 sentences** and **no sentence exceeds 26 words** - the single exception being the Section 2.1 sentence that enumerates the composition of the `14` psychiatric co-medications, which may run to 45 words because it is a list; that is the same budget expressed in the one unit you can check reliably.

**The page count is the shipped constraint; the word count is the one you can control.** At this layout (10 pt body, 20 mm margins) a 3,450-word body compiles to about 13 pages and each further 250 words costs a page, so the 20-page limit is not what binds a sensible draft - padding is.

**Do not pad.** If the draft lands below 2,870 prose words, add substantive interpretation of a locked result that is currently stated without explanation - never filler, never restated numbers, never a recitation of table rows. If it lands above 3,070, cut redundancy first.

**Aim for about 2,650 prose words.** Drafts drift long because prose re-reads the tables. The single most effective cut: delete any sentence whose content is already a row of a table placed in the same section, and delete every remark about the document's own construction. Count your words before answering. Never stop a section mid-argument to meet the count - cut whole redundant sentences instead.

The per-section ceilings below count **your prose only**; the injected captions and footnotes are not yours to count.

| Section | Target prose words | Hard ceiling | Embedded assets (injected) |
|---|---:|---:|---|
| Title and Abstract | 195 | 205 | - |
| 1. Introduction | 240 | 250 | - |
| 2. Multi-Database Integration and Screening Pipeline | 490 | 510 | Fig1, `<<TABLE_1a>>`-`<<TABLE_1c>>`, `<<TABLE_2a>>`, `<<TABLE_2b>>` |
| 3. Cohort-Wide Screening and Selection of Three Core Pairs | 500 | 520 | Fig2, `<<TABLE_3a>>`-`<<TABLE_3d>>` |
| 4. Deep-Dive Mechanistic and Clinical Validation | 820 | 850 | Fig3-Fig6, `<<TABLE_3e>>`, `<<TABLE_4a>>`-`<<TABLE_4d>>`, `<<TABLE_5a>>`, `<<TABLE_6a>>` |
| 5. Limitations, Evidence Boundaries and Safety Scope | 250 | 260 | `<<TABLE_6b>>` |
| **Prose total (excl. References, injected captions and footnotes)** | **2,495** | **2,595** | **6 figures, 17 tables** |
| Injected captions and footnotes | ~480 | - | 17 captions, 12 footnotes |
| **Body total as the gate counts it** | **~3,350** | **3,450** | gate 3,300-3,600, hard 2,900-4,600 |
| References | - | excluded | the 32 canonical bracket-numbered entries (`[1]`-`[32]`, with verified `PMID:` on clinical studies and full DOI/URL) |

Section 4 is the analytical centre of the report and carries roughly one third of the body: it is the only section whose paragraphs may not be thinned to buy room elsewhere.

### 1.1 Paragraph structure (the binding limit - count paragraphs, sentences and words)
Word counts drift by more than 1,000 words between drafts; paragraph counts do not. Build the body from exactly these paragraphs, each with exactly the stated number of sentences, and the word count lands in the band automatically.

| Section | Paragraphs x sentences | Sentences | Prose words | What each paragraph covers |
|---|---|---:|---:|---|
| Abstract | 1 x 8 | 8 | 185-205 | one paragraph, the eight claims in the blueprint order |
| 1. Introduction | 3 x 3 | 9 | 210-250 | polypharmacy burden; failure of direct-overlap screening; the two-stage design |
| 2.1 Registry and integration | 2 x 2-5 | 7-9 | 150-200 | **objective Stage-0 funnel (`354` unique -> `319` single CID -> `50` INCB: `17` Yellow, `33` Green)** + `14` psych = `64` compounds, `1,261` pairs (`561` Y x G + `700` INCB x psych), query date `2026-12-14`, registry metadata; `22/22` databases (`BindingDB` REST recovery, `TWOSIDES` post-hoc cross-check, `249,554` integrated pipeline rows), the `35` Stage-0 exclusions and `6` audited rule items |
| 2.2 Tiers and filtering | 2 x 3-4 | 6-7 | 120-160 | Tier 1-4 definitions; CTD filtering, GEO primary vs sensitivity cut, `GDS5047` as human |
| 2.3 Scoring and ablation design | 2 x 3-4 | 6-7 | 120-160 | the two scales and `S_conv`; `S_indirect` weight redistribution, validation layers, pre-declared governance |
| 3. Cohort-wide screening | 7 x 2-3 | 19-22 | 420-500 | baseline cost (opening 2-3 sentences); ablation result; robustness to the GEO cut and to the axis weights; **the FAERS leakage ablation and the target-degree control (paragraph 3b, 3 sentences)**; the two-axis quadrant landscape (`Table 3d`); the three filtered candidates; the three selected pairs (closing 2-3 sentences) |
| 4.1 `METHADONE + FLUOXETINE` | 4 x 2-3 | 11-13 | 250-300 | triple CYP inhibition + clinical CYP/QT PMIDs `[23, 24]`; `ABCB1` efflux distinguished from phenoconversion; PD and network convergence; the `METHADONE + ESCITALOPRAM` low-burden contrast |
| 4.2 `FENTANYL + BUPRENORPHINE` and the `MIDAZOLAM`/`LORAZEPAM` PK contrast | 3 x 2-3 | 8-9 | 180-220 | cross-MIE plus CYP3A4 amplification + clinical hypoxemia/overdose PMIDs `[25, 26]`; the PK-sparing UGT2B15/cimetidine-spared substitution `[27, 28]`; the intact receptor liability and null LINCS |
| 4.3 Psychiatric linkage, trials, phenoconversion | 3 x 2-4 | 9-11 | 190-230 | Open Targets 63-gene panel-background consistency check (`0/10`, `Table 4b`, `Fig5`) pivoted to DailyMed/CTD/ClinicalTrials.gov (`42.0%` co-use, `262` suicidality); ClinPGx phenoconversion (`Table 4a`) directly connected to empirical `CYP2B6*6/*6` patient cohort QTc and C/D measurements `[29, 30]` |
| 4.4 FAERS and GTEx | 2 x 3 | 6 | 120-155 | negative control plus the class-restricted contrast (`Fig6`, `Table 5a`); GTEx compartmentalisation and its exceptions (`Table 6a`) |
| 5. Limitations and scope | 2 x 2-3 | 5-6 | 160-240 | the three failure modes as an audit checklist; the safety scope (closing 2-3 sentences; Table 6b carries the limitation enumeration) |
| **Paragraph subtotal** | **31 paragraphs** | **105-113** | **2,305-2,580** | - |
| 17 injected table captions | - | - | ~115 | you do not write these |
| 12 injected table footnotes | - | - | ~365 | you do not write these either |
| **Body total as the gate counts it** | - | - | **~3,350-3,550** | target band 3,350-3,550, warning band 3,300-3,600, hard 2,900-4,600 |

**The word budget, written out as an arithmetic you can check.** The gate counts every prose word outside pipe-table rows, image lines and the reference list - which includes the injected captions and footnotes, even though you do not write them. So:

```
  1 abstract paragraph           185-205 words
+ 30 body paragraphs @ 80-96     2,685-2,865
= your prose                     2,870-3,070   (103-113 sentences, <= 26 words each)
+ 17 injected captions           ~115
+ 12 injected footnotes          ~365
= body total the gate counts     3,350-3,550   (gate 3,300-3,600, hard 2,900-4,600)
                                 and 13-14 compiled pages (20 is the hard limit)
```
The footnotes are injected, not written: Tables 1a, 1b, 3a, 3c, 3d, 4a, 4b, 5a and 6a carry one each; Tables 1c, 2a, 2b, 3a, 3b, 4c, 4d and 6b carry none. You write no footnote at all, and no sentence of yours may repeat what a footnote already states.

**Per-paragraph word window and rhythm variation (avoid uniform walls of text).** Counting words across a whole manuscript is unreliable; checking each paragraph as you write it is not. To keep visual breathing room and readable prose rhythm:

- the Abstract paragraph is **200-230 words** (8 sentences);
- **core analytical body paragraphs are 3-4 sentences (75-100 words)**, with each sentence roughly 20-25 words;
- **rhythm exception (permitted for whitespace and readability):** the **opening (introductory) paragraph** and **closing (concluding) paragraph** of each numbered section or subsection may be written concisely at **2-3 sentences (40-65 words)** rather than forced into a rigid 4-sentence / 80-100-word block;
- **do not pad** a crisp 2-3 sentence opening or closing paragraph just to reach 72 words, and do not inflate a core analytical paragraph past 95 words:

```
WRONG (uniform wall of text padding a closing takeaway to 95 words):
The three surviving combinations are therefore carried forward into Stage 2 for additional analysis across all remaining validation layers, where each pair is examined in full detail across mechanistic, pharmacogenomic, expression and pharmacovigilance perspectives, ensuring that every axis is independently cross-checked against public clinical and post-marketing datasets before any computational hypothesis is bounded in the final limitations section.

RIGHT (crisp 2-sentence closing paragraph, ~52 words, clean breathing room):
Stage 2 carries three combinations forward: METHADONE + FLUOXETINE (rank 3/1,261, S_conv 60.178) as the high-risk psychiatric co-medication, FENTANYL + BUPRENORPHINE (rank 127/1,261, 32.199) as the direction-agnostic cross-MIE receptor-convergence case, and FENTANYL + LORAZEPAM (rank 1,033/1,261, 4.598) as the pre-declared PK-sparing contrast (Table 3a). Each surviving pair is dissected mechanistically and clinically in Section 4.
```

- **Injected captions and footnotes count toward the body total, so the margin they occupy is already subtracted from your ceilings.** Write no caption and no footnote yourself.

Per-section prose ceilings, injected captions and footnotes excluded: Abstract 205, Introduction 250, Section 2 (all three subsections together) 510, Section 3 520, Section 4 850, Section 5 260. A paragraph of 130-150 words is the most common cause of an over-length failure, and five short 15-word sentences the most common cause of an under-length one.

**Calibration - this 4-sentence paragraph is 93 words, which is now 1 word over the ceiling; it is kept as the density example, and the fix is to tighten each sentence to 19-23 words rather than to drop a figure:**

> Direct target overlap discards most of the resolution available in this cohort, because `S_base` counts only shared pharmacodynamic targets and cannot separate pairs whose mechanisms converge downstream of the receptor. Of the 1,261 candidate pairs, 601 are tied at zero by that baseline, leaving more than half of all pairs unordered and unavailable for prioritisation. A total of 32 of the 50 highest-scoring pairs under the four-axis convergence score fall outside the baseline Top-50 entirely, at a median rank gain of 37.0 positions. That displacement is a substantive change in which pairs would reach experimental follow-up, not a marginal reordering.

Note how every data figure in that paragraph is an Arabic numeral, including the one that opens a sentence: `32 of the 50`, never `Thirty-two of the 50`. See section 2.2.

Count the words of each paragraph you finish against that example. After the body is complete, count the paragraphs per section against the table above; that check is faster and far more reliable than counting the whole manuscript.

Undershooting is as much a failure as overshooting: a body under 3,300 words means the results were listed but not interpreted. If the finished body exceeds 3,550 words, cut one sentence from each paragraph of Section 2, then from Section 3 paragraphs 1, 2 and 5 - in that order - until it fits; Section 3 paragraph 3b and Section 4.3 paragraph 1 are never the place to cut, because both carry audits that qualify the Stage-1 selection; if it falls below 3,300, expand the paragraphs of Sections 3 and 4 with interpretation of a locked result that is currently stated without explanation.

---

## 2. High-Density Academic Prose Rules
1. **Claim -> decisive figure -> table/figure pointer**: lead each paragraph with the analytical takeaway, cite only the decisive locked metric(s), and defer full breakdowns to the corresponding table or figure. Never recite whole table rows in prose.
2. **Zero redundancy**: state each locked number once in its primary section and reference it concisely elsewhere without repeating the full statistical tuple. In particular, the four declared limitations are interpreted only in Section 5.
3. **Narrative arc**: Sections 2-3 are a funnel (integration -> filtering -> selection of three pairs) and Section 4 is a dissection of those three pairs. Every paragraph of Section 3 must advance the selection logic, and every paragraph of Section 4 must be about one of the three core pairs or a validation layer applied to them.
4. **Compact table packaging**: you place the 17 placeholders of `skill/report_schema.md` Section 1.3 and write no table. The injected tables are inline in their body sections, none appears after `## References`, none exceeds 10 columns, and the document total is 121 pipe rows.
5. **Concise figure captions**: each figure on its own line as a single Markdown image whose alt-text starts `Fig1:` through `Fig6:`. No separate duplicate caption paragraph.
6. **Typography and notation**:
   - Gene symbols uppercase (`CYP3A4`, `KCNH2`, `OPRK1`, `SLC6A4`, `ABCB1`); drug pairs uppercase and matching the locked anchors (`METHADONE + FLUOXETINE`, `FENTANYL + BUPRENORPHINE`, `FENTANYL + LORAZEPAM`, `FENTANYL + MIDAZOLAM`, `PHENTERMINE + FLUVOXAMINE`).
   - Plain ASCII/UTF-8 math (`abs(log2FC) >= 1.0`, `Omega025 <= 0`, `S_conv`, `S_indirect`). No Hangul and no other non-Latin script anywhere.
   - Multiplication is a spaced asterisk: `S_conv = 0.25 * S_PK + 0.30 * S_PD_AOP + 0.20 * S_TX + 0.25 * S_ClinPGx`, `EA + EB - EA * EB`. An asterisk glued to its operands (`0.25*S_PK`, `EA*EB`) opens Markdown italics, so the operator vanishes from the PDF and the DOCX; it is a build failure.
   - The manuscript never refers to its own drafting: no sentence or parenthetical says what the report, the paragraph or the section must state, where a value is stated, or how a word is spelled, and no line opens with a label such as `Side:` or `Note:`.
   - Inhibition edges are written `INHIBITOR inhibits ENZYME` and raised exposures `INHIBITOR -> SUBSTRATE`: because the tables are injected, your draft contains no pipe character at all, so neither `-|` nor `|log2FC|` may be written. Use `abs(log2FC)`.
   - Every data figure is an Arabic numeral, including at the start of a sentence (section 2.2).

### 2.1 Mandatory notation rules (hard-gated)
1. **Potency**: a ChEMBL-derived potency value is always written **`pChEMBL = X`** (e.g., `MIDAZOLAM inhibits CYP3A4, pChEMBL = 7.3`). The bare form `p = 7.3` is forbidden - it reads as a probability and is a gate failure. This applies in prose, table cells and footnotes.
2. **Statistical p-values keep their own notation**: a Fisher or BH-FDR p-value is written `p = 3.77e-30` or `FDR = 0.00737`; that is correct and must not be changed to `pChEMBL`. The ban is only on writing a *potency* as `p = 7.3`.
3. **LINCS `0.000`**: always described as a **null/zero** concordance (`0.000`, "no measurable concordance", "a null result"). Never `negative`, never `anti-correlated`, never `discordant`. A negative LINCS value exists only for the discarded `MIDAZOLAM + RISPERIDONE` candidate (`-0.1667`), and only that value may be called negative.
4. **Phenoconversion vs transport**: a metabolic-enzyme inhibition edge (`CYP2D6`, `CYP2C19`, `CYP3A4`) may be linked to a phenoconversion call; the efflux edge `METHADONE -| ABCB1 -> FLUOXETINE` may not. `ABCB1` affects distribution, and the two mechanisms are two separate edges that are never merged into one.
5. **Scales**: `S_base` is an integer direct-overlap count on a **0-6** scale - the observed range of this 1,261-pair cohort is `0` to `6`, and the upper bound printed by versions 1-6 was one too low; `S_conv`, `S_indirect` and all four axis terms are **min-max normalized to 0-100** within the 1,261-pair cohort. Never compare an `S_base` value numerically against a normalized score, and always mark normalized values as relative to this cohort.
6. **Partial enumerations**: when listing a subset of a larger set (the 10 UniProt targets, the 6 pharmacogenes, the 51 PD genes, the 50 INCB substances), introduce it with **`e.g.,`**.
7. **p-values and FDR** keep source precision and scientific notation (`4.11e-17`, `0.00737`); odds ratios keep three decimals.

### 2.2 Arabic numerals for every data figure (hard-gated)
**Every number that reports a measurement, a count, a rank, a percentage or a date is written in Arabic numerals, in prose and in the Abstract exactly as in a table.** Spelled-out English numerals made version 3 of this manuscript unreadable as data (`forty-eight INCB-scheduled substances`, `four hundred eighty candidate pairs`, `ninety-four point five eight percent`, `one hundred forty-six thousand nine hundred sixty-two rows`) and one of them was also factually wrong. The gate rejects the following, case-insensitively, anywhere in the body:

| Forbidden | Required |
|---|---|
| `fifty INCB` / `forty-six INCB` / `48 INCB` | `50 INCB` |
| `fifty`, `twenty-one`, `fourteen`, `sixty-four` | `50`, `21`, `14`, `64` |
| `one thousand two hundred sixty-one`, `two hundred forty-nine thousand ...` | `1,261`, `249,554` |
| `thirty-four thousand five hundred ninety-six`, `one thousand one hundred sixty-eight` | `34,596`, `1,168` |
| `ninety-six point six percent`, `forty-two point zero percent` | `96.6%`, `42.0%` |
| `zero-to-five scale`, `zero-to-one-hundred scale` | `0-6 scale`, `0-100 scale` |
| `seven hundred twenty-six of one thousand two hundred sixty-one` | `726 of 1,261` |

Specifically banned tokens: any numeral word from `thirteen` upward (`thirteen`-`nineteen`, `twenty`-`ninety` and their hyphenated compounds), the magnitude words `hundred`, `thousand`, `million`, a spelled decimal (`point six two`) and a spelled range (`zero-to-one-hundred`).

**This includes a number that opens a sentence.** `Fifty INCB substances survived` is a build failure; write `50 INCB substances survived`, or recast the sentence so the numeral is not first (`The Stage-0 cutoff retained 46 INCB substances`). Recasting reads better and is preferred, but the numeral always wins over the spelling.

Still legal, because they carry structural rather than data meaning: `one`-`twelve` as words in phrases such as *two-stage design*, *the three core pairs*, *four convergence axes*, *Tiers 1-4* (written with numerals), *one sentence per limitation*. When the same small number reports data, use the numeral: `15 Yellow List substances`, not `fifteen`.

### 2.2a Two residual-errata notations (hard-gated)
| Forbidden anywhere in the document | Required | Why |
|---|---|---|
| `Yellow-Ladder`, `Green-Ladder`, any use of `Ladder` | `Yellow List` (65th edition), `Green List` (36th edition); the tracks are `Yellow List x Green List` and `INCB x psychiatric` | the INCB publications are Lists; `Ladder` is not an INCB term and misnames the source |
| `im/nm`, `pm`, `um` as metaboliser phenotypes; `shifting an im/nm to pm and um to im` | `IM/NM`, `PM`, `UM`; `IM/NM -> PM` and `UM -> IM` | lower case collides with the time-of-day `pm` and the micro- prefix `um`, and the phenotype codes are upper case by convention |

The matrix accounting of Table 4a (`6 unique pharmacogenes`, `216 allele-annotation rows`, `9 of 56 cells`) is carried by its injected footnote, so you write none of the three; the paragraph above the table states the mechanism, not the counts. The converting cells are all `METHADONE` rows under `FLUOXETINE`, so never write that fentanyl's `CYP3A4` converts under midazolam.

### 2.3 No pipe character anywhere in the draft (hard-gated)
Because the tables are injected, a `|` in your reply can only come from a table you drew by hand or from the notation `|log2FC|`, and both are rejected. A raw `|` inside a Markdown cell silently removes a column. In version 3 this broke the header alignment of Tables 2a, 2b and 4a and deleted Table 4a's entire `Phenotype shift` column, so the central phenoconversion claim had no visible evidence. Escaping it as `\|` does not survive regeneration. Therefore, **inside a pipe table cell only**:

| Notation | In prose | In a table cell |
|---|---|---|
| absolute log fold change | `\|log2FC\| >= 1.0` | `abs(log2FC) >= 1.0` |
| inhibition edge | `FLUOXETINE -\| CYP2D6 -> METHADONE` | `FLUOXETINE inhibits CYP2D6` |

So Table 2b reads `GEO primary cut (abs(log2FC) >= 1.0, -log10 p > 1.3)` and Table 4a reads `FLUOXETINE inhibits CYP2D6 (pChEMBL = 6.2)`. The prose form `-\|` is unchanged and remains the required notation outside tables. Every data row must end with exactly as many cells as its header row; an empty cell is `-`.

### 2.4 Abstract: pinned facts and pinned logic (hard-gated)
The Abstract is the one paragraph a reader cannot cross-check against a table, so two statements in it are fixed.

1. **The cohort sentence** states, in numerals: an objective Stage-0 screen of `354` unique INCB entries (`178` Yellow List 65th edition, `176` Green List 36th edition) -> `319` single PubChem CIDs -> `50` surviving INCB substances (`17` Yellow, `33` Green) paired with `14` psychiatric co-medications, giving a `64`-compound pool and `1,261` candidate pairs (`561` Yellow x Green + `700` INCB x psychiatric). Stale `24 INCB`, `38 compounds`, `46 INCB`, `48 INCB`, `60 compounds`, `480 pairs` or `1,109 pairs` are factually wrong and are gate failures.
2. **The ablation sentence** states the direction of the negative result without a double negative: of the `183` `S_base = 0` cross-MIE pairs, `0/183` enter the `S_indirect` Top-50 (`3/183` the Top-100), so cross-MIE convergence **alone cannot reach the upper ranks**, which are driven by PK inhibition and ClinPGx evidence. Forbidden: `zero baseline pairs did not enter the indirect top fifty` (an inverted double negative that reverses the finding), and any wording that lets cross-MIE "drive", "dominate" or "lead" the top ranks.

---

## 3. GEO Sensitivity: Required Non-Contradictory Formulation
The GEO cut sensitivity analysis produces two results that point in different directions, and both must be reported together, in this order, with the reconciliation sentence:

1. **Global rank stability**: `Spearman = 0.9357` between the primary (`|log2FC| >= 1.0`) and sensitivity (`|log2FC| >= 0.5`) pair rankings - the cut choice does not drive the overall ordering, so the Axis-3 sensitivity tier is not doing the ranking work.
2. **Local Top-50 volatility**: Top-50 `Jaccard = 0.6129`, with `949` pairs shifting more than 10 ranks - the head of the list does reshuffle.
3. **Reconciliation**: a high global Spearman is compatible with substantial local churn because most of the 1,261 pairs sit in a low-score mass whose relative order is stable, while the small high-score head is sensitive to the cut. Therefore the cohort-level conclusion is robust, but an individual pair's exact Top-50 position is not and must not be over-read.

Forbidden: claiming the ranking is "fully robust to the GEO cut" without the Jaccard/949-pair qualifier, or claiming the ranking is "unstable" without the Spearman.

---

## 4. Evidence-Tier Vocabulary Separation Matrix
Every mechanistic or clinical statement must match the epistemic strength of its Evidence Tier. Cross-tier verb inflation is prohibited.

| Evidence Tier | Authorized Data Sources | Permitted Verbs / Phrasing | Prohibited Verbs / Overclaims |
|---|---|---|---|
| **Tier 1** (clinical anchor) | DailyMed FDA labels, ClinPGx level 1A/1B, clinical literature | *documented in clinical labels*, *established clinical interaction*, *associated with clinical risk*, *annotated at ClinPGx level 1A/1B* | *proves universal causality*, *guarantees clinical outcome* |
| **Tier 2** (human in vitro) | ChEMBL (`< 10 uM`), PubChem BioAssay (Active), human LINCS L1000 | *inhibits in human assays*, *binds the human target at `pChEMBL = X`*, *exhibits measured human affinity*, *shows null concordance (`0.000`) in the available cancer lines* | *causes human neurotoxicity in vivo*, *confirms clinical synergy*, *demonstrates neural transcriptomic concordance*, *shows negative concordance* (for `0.000`) |
| **Tier 3** (cross-species extrapolation) | rodent GEO (`GDS1608`, `GDS2815`) -> MyGene.info human orthologs | *extrapolated from rodent differential expression*, *maps to a human ortholog*, *suggests cross-species transcriptional perturbation* | *demonstrates human brain dysregulation*, *proves human transcriptional response* |
| **Tier 4** (computational hypothesis) | AOP-Wiki, STRING v12 (`>= 700`), KEGG/Reactome, `S_conv` / `S_indirect`, FAERS disproportionality | *hypothesizes a convergent mechanism*, *prioritizes for experimental testing*, *ranks within the 1,261-pair cohort*, *generates a pharmacovigilance signal*, *nominates a PK-sparing contrast* | *proves synergistic toxicity*, *confirms a safe alternative*, *validates a clinical antidote*, *recommends prescribing substitution* |

`GDS5047` is a **human** dataset: statements drawn from it do not carry the Tier-3 cross-species caveat and must not be attributed to rodent extrapolation.

---

## 5. Anti-Exaggeration and Honest Reporting Guardrails
- **LINCS concordance (`0.000`)**: state that all three core pairs record `0.000` AOP x LINCS concordance as a null/zero result, and that available L1000 profiles come predominantly from non-neural cancer lines (`VCAP`, `A549`, `MCF7`, `CONSENSUS`). Say it once, in Section 4.2.
- **Cross-MIE ablation (`0/183` Top-50)**: state that `S_base` and `S_indirect` remain correlated (`Spearman = 0.5963`) and that Cross-MIE convergence without direct target overlap places `0/183` pairs in the `S_indirect` Top-50 (`3/183` in Top-100); acknowledge that PK inhibition and ClinPGx dominate the top ranks.
- **FAERS channelling and sparsity**: present the class-restricted ROR with `Omega` and `Omega025` as the licensed comparison, the all-reports ROR as the channelling-contaminated one, and state plainly that `FENTANYL + BUPRENORPHINE`'s class-restricted `Omega025 = -0.679` shows no super-additivity. FAERS is not an input to any Stage-1 axis, so Section 4.4 is an independent post-hoc check. `METHADONE + FLUOXETINE` serotonin syndrome has `n111 = 1` in the restricted class and is reported as too sparse to evaluate, never as a negative finding.
- **PK-sparing contrast vs safety**: describe `FENTANYL + LORAZEPAM` strictly as a PK-sparing mechanistic contrast (`S_PK = 0.0`, lorazepam `0` Tier-2 edges) whose receptor-level opioid plus benzodiazepine respiratory-depression liability remains intact - never as a safe clinical alternative.
- **ClinPGx direction**: `ABCB1` is an efflux transporter; the measured edge is `METHADONE -| ABCB1 -> FLUOXETINE` (`pChEMBL = 5.1`), affecting distribution, not metabolic phenotype. No `ABCB1` phenoconversion claim, and no phenoconversion claim absent from Table 4a.
- **Filtering and overrides**: label `METHADONE + FLUOXETINE` and `FENTANYL + LORAZEPAM` as declared pharmacologic overrides (using prose labels, never internal keys), retain the excluded `MDMA + FLUOXETINE` and the discarded `MIDAZOLAM + RISPERIDONE` candidates transparently in Section 3, and acknowledge that no validated antagonism comparator survives.
- **Non-clinical safety scope**: close Section 5 with an unambiguous statement that all findings are computational hypotheses from public databases for adverse-event prevention, not clinical prescribing guidance or validated antidotes.
