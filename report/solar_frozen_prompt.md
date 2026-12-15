You are an expert scientific writer. Write ONE complete English research manuscript in GitHub-flavored Markdown, obeying every rule in the three specification documents below.

OUTPUT CONTRACT (absolute):
- Return ONLY the manuscript Markdown. No preamble, no commentary, no code fence around the whole document, no explanation of what you did.
- Line 1 must be the H1 title, starting with '# '.
- Do not call any tool and do not write any file; put the manuscript in your text reply.
- Every number must come from the SOURCE DATA below. Invent nothing.
- Run the Pre-Flight Self-Audit in solar_report_instructions.md section 4 against your own draft before you answer, and fix every violation silently.
- TWO RULES BREAK MORE DRAFTS THAN ALL THE OTHERS, so they are stated here as well as in the numbered checklist below:
  (i) ONE SENTENCE MAY NEVER HOLD BOTH '66.246' AND 'METHADONE + FLUOXETINE'. 66.246 is the score of the EXCLUDED rank-1 pair MDMA + FLUOXETINE. Close that sentence with a full stop before naming any retained pair. This applies in the Abstract above all (see rule 19).
  (ii) THE BODY IS 115-125 SENTENCES, none longer than 26 words. Not 150, not 170. Count them (see rule 4).
  (iii) A HEADING IS NEVER FOLLOWED DIRECTLY BY AN IMAGE LINE OR BY A PLACEHOLDER. Every '![FigN: ...]' line and every '<<TABLE_...>>' line has at least one paragraph of its own (sub)section above it (see rule 21).
  (iv) THE H1 TITLE CARRIES NO SPELLED-OUT NUMBER. 'Twenty-Two Databases' is a build failure; write '22 Databases' or leave the count out of the title (see rule 8).

RULE 0 - YOU DO NOT WRITE ANY TABLE. YOU WRITE PLACEHOLDERS.
Every Markdown table, its bold caption and its footnote are injected automatically after you answer. Write NO pipe character, NO '**Table ...**' caption and NO table footnote anywhere. Instead, at the exact place each table belongs, put its placeholder ALONE ON ITS OWN LINE, with a blank line above and below it:

    ### 2.1 Registry, identity audit and database integration

    The Stage-0 cutoff retains 50 INCB substances ... queried on 2026-12-14 (Table 1a).

    <<TABLE_1a>>

    The registry metadata of the substances carried forward is given in Table 1b.

    <<TABLE_1b>>

(The four-space indent marks the example only; your output is not indented.)
The 17 placeholders are written EXACTLY ONCE EACH, in this order and in these sections, each directly beneath the paragraph that reports its result:
  Section 2.1: <<TABLE_1a>> <<TABLE_1b>> <<TABLE_1c>>
  Section 2.2: <<TABLE_2a>> <<TABLE_2b>>
  Section 3:   <<TABLE_3a>> <<TABLE_3b>> <<TABLE_3c>> <<TABLE_3d>>
  Section 4.1: <<TABLE_3e>>
  Section 4.3: <<TABLE_4a>> <<TABLE_4b>> <<TABLE_4c>> <<TABLE_4d>>
  Section 4.4: <<TABLE_5a>> <<TABLE_6a>>
  Section 5:   <<TABLE_6b>>
The evidence-tier ladder is the fourth column of Table 2a, so Section 5 carries Table 6b alone. Table 3e is the new 14-partner METHADONE mitigation matrix in Section 4.1.
A placeholder is not a sentence. The prose around it still states the finding and cites the table by name ('(Table 3a)'), exactly as it would if the table were printed there. Never describe a table's columns, never say that a table is inserted or generated, and never write the word 'placeholder'.
Before answering, count your placeholder lines: there must be exactly 17, all different, none after '## References'.

RULE 1 - ARABIC NUMERALS, INCLUDING AT THE START OF A SENTENCE (the second most frequently failed rule):
Every number that reports data is written in digits, everywhere: Abstract, prose, captions, footnotes, table cells. English prose convention says to spell a sentence-initial number; HERE THAT CONVENTION IS OVERRIDDEN. If a sentence would begin with a number, either write the digits anyway or recast the sentence so the number is not first:
    WRONG: Twenty-two databases were attempted and 22 are usable.
    RIGHT: 22 databases were attempted and 22 are usable.
    ALSO RIGHT: All 22 attempted databases returned usable payloads.
    WRONG: Thirty-two of the 50 highest-scoring pairs fall outside ...
    RIGHT: 32 of the 50 highest-scoring pairs fall outside ...
    WRONG: Thirteen of fifty-one PD genes are not CNS-enriched.
    RIGHT: 17 of 51 PD genes are not CNS-enriched.
Before you answer, search your draft for every one of these words and delete each hit by rewriting it in digits: thirteen, fourteen, fifteen, sixteen, seventeen, eighteen, nineteen, twenty, twenty-one, twenty-four, thirty, thirty-eight, forty, forty-two, forty-eight, fifty, fifty-one, sixty, seventy, eighty, ninety, hundred, thousand, million, 'point five'. A single hit fails the build.
THE RULE HOLDS AT THE START OF A SENTENCE TOO. Never spell a figure out just because it opens the sentence; recast the sentence instead if an opening digit reads badly. The database count in the Abstract is the usual casualty:
    WRONG: Twenty-two of 22 databases returned usable payloads retaining 249,554 rows.
    RIGHT: Integration of 22/22 usable databases (including TWOSIDES) retained 249,554 integrated pipeline rows.
    WRONG: Forty-six INCB substances survived the Stage-0 cutoff.
    RIGHT: The Stage-0 cutoff retained 50 INCB substances.


===== SPECIFICATION 1/3: solar_report_instructions.md =====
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


===== SPECIFICATION 2/3: report_schema.md =====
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


===== SPECIFICATION 3/3: style_and_length_rules.md =====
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


===== SOURCE DATA A: verified fact digest =====
```json
{
 "meta": {
  "query_date": "2026-12-14",
  "pipeline": "00_build_compound_registry -> 01_collect_databases -> 02_endpoint_geo_ortholog -> 03_integrate_network_score -> 04_pgx_psych_faers_audit",
  "safety_scope": "public-data computational analysis for adverse-event prevention and mechanistic hypothesis generation; no dosing, synthesis, procurement or enhancement guidance"
 },
 "databases": {
  "n_databases": 22,
  "n_databases_total_attempted": 22,
  "n_databases_ok": 22,
  "n_databases_unavailable": 0,
  "unavailable": {},
  "total_rows_retained": 249554,
  "bindingdb_substitution": "BindingDB recovered via official REST endpoint (https://bindingdb.org/rest/getLigandsByUniprots, cutoff <= 10,000 nM) across all 10 target UniProt accessions (78,738 target-level ligand affinity rows retained; 22/22 databases usable (including TWOSIDES)) after the legacy axis2 SOAP bridge returned HTTP 404. Compound-level pChEMBL scoring edges in pair_convergence_scores.csv remain anchored to ChEMBL REST (5,407 rows) + PubChem BioAssay (64 rows), while BindingDB REST provides independent target-level affinity coverage.",
  "bindingdb_status": "recovered_via_official_rest",
  "row_accounting_note": "249,554 rows sum heterogeneous record units across the 21 integrated pipeline databases (plus 27 core-endpoint rows from TWOSIDES, the 22nd database, scanned from 42,920,391 records for post-hoc cross-check); all scoring operates on normalized 0-100 axis units."
 },
 "screening_pool": {
  "n_total": 64,
  "n_incb_yellow": 17,
  "n_incb_green": 33,
  "n_incb_total": 50,
  "n_psychiatric": 14,
  "n_candidate_pairs": 1261,
  "stage0_funnel": {
   "source_csv": "experiment/incb_full_funnel_audit.csv",
   "cutoff_rule": "Option 2 (openfda.generic_name): PubChem single CID (excluding mixtures, statistical codes and structural ambiguities) AND mechanistic DB (ChEMBL human <10 uM OR PubChem BioAssay human Active OR BindingDB >= 1) AND clinical DB (DailyMed v2 OR ClinPGx OR openFDA FAERS generic_name >= 1)",
   "n_incb_unique_total": 354,
   "n_incb_unique_yellow": 178,
   "n_incb_unique_green": 176,
   "n_excluded_stage0": 35,
   "n_excluded_breakdown": {
    "statistical_reporting_codes": 28,
    "plant_and_process_mixtures": 5,
    "structural_ambiguity": 2
   },
   "n_pubchem_single_cid_total": 319,
   "n_pubchem_single_cid_yellow": 145,
   "n_pubchem_single_cid_green": 174,
   "n_mech_only_pass": 152,
   "n_clin_only_pass": 58,
   "n_incb_survived_total": 50,
   "n_incb_survived_yellow": 17,
   "n_incb_survived_green": 33,
   "n_psychiatric_comeds": 14,
   "n_total_pool": 64,
   "n_pairs_yellow_x_green": 561,
   "n_pairs_incb_x_psych": 700,
   "n_candidate_pairs": 1261,
   "query_date": "2026-12-14",
   "core5_present": [
    "METHADONE",
    "FENTANYL",
    "MIDAZOLAM",
    "LORAZEPAM",
    "MDMA"
   ],
   "core5_count": 5
  }
 },
 "geo_ortholog": {
  "total_probes": 95184,
  "named_probes": 95184,
  "significant_probes": 18,
  "significant_unique_native_genes": 17,
  "mapped_human_orthologs": 11,
  "unmapped_excluded": 5,
  "fdr_significant_probes": 6,
  "sensitivity_probes": 504,
  "sensitivity_unique_native_genes": 473,
  "sensitivity_mapped_human_orthologs": 352,
  "sensitivity_unmapped_excluded": 123,
  "lfc_cut": 1.0,
  "neg_log10_p_cut": 1.3,
  "lfc_cut_sensitivity": 0.5,
  "query_date": "2026-12-14",
  "note": "primary set = mandated |log2FC|>=1 & p<0.05 (Tier-3 network edges); sensitivity set = |log2FC|>=0.5 & p<0.05, used only for the Axis-3 GEO-overlap term and reported separately",
  "primary_cut_lfc": 1.0,
  "sensitivity_cut_lfc": 0.5,
  "axis3_term_in_use": "sensitivity tier (|log2FC|>=0.5)",
  "sensitivity_spearman": 0.9378,
  "sensitivity_spearman_rank_basis": 0.9378,
  "top50_jaccard_primary_vs_sensitivity": 0.6129,
  "n_pairs_rank_shift_gt10": 1071,
  "interpretation": "Spearman near 1.0 means the GEO cut choice does not drive the pair ranking, so the Axis-3 sensitivity tier is not doing the ranking work."
 },
 "geo_selected_datasets": [
  {
   "gds": "GDS1608",
   "drug_term": "cocaine",
   "taxon": "Rattus norvegicus",
   "title": "Cocaine addiction effect on reward-related brain regions",
   "contrast": "protocol: 1 h access vs control",
   "n_control": 21,
   "n_treated": 21,
   "total_probes": 1322
  },
  {
   "gds": "GDS5047",
   "drug_term": "cocaine",
   "taxon": "Homo sapiens",
   "title": "Cocaine abuse effect on the midbrain",
   "contrast": "agent: cocaine vs control",
   "n_control": 30,
   "n_treated": 30,
   "total_probes": 48761
  },
  {
   "gds": "GDS2815",
   "drug_term": "morphine",
   "taxon": "Mus musculus",
   "title": "Morphine effect on the striatum",
   "contrast": "agent: morphine vs saline",
   "n_control": 12,
   "n_treated": 24,
   "total_probes": 45101
  }
 ],
 "edge_rules": {
  "chem_target_tier2": "ChEMBL/BindingDB human Ki/IC50/EC50/Kd < 10 uM, or PubChem BioAssay outcome = Active on a human target",
  "chem_gene_literature": "CTD curated chemical-gene rows, then filtered to experimentally supported chem-gene pairs",
  "rodent_deg_tier3": "GEO |log2FC| >= 1.0 and -log10(p) > 1.3, mapped by MyGene.info homologene to human HGNC symbol",
  "ppi": "STRING human combined_score >= 700, experimental/database sub-scores separated from text-mining-only edges",
  "pathway_aop": "shared KEGG/Reactome human pathway membership or AOP-Wiki MIE/KE/AO mapping, allowing cross-MIE -> shared KE convergence"
 },
 "thresholds": {
  "potency_cut_nM": 10000.0,
  "string_combined_score": 700.0,
  "string_max_hops": 2,
  "opentargets_score_cut": 0.3,
  "axis_weights": {
   "PK": 0.25,
   "PD_AOP": 0.3,
   "TX": 0.2,
   "CLINPGX": 0.25
  },
  "antagonism_lincs_cut": -0.15,
  "class_quantiles": {
   "strong_q80": 25.442,
   "moderate_q60": 16.927
  },
  "retired_criteria": {
   "lincs_non_neural_antagonism": {
    "retired": true,
    "rule": "interaction_class == 'Antagonistic/Mitigation' when LINCS concordance <= -0.15",
    "reason": "Only 2 of 1261 pairs met the cut and they drew their signature exclusively from non-neural cancer lines (A549, VCAP, MCF7). The class label is still computed and reported for transparency, but it no longer selects a portfolio role."
   }
  },
  "portfolio_overrides": {
   "role_focus2": {
    "pair": [
     "METHADONE",
     "FLUOXETINE"
    ],
    "reason": "Focus 2 is the highest-ranked INCB x psychiatric pair that is free of a pharmacologic self-contradiction. The data-driven rank-1 pair (MDMA + FLUOXETINE) is retained under portfolio.excluded_pair_pk_pd_conflict."
   },
   "role_comparator3": {
    "pair": [
     "FENTANYL",
     "LORAZEPAM"
    ],
    "reason": "The former antagonism comparator rested on a single LINCS concordance of -0.167 measured only in non-neural cancer lines (A549;VCAP). A transcriptomic antagonism call from non-neural cell lines cannot support a neurotoxicity mitigation claim, so that criterion is retired. Comparator 3 is instead a PK-sparing control: Focus 1's CYP3A4-competing partner (MIDAZOLAM) is swapped for LORAZEPAM, which is cleared by UGT glucuronidation, giving S_PK = 0 while the PD liability of an opioid + benzodiazepine pair - additive respiratory depression at the receptor level - remains entirely intact."
   }
  },
  "s_base_scale": {
   "description": "S_base is the naive direct shared-target count, an integer on a 0-6 scale across this 1261-pair cohort",
   "observed_min": 0,
   "observed_max": 6,
   "scale_string": "0-6 integer scale",
   "max_pair": "FENTANYL + PAROXETINE"
  }
 },
 "edge_counts": {
  "chem_target_tier2_edges": 59049,
  "compounds_with_targets": 55,
  "string_nodes": 59,
  "string_edges": 198,
  "aop_genes_mapped_to_KE": 40,
  "aop_total_KEs": 1611,
  "aop_total_AOPs": 548,
  "pathway_rows": 1061,
  "geo_human_ortholog_genes_primary": 11,
  "geo_human_ortholog_genes_sensitivity": 352,
  "lincs_compounds": 28
 },
 "ctd_filter": {
  "ctd_raw_rows": 34623,
  "ctd_raw_unique_chem_gene": 21389,
  "ctd_filtered_rows": 1177,
  "ctd_filtered_unique_chem_gene": 236,
  "noise_reduction_pct": 96.6
 },
 "ablation": {
  "n_pairs": 1261,
  "top50_baseline_le1": 10,
  "top50_outside_baseline_top50": 32,
  "top50_outside_baseline_top100": 20,
  "median_rank_gain_top50": 42.5,
  "max_rank_gain_top50": 491,
  "n_pairs_baseline_tied_at_zero": 726,
  "n_pairs_with_zero_baseline": 726,
  "top50_zero_baseline": 1,
  "top50_zero_baseline_pct": 2.0,
  "top20_zero_baseline": 0,
  "spearman_base_vs_conv": 0.6513,
  "mean_Sconv_baseline_zero": 10.295,
  "mean_Sconv_baseline_pos": 24.028,
  "n_cross_mie_pairs": 663,
  "n_cross_mie_zero_baseline": 215,
  "note": "S_base ties 726 pairs at zero and cannot rank them; the rank-gain metrics quantify how far the 4-axis score moves pairs that the naive direct-overlap baseline cannot separate",
  "indirect_score_definition": "S_indirect = 0.25*S_PK + 0.30*S_PD_AOP_indirect + 0.20*S_TX + 0.25*S_ClinPGx, where S_PD_AOP_indirect drops the direct shared-target term and redistributes its weight over cross-MIE/KE, STRING PPI and shared pathways. S_base appears nowhere in it.",
  "spearman_base_vs_indirect": 0.5861,
  "spearman_conv_vs_indirect": 0.9936,
  "top50_zero_baseline_indirect": 1,
  "top50_zero_baseline_indirect_pct": 2.0,
  "top100_zero_baseline_indirect": 8,
  "mean_Sindirect_baseline_zero": 10.54,
  "mean_Sindirect_baseline_pos": 22.54,
  "cross_mie_zero_base": {
   "n_pairs": 215,
   "n_in_indirect_top50": 0,
   "n_in_indirect_top100": 5,
   "recovery_rate_top50_pct": 0.0,
   "recovery_rate_top100_pct": 2.3,
   "share_of_indirect_top50_pct": 0.0,
   "best_pair": "ZOLPIDEM + DULOXETINE (S_indirect=38.883)"
  }
 },
 "interaction_class_counts": {
  "Weak": 675,
  "Strong": 253,
  "Moderate": 251,
  "Counterexample (Filtered Out)": 80,
  "Antagonistic/Mitigation": 2
 },
 "portfolio": {
  "role_focus1": {
   "role": "Interaction Track 1 - Cross-MIE AOP convergence, potentiating or opposing, over central, peripheral and nociceptive endpoints",
   "selection_basis": "data-driven, direction-agnostic: top-ranked INCB Yellow x Green pair with cross-MIE or zero direct overlap; both potentiation and antagonism are eligible and the realised direction is reported in interaction_direction",
   "drug_a": "FENTANYL",
   "drug_b": "BUPRENORPHINE",
   "track": "INCB Yellow x INCB Green",
   "ctd_shared_genes_raw": 9,
   "ctd_shared_genes_experimental": 3,
   "s_base_direct_overlap": 4,
   "shared_pd_targets": "KCNH2|OPRD1|OPRK1|OPRM1",
   "n_targets_a": 8,
   "n_targets_b": 4,
   "pk_raw": 0.0,
   "pk_detail": "",
   "cross_mie": 1,
   "shared_ke": 21,
   "ppi_inv_hops": 5.0,
   "ppi_pairs": 8,
   "shared_pathways": 16,
   "lincs_concordance": 0.0,
   "lincs_cells": "",
   "geo_ortholog_overlap": 0,
   "geo_ortholog_overlap_primary": 0,
   "shared_pgx_genes_unique": 4,
   "shared_pgx_gene_list": "COMT|CYP3A4|OPRM1|UGT2B7",
   "psych_network_genes": 8,
   "psych_mean_score": 0.6092,
   "faers_log_couse": 0.0,
   "faers_ae": NaN,
   "S_PK": 0.0,
   "S_PD_AOP": 49.018175805095844,
   "S_TX": 0.0,
   "S_ClinPGx": 69.97500057956387,
   "S_conv": 32.199,
   "S_PD_AOP_indirect": 31.21306749939947,
   "S_indirect": 26.858,
   "S_conv_geo_primary_cut": 32.199,
   "interaction_class": "Strong",
   "interaction_direction": "undetermined (no shared L1000 signature)",
   "rank": 127,
   "track_rank": 1,
   "track_size": 561,
   "baseline_rank": 17,
   "rank_gain_vs_baseline": -110
  },
  "role_focus2": {
   "role": "Synergy Track 2 - Opioid PK amplification + serotonergic/cardiac neurotoxicity hub",
   "selection_basis": "declared override: Focus 2 is the highest-ranked INCB x psychiatric pair that is free of a pharmacologic self-contradiction. The data-driven rank-1 pair (MDMA + FLUOXETINE) is retained under portfolio.excluded_pair_pk_pd_conflict.",
   "drug_a": "METHADONE",
   "drug_b": "FLUOXETINE",
   "track": "INCB x Psychiatric co-med",
   "ctd_shared_genes_raw": 18,
   "ctd_shared_genes_experimental": 1,
   "s_base_direct_overlap": 2,
   "shared_pd_targets": "KCNH2|OPRK1",
   "n_targets_a": 5,
   "n_targets_b": 16,
   "pk_raw": 3.8,
   "pk_detail": "METHADONE-|ABCB1->FLUOXETINE(p=5.1);FLUOXETINE-|CYP2D6->METHADONE(p=6.2);FLUOXETINE-|CYP2C19->METHADONE(p=7.4);FLUOXETINE-|CYP3A4->METHADONE(p=5.4)",
   "cross_mie": 1,
   "shared_ke": 15,
   "ppi_inv_hops": 14.0,
   "ppi_pairs": 24,
   "shared_pathways": 14,
   "lincs_concordance": 0.0,
   "lincs_cells": "CONSENSUS(consensus)",
   "geo_ortholog_overlap": 21,
   "geo_ortholog_overlap_primary": 0,
   "shared_pgx_genes_unique": 3,
   "shared_pgx_gene_list": "ABCB1|CYP2D6|SLC6A4",
   "psych_network_genes": 17,
   "psych_mean_score": 0.6252,
   "faers_log_couse": 0.0,
   "faers_ae": NaN,
   "S_PK": 73.07692307692307,
   "S_PD_AOP": 39.15629722516961,
   "S_TX": 52.310374891020054,
   "S_ClinPGx": 78.79743999896488,
   "S_conv": 60.178,
   "S_PD_AOP_indirect": 34.756185443190006,
   "S_indirect": 58.858,
   "S_conv_geo_primary_cut": 49.715,
   "interaction_class": "Strong",
   "interaction_direction": "undetermined (no shared L1000 signature)",
   "rank": 3,
   "track_rank": 3,
   "track_size": 700,
   "baseline_rank": 139,
   "rank_gain_vs_baseline": 136
  },
  "role_comparator3": {
   "role": "PK-sparing comparator",
   "selection_basis": "declared override: The former antagonism comparator rested on a single LINCS concordance of -0.167 measured only in non-neural cancer lines (A549;VCAP). A transcriptomic antagonism call from non-neural cell lines cannot support a neurotoxicity mitigation claim, so that criterion is retired. Comparator 3 is instead a PK-sparing control: Focus 1's CYP3A4-competing partner (MIDAZOLAM) is swapped for LORAZEPAM, which is cleared by UGT glucuronidation, giving S_PK = 0 while the PD liability of an opioid + benzodiazepine pair - additive respiratory depression at the receptor level - remains entirely intact.",
   "drug_a": "FENTANYL",
   "drug_b": "LORAZEPAM",
   "track": "INCB Yellow x INCB Green",
   "ctd_shared_genes_raw": 0,
   "ctd_shared_genes_experimental": 0,
   "s_base_direct_overlap": 0,
   "shared_pd_targets": "",
   "n_targets_a": 8,
   "n_targets_b": 0,
   "pk_raw": 0.0,
   "pk_detail": "",
   "cross_mie": 0,
   "shared_ke": 0,
   "ppi_inv_hops": 0.0,
   "ppi_pairs": 0,
   "shared_pathways": 0,
   "lincs_concordance": 0.0,
   "lincs_cells": "VCAP(other)",
   "geo_ortholog_overlap": 0,
   "geo_ortholog_overlap_primary": 0,
   "shared_pgx_genes_unique": 0,
   "shared_pgx_gene_list": "",
   "psych_network_genes": 8,
   "psych_mean_score": 0.6092,
   "faers_log_couse": 0.0,
   "faers_ae": NaN,
   "S_PK": 0.0,
   "S_PD_AOP": 0.0,
   "S_TX": 0.0,
   "S_ClinPGx": 18.392500066043322,
   "S_conv": 4.598,
   "S_PD_AOP_indirect": 0.0,
   "S_indirect": 4.598,
   "S_conv_geo_primary_cut": 4.598,
   "interaction_class": "Weak",
   "interaction_direction": "undetermined (no shared L1000 signature)",
   "rank": 1033,
   "track_rank": 358,
   "track_size": 561,
   "baseline_rank": 536,
   "rank_gain_vs_baseline": -497
  },
  "role_comparator4": {
   "role": "Counterexample filtered out by experimental evidence",
   "selection_basis": "data-driven: highest-scoring pair in the Counterexample class",
   "drug_a": "PHENTERMINE",
   "drug_b": "FLUVOXAMINE",
   "track": "INCB x Psychiatric co-med",
   "ctd_shared_genes_raw": 3,
   "ctd_shared_genes_experimental": 0,
   "s_base_direct_overlap": 0,
   "shared_pd_targets": "",
   "n_targets_a": 2,
   "n_targets_b": 4,
   "pk_raw": 0.0,
   "pk_detail": "",
   "cross_mie": 0,
   "shared_ke": 0,
   "ppi_inv_hops": 1.0,
   "ppi_pairs": 2,
   "shared_pathways": 3,
   "lincs_concordance": -0.0078,
   "lincs_cells": "CONSENSUS(consensus);HA1E(other)",
   "geo_ortholog_overlap": 25,
   "geo_ortholog_overlap_primary": 1,
   "shared_pgx_genes_unique": 0,
   "shared_pgx_gene_list": "",
   "psych_network_genes": 6,
   "psych_mean_score": 0.6199,
   "faers_log_couse": 0.0,
   "faers_ae": NaN,
   "S_PK": 0.0,
   "S_PD_AOP": 2.3582153995967063,
   "S_TX": 62.27425582264292,
   "S_ClinPGx": 14.036659706508853,
   "S_conv": 16.671,
   "S_PD_AOP_indirect": 3.0831131395628155,
   "S_indirect": 16.889,
   "S_conv_geo_primary_cut": 8.883,
   "interaction_class": "Counterexample (Filtered Out)",
   "interaction_direction": "undetermined (no shared L1000 signature)",
   "rank": 512,
   "track_rank": 429,
   "track_size": 700,
   "baseline_rank": 536,
   "rank_gain_vs_baseline": 24
  },
  "excluded_pair_pk_pd_conflict": {
   "role": "EXCLUDED FROM PORTFOLIO - data-driven rank-1 pair with a PK-PD self-contradiction",
   "excluded_from_portfolio": true,
   "displaced_role": "role_focus2",
   "exclusion_reason": "데이터-드리븐 1위이나 Fluoxetine의 SERT 차단이 MDMA의 SERT 매개 신경독성을 둔화시키는 PK-PD 충돌 쌍이며 shared_pgx_genes_unique=0, FAERS 동시보고 0건으로 Focus 제외",
   "exclusion_reason_en": "Data-driven rank 1, but pharmacologically self-contradictory: fluoxetine's SERT blockade is the same action that blunts the SERT-mediated neurotoxicity of MDMA it is supposed to amplify. A PK-PD conflict pair. Corroboration is also absent: shared_pgx_genes_unique = 0 and zero FAERS co-reports of serotonin syndrome. Excluded from the Focus role and reported as a caveat instead of being deleted.",
   "conflict_evidence": {
    "pk_direction": "fluoxetine inhibits CYP2D6/CYP2C19/CYP3A4 -> raises MDMA exposure",
    "pd_direction": "fluoxetine blocks SLC6A4 (SERT) -> blocks the carrier MDMA needs for serotonergic neurotoxicity",
    "shared_pgx_genes_unique": 0,
    "faers_log_couse": 0.0,
    "faers_cosignal_reports": 0,
    "track_rank": 1,
    "S_conv": 66.246
   },
   "drug_a": "MDMA",
   "drug_b": "FLUOXETINE",
   "track": "INCB x Psychiatric co-med",
   "ctd_shared_genes_raw": 134,
   "ctd_shared_genes_experimental": 6,
   "s_base_direct_overlap": 5,
   "shared_pd_targets": "HTR2A|HTR2C|SLC6A2|SLC6A3|SLC6A4",
   "n_targets_a": 5,
   "n_targets_b": 16,
   "pk_raw": 4.0,
   "pk_detail": "MDMA-|CYP2D6->FLUOXETINE(p=5.7);FLUOXETINE-|CYP2D6->MDMA(p=6.2);FLUOXETINE-|CYP2C19->MDMA(p=7.4);FLUOXETINE-|CYP3A4->MDMA(p=5.4)",
   "cross_mie": 1,
   "shared_ke": 67,
   "ppi_inv_hops": 27.5,
   "ppi_pairs": 41,
   "shared_pathways": 21,
   "lincs_concordance": 0.0,
   "lincs_cells": "CONSENSUS(consensus)",
   "geo_ortholog_overlap": 21,
   "geo_ortholog_overlap_primary": 0,
   "shared_pgx_genes_unique": 0,
   "shared_pgx_gene_list": "",
   "psych_network_genes": 14,
   "psych_mean_score": 0.6185,
   "faers_log_couse": 0.0,
   "faers_ae": NaN,
   "S_PK": 76.92307692307692,
   "S_PD_AOP": 94.61202441813998,
   "S_TX": 52.310374891020054,
   "S_ClinPGx": 32.67823745729422,
   "S_conv": 66.246,
   "S_PD_AOP_indirect": 82.60389142445351,
   "S_indirect": 62.644,
   "S_conv_geo_primary_cut": 55.784,
   "interaction_class": "Strong",
   "interaction_direction": "undetermined (no shared L1000 signature)",
   "rank": 1,
   "track_rank": 1,
   "track_size": 700,
   "baseline_rank": 2,
   "rank_gain_vs_baseline": 1
  },
  "retired_pair_antagonism_pick": {
   "role": "RETIRED - former antagonism comparator",
   "excluded_from_portfolio": true,
   "displaced_role": "role_comparator3",
   "exclusion_reason_en": "Only 2 of 1261 pairs met the cut and they drew their signature exclusively from non-neural cancer lines (A549, VCAP, MCF7). The class label is still computed and reported for transparency, but it no longer selects a portfolio role.",
   "lincs_cell_classes_available": "A549(other);VCAP(other)",
   "drug_a": "MIDAZOLAM",
   "drug_b": "RISPERIDONE",
   "track": "INCB x Psychiatric co-med",
   "ctd_shared_genes_raw": 5,
   "ctd_shared_genes_experimental": 0,
   "s_base_direct_overlap": 1,
   "shared_pd_targets": "KCNH2",
   "n_targets_a": 6,
   "n_targets_b": 12,
   "pk_raw": 0.0,
   "pk_detail": "",
   "cross_mie": 1,
   "shared_ke": 21,
   "ppi_inv_hops": 0.0,
   "ppi_pairs": 0,
   "shared_pathways": 10,
   "lincs_concordance": -0.1667,
   "lincs_cells": "A549(other);VCAP(other)",
   "geo_ortholog_overlap": 3,
   "geo_ortholog_overlap_primary": 0,
   "shared_pgx_genes_unique": 0,
   "shared_pgx_gene_list": "",
   "psych_network_genes": 17,
   "psych_mean_score": 0.6255,
   "faers_log_couse": 0.0,
   "faers_ae": NaN,
   "S_PK": 0.0,
   "S_PD_AOP": 23.288640236648344,
   "S_TX": 7.472910698717151,
   "S_ClinPGx": 40.12981152582724,
   "S_conv": 18.514,
   "S_PD_AOP_indirect": 22.229161662262793,
   "S_indirect": 18.196,
   "S_conv_geo_primary_cut": 17.019,
   "interaction_class": "Antagonistic/Mitigation",
   "interaction_direction": "opposing (discordant L1000 signature)",
   "rank": 434,
   "track_rank": 388,
   "track_size": 700,
   "baseline_rank": 244,
   "rank_gain_vs_baseline": -190
  }
 },
 "clinpgx": {
  "stats": {
   "unique_pharmacogenes": 6,
   "allele_annotation_rows_total": 216,
   "phenoconversion_cells": 9,
   "note": "unique gene count is reported separately from allele-annotation row count to avoid inflating one gene into many network nodes"
  },
  "inhibitor_map_measured": {
   "FENTANYL": {
    "ABCB1": 5.19
   },
   "LEVORPHANOL": {
    "SLC22A1": 5.1
   },
   "METHADONE": {
    "ABCB1": 5.12
   },
   "SUFENTANIL": {
    "ABCB1": 5.35
   },
   "MIDAZOLAM": {
    "CYP3A4": 7.33,
    "SLC22A1": 5.43
   },
   "PAROXETINE": {
    "CYP2D6": 7.4
   },
   "FLUOXETINE": {
    "CYP2D6": 6.15,
    "CYP2C19": 7.4,
    "CYP3A4": 5.41
   },
   "SERTRALINE": {
    "CYP2D6": 5.85,
    "CYP3A4": 6.1,
    "CYP2C19": 6.51
   },
   "DULOXETINE": {
    "CYP2D6": 6.0,
    "CYP1A2": 5.28,
    "CYP3A4": 6.36,
    "CYP2C19": 5.39
   },
   "BUPROPION": {
    "CYP2C19": 5.7
   },
   "FLUVOXAMINE": {
    "CYP2C9": 5.41,
    "CYP2D6": 6.01,
    "CYP2C19": 6.41,
    "CYP1A2": 6.75,
    "CYP3A4": 5.46
   },
   "HALOPERIDOL": {
    "ABCB1": 6.7,
    "CYP3A4": 5.5,
    "CYP2D6": 5.46,
    "CYP2C19": 5.54
   },
   "RISPERIDONE": {
    "CYP2D6": 5.76
   },
   "ETHYLMORPHINE": {
    "CYP3A4": 5.1
   },
   "MDMA": {
    "CYP2D6": 5.72
   },
   "CARISOPRODOL": {
    "CYP2C19": 5.06,
    "CYP2D6": 9.92
   },
   "FLURAZEPAM": {
    "CYP3A4": 6.26
   },
   "TEMAZEPAM": {
    "CYP2C19": 5.08
   },
   "ZOLPIDEM": {
    "CYP3A4": 5.11
   },
   "ESCITALOPRAM": {
    "CYP2C9": 5.5,
    "CYP2C19": 5.5
   },
   "AMITRIPTYLINE": {
    "CYP2D6": 5.1
   },
   "QUETIAPINE": {
    "CYP3A4": 5.11
   }
  },
  "population_frequencies": {
   "meta": {
    "query_date": "2026-12-14",
    "sources": {
     "CYP2B6_CYP2D6_CYP2C19": "CPIC official API (https://api.cpicpgx.org/v1/allele & /v1/diplotype; PharmGKB/ClinPGx-curated multi-study biogeographical allele frequency tables, Hardy-Weinberg equilibrium diplotype-to-phenotype derivation)",
     "UGT2B15": "NCBI dbSNP ALFA (PRJNA507278) via NCBI Variation API (https://api.ncbi.nlm.nih.gov/variation/v0/refsnp/1902023/frequency); rs1902023 GRCh38 ref=A (coding c.253T, p.Tyr85 = UGT2B15*2) vs alt=C (coding c.253G, p.Asp85 = UGT2B15*1)"
    },
    "populations_reported": [
     "East Asian",
     "European",
     "Sub-Saharan African",
     "African American/Afro-Caribbean"
    ],
    "note": "CPIC distinguishes Sub-Saharan African and African American/Afro-Caribbean; both are reported. NCBI ALFA reports East Asian (SAMN10492697), European (SAMN10492695), and African (SAMN10492703)."
   },
   "genes": {
    "CYP2B6": {
     "key_allele_frequencies": {
      "*1": {
       "clinical_function": "Normal function",
       "activity_value": null,
       "frequencies": {
        "East Asian": 0.64,
        "European": 0.4907,
        "Sub-Saharan African": 0.3147,
        "African American/Afro-Caribbean": 0.4135
       }
      },
      "*4": {
       "clinical_function": "Increased function",
       "activity_value": null,
       "frequencies": {
        "East Asian": 0.0842,
        "European": 0.0409,
        "Sub-Saharan African": 0.0,
        "African American/Afro-Caribbean": 0.0103
       }
      },
      "*6": {
       "clinical_function": "Decreased function",
       "activity_value": null,
       "frequencies": {
        "East Asian": 0.1745,
        "European": 0.233,
        "Sub-Saharan African": 0.3749,
        "African American/Afro-Caribbean": 0.317
       }
      },
      "*9": {
       "clinical_function": "Decreased function",
       "activity_value": null,
       "frequencies": {
        "East Asian": 0.0344,
        "European": 0.0147,
        "Sub-Saharan African": null,
        "African American/Afro-Caribbean": 0.0465
       }
      },
      "*18": {
       "clinical_function": "No function",
       "activity_value": null,
       "frequencies": {
        "East Asian": 0.0,
        "European": 0.0,
        "Sub-Saharan African": 0.0577,
        "African American/Afro-Caribbean": 0.033
       }
      }
     },
     "phenotype_frequencies_hwe": {
      "East Asian": {
       "Indeterminate": 0.02,
       "Intermediate Metabolizer": 0.3263,
       "Normal Metabolizer": 0.4856,
       "Poor Metabolizer": 0.0436,
       "Rapid Metabolizer": 0.1173,
       "Ultrarapid Metabolizer": 0.0071,
       "PM_total": 0.0436,
       "IM_total": 0.3263,
       "PM_plus_IM": 0.3699,
       "star6_star6_hwe": 0.0304
      },
      "European": {
       "Indeterminate": 0.0615,
       "Intermediate Metabolizer": 0.3795,
       "Normal Metabolizer": 0.4295,
       "Poor Metabolizer": 0.0743,
       "Rapid Metabolizer": 0.0536,
       "Ultrarapid Metabolizer": 0.0017,
       "PM_total": 0.0743,
       "IM_total": 0.3795,
       "PM_plus_IM": 0.4538,
       "star6_star6_hwe": 0.0543
      },
      "Sub-Saharan African": {
       "Indeterminate": 0.2521,
       "Intermediate Metabolizer": 0.3681,
       "Normal Metabolizer": 0.1431,
       "Poor Metabolizer": 0.2367,
       "PM_total": 0.2367,
       "IM_total": 0.3681,
       "PM_plus_IM": 0.6048,
       "star6_star6_hwe": 0.1405
      },
      "African American/Afro-Caribbean": {
       "Indeterminate": 0.0312,
       "Intermediate Metabolizer": 0.4661,
       "Normal Metabolizer": 0.3336,
       "Poor Metabolizer": 0.1571,
       "Rapid Metabolizer": 0.0119,
       "Ultrarapid Metabolizer": 0.0001,
       "PM_total": 0.1571,
       "IM_total": 0.4661,
       "PM_plus_IM": 0.6232,
       "star6_star6_hwe": 0.1005
      }
     }
    },
    "CYP2D6": {
     "key_allele_frequencies": {
      "*1": {
       "clinical_function": "Normal function",
       "activity_value": "1.0",
       "frequencies": {
        "East Asian": 0.2535,
        "European": 0.285,
        "Sub-Saharan African": 0.1568,
        "African American/Afro-Caribbean": 0.2112
       }
      },
      "*2": {
       "clinical_function": "Normal function",
       "activity_value": "1.0",
       "frequencies": {
        "East Asian": 0.1192,
        "European": 0.1854,
        "Sub-Saharan African": 0.1739,
        "African American/Afro-Caribbean": 0.1547
       }
      },
      "*4": {
       "clinical_function": "No function",
       "activity_value": "0.0",
       "frequencies": {
        "East Asian": 0.0053,
        "European": 0.1848,
        "Sub-Saharan African": 0.0287,
        "African American/Afro-Caribbean": 0.0481
       }
      },
      "*5": {
       "clinical_function": "No function",
       "activity_value": "0.0",
       "frequencies": {
        "East Asian": 0.0482,
        "European": 0.0295,
        "Sub-Saharan African": 0.0622,
        "African American/Afro-Caribbean": 0.0542
       }
      },
      "*10": {
       "clinical_function": "Decreased function",
       "activity_value": "0.25",
       "frequencies": {
        "East Asian": 0.4284,
        "European": 0.0157,
        "Sub-Saharan African": 0.0486,
        "African American/Afro-Caribbean": 0.0382
       }
      },
      "*17": {
       "clinical_function": "Decreased function",
       "activity_value": "0.5",
       "frequencies": {
        "East Asian": 0.0001,
        "European": 0.0039,
        "Sub-Saharan African": 0.1936,
        "African American/Afro-Caribbean": 0.1688
       }
      },
      "*29": {
       "clinical_function": "Decreased function",
       "activity_value": "0.5",
       "frequencies": {
        "East Asian": 0.0001,
        "European": 0.001,
        "Sub-Saharan African": 0.1083,
        "African American/Afro-Caribbean": 0.0874
       }
      },
      "*41": {
       "clinical_function": "Decreased function",
       "activity_value": "0.25",
       "frequencies": {
        "East Asian": 0.0232,
        "European": 0.0924,
        "Sub-Saharan African": 0.0449,
        "African American/Afro-Caribbean": 0.0371
       }
      }
     },
     "phenotype_frequencies_hwe": {
      "East Asian": {
       "Indeterminate": 0.0687,
       "Intermediate Metabolizer": 0.3847,
       "Normal Metabolizer": 0.5318,
       "Poor Metabolizer": 0.0081,
       "Ultrarapid Metabolizer": 0.0066,
       "PM_total": 0.0081,
       "IM_total": 0.3847,
       "PM_plus_IM": 0.3929
      },
      "European": {
       "Indeterminate": 0.0406,
       "Intermediate Metabolizer": 0.3825,
       "Normal Metabolizer": 0.4919,
       "Poor Metabolizer": 0.065,
       "Ultrarapid Metabolizer": 0.02,
       "PM_total": 0.065,
       "IM_total": 0.3825,
       "PM_plus_IM": 0.4476
      },
      "Sub-Saharan African": {
       "Indeterminate": 0.0996,
       "Intermediate Metabolizer": 0.381,
       "Normal Metabolizer": 0.4635,
       "Poor Metabolizer": 0.0204,
       "Ultrarapid Metabolizer": 0.0354,
       "PM_total": 0.0204,
       "IM_total": 0.381,
       "PM_plus_IM": 0.4014
      },
      "African American/Afro-Caribbean": {
       "Indeterminate": 0.0389,
       "Intermediate Metabolizer": 0.3589,
       "Normal Metabolizer": 0.5379,
       "Poor Metabolizer": 0.0235,
       "Ultrarapid Metabolizer": 0.0408,
       "PM_total": 0.0235,
       "IM_total": 0.3589,
       "PM_plus_IM": 0.3824
      }
     }
    },
    "CYP2C19": {
     "key_allele_frequencies": {
      "*1": {
       "clinical_function": "Normal function",
       "activity_value": null,
       "frequencies": {
        "East Asian": 0.5955,
        "European": 0.6251,
        "Sub-Saharan African": 0.5515,
        "African American/Afro-Caribbean": 0.5468
       }
      },
      "*2": {
       "clinical_function": "No function",
       "activity_value": null,
       "frequencies": {
        "East Asian": 0.2835,
        "European": 0.1469,
        "Sub-Saharan African": 0.1568,
        "African American/Afro-Caribbean": 0.1815
       }
      },
      "*3": {
       "clinical_function": "No function",
       "activity_value": null,
       "frequencies": {
        "East Asian": 0.0725,
        "European": 0.0016,
        "Sub-Saharan African": 0.0027,
        "African American/Afro-Caribbean": 0.0028
       }
      },
      "*17": {
       "clinical_function": "Increased function",
       "activity_value": null,
       "frequencies": {
        "East Asian": 0.0205,
        "European": 0.2154,
        "Sub-Saharan African": 0.1733,
        "African American/Afro-Caribbean": 0.2072
       }
      }
     },
     "phenotype_frequencies_hwe": {
      "East Asian": {
       "Indeterminate": 0.0034,
       "Intermediate Metabolizer": 0.4593,
       "Likely Intermediate Metabolizer": 0.0008,
       "Likely Poor Metabolizer": 0.0004,
       "Normal Metabolizer": 0.3806,
       "Poor Metabolizer": 0.1298,
       "Rapid Metabolizer": 0.0253,
       "Ultrarapid Metabolizer": 0.0004,
       "PM_total": 0.1302,
       "IM_total": 0.4601,
       "PM_plus_IM": 0.5903
      },
      "European": {
       "Intermediate Metabolizer": 0.2611,
       "Likely Intermediate Metabolizer": 0.0011,
       "Likely Poor Metabolizer": 0.0002,
       "Normal Metabolizer": 0.3961,
       "Poor Metabolizer": 0.0239,
       "Rapid Metabolizer": 0.2712,
       "Ultrarapid Metabolizer": 0.0464,
       "PM_total": 0.0241,
       "IM_total": 0.2622,
       "PM_plus_IM": 0.2863
      },
      "Sub-Saharan African": {
       "Intermediate Metabolizer": 0.2995,
       "Likely Intermediate Metabolizer": 0.0429,
       "Likely Poor Metabolizer": 0.0103,
       "Normal Metabolizer": 0.3698,
       "Poor Metabolizer": 0.0367,
       "Rapid Metabolizer": 0.2108,
       "Ultrarapid Metabolizer": 0.03,
       "PM_total": 0.047,
       "IM_total": 0.3423,
       "PM_plus_IM": 0.3894
      },
      "African American/Afro-Caribbean": {
       "Indeterminate": 0.0022,
       "Intermediate Metabolizer": 0.314,
       "Likely Intermediate Metabolizer": 0.0278,
       "Likely Poor Metabolizer": 0.0071,
       "Normal Metabolizer": 0.3281,
       "Poor Metabolizer": 0.0405,
       "Rapid Metabolizer": 0.2374,
       "Ultrarapid Metabolizer": 0.0429,
       "PM_total": 0.0476,
       "IM_total": 0.3418,
       "PM_plus_IM": 0.3894
      }
     }
    },
    "UGT2B15": {
     "rsid": "rs1902023",
     "hgvs_coding": "NM_001076.4:c.253T>G (p.Tyr85Asp); GRCh38 ref A = *2 (Tyr85, reduced lorazepam clearance), alt C = *1 (Asp85)",
     "populations": {
      "East Asian": {
       "biosample": "SAMN10492697",
       "n_alleles": 5592,
       "star2_allele_freq": 0.4676,
       "star1_allele_freq": 0.5324,
       "star2_star2_homozygote_hwe": 0.2187,
       "star1_star2_heterozygote_hwe": 0.4979
      },
      "European": {
       "biosample": "SAMN10492695",
       "n_alleles": 249264,
       "star2_allele_freq": 0.5253,
       "star1_allele_freq": 0.4747,
       "star2_star2_homozygote_hwe": 0.2759,
       "star1_star2_heterozygote_hwe": 0.4987
      },
      "African": {
       "biosample": "SAMN10492703",
       "n_alleles": 39366,
       "star2_allele_freq": 0.416,
       "star1_allele_freq": 0.584,
       "star2_star2_homozygote_hwe": 0.173,
       "star1_star2_heterozygote_hwe": 0.4859
      },
      "African American": {
       "biosample": "SAMN10492698",
       "n_alleles": 37888,
       "star2_allele_freq": 0.4156,
       "star1_allele_freq": 0.5844,
       "star2_star2_homozygote_hwe": 0.1728,
       "star1_star2_heterozygote_hwe": 0.4858
      },
      "Total": {
       "biosample": "SAMN10492705",
       "n_alleles": 327010,
       "star2_allele_freq": 0.5077,
       "star1_allele_freq": 0.4923,
       "star2_star2_homozygote_hwe": 0.2577,
       "star1_star2_heterozygote_hwe": 0.4999
      }
     }
    }
   }
  },
  "phenoconversion_cells_detail": [
   {
    "pair": "METHADONE + FLUOXETINE",
    "drug": "METHADONE",
    "pharmacogene": "CYP2D6",
    "genetic_phenotype": "IM",
    "functional_phenotype_after_co_exposure": "PM",
    "clinpgx_best_evidence_level": "3",
    "n_allele_annotation_rows": 4
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "drug": "METHADONE",
    "pharmacogene": "CYP2D6",
    "genetic_phenotype": "NM",
    "functional_phenotype_after_co_exposure": "PM",
    "clinpgx_best_evidence_level": "3",
    "n_allele_annotation_rows": 4
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "drug": "METHADONE",
    "pharmacogene": "CYP2D6",
    "genetic_phenotype": "UM",
    "functional_phenotype_after_co_exposure": "IM",
    "clinpgx_best_evidence_level": "3",
    "n_allele_annotation_rows": 4
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "drug": "METHADONE",
    "pharmacogene": "CYP2C19",
    "genetic_phenotype": "IM",
    "functional_phenotype_after_co_exposure": "PM",
    "clinpgx_best_evidence_level": "4",
    "n_allele_annotation_rows": 1
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "drug": "METHADONE",
    "pharmacogene": "CYP2C19",
    "genetic_phenotype": "NM",
    "functional_phenotype_after_co_exposure": "PM",
    "clinpgx_best_evidence_level": "4",
    "n_allele_annotation_rows": 1
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "drug": "METHADONE",
    "pharmacogene": "CYP2C19",
    "genetic_phenotype": "UM",
    "functional_phenotype_after_co_exposure": "IM",
    "clinpgx_best_evidence_level": "4",
    "n_allele_annotation_rows": 1
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "drug": "METHADONE",
    "pharmacogene": "CYP3A4",
    "genetic_phenotype": "IM",
    "functional_phenotype_after_co_exposure": "PM",
    "clinpgx_best_evidence_level": "3",
    "n_allele_annotation_rows": 5
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "drug": "METHADONE",
    "pharmacogene": "CYP3A4",
    "genetic_phenotype": "NM",
    "functional_phenotype_after_co_exposure": "PM",
    "clinpgx_best_evidence_level": "3",
    "n_allele_annotation_rows": 5
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "drug": "METHADONE",
    "pharmacogene": "CYP3A4",
    "genetic_phenotype": "UM",
    "functional_phenotype_after_co_exposure": "IM",
    "clinpgx_best_evidence_level": "3",
    "n_allele_annotation_rows": 5
   }
  ]
 },
 "psych_enrichment": {
  "meta": {
   "background_protein_coding_genes": 19500,
   "test": "one-sided Fisher exact, Benjamini-Hochberg FDR",
   "caveat": "Open Targets association lists were fetched as the top 1500 targets per disease, so K is a truncated lower bound; this makes the enrichment test conservative in K but inflates it if the network genes are themselves top-ranked."
  },
  "results": [
   {
    "disease": "MDD",
    "network_genes": 57,
    "disease_genes_score_ge_0.3": 317,
    "overlap": 19,
    "expected_overlap": 0.93,
    "odds_ratio": 32.122,
    "p_value": 2.1717135929854688e-20,
    "overlap_genes": "CHRM1|CHRNA4|DRD1|DRD2|DRD3|HRH1|HTR1A|HTR2A|HTR2C|MAOA|MAOB|OPRD1|OPRK1|OPRM1|SIGMAR1|SLC18A2|SLC6A2|SLC6A3|SLC6A4",
    "fdr_bh": 2.1717135929854687e-19,
    "neg_log10_fdr": 18.663197450348207,
    "significant_fdr_0.05": true
   },
   {
    "disease": "Bipolar disorder",
    "network_genes": 57,
    "disease_genes_score_ge_0.3": 168,
    "overlap": 15,
    "expected_overlap": 0.49,
    "odds_ratio": 45.028,
    "p_value": 9.132769660420079e-19,
    "overlap_genes": "CHRM1|CNR1|DRD2|DRD3|HTR1A|HTR2A|HTR2C|OPRD1|OPRK1|OPRM1|SIGMAR1|SLC18A2|SLC6A2|SLC6A3|SLC6A4",
    "fdr_bh": 4.5663848302100394e-18,
    "neg_log10_fdr": 17.340427491314006,
    "significant_fdr_0.05": true
   },
   {
    "disease": "Pain",
    "network_genes": 57,
    "disease_genes_score_ge_0.3": 286,
    "overlap": 16,
    "expected_overlap": 0.84,
    "odds_ratio": 27.712,
    "p_value": 1.0169430851938916e-16,
    "overlap_genes": "CNR1|CYP2D6|DRD2|DRD3|HRH1|HTR1A|HTR2A|HTR2C|OPRD1|OPRK1|OPRM1|SIGMAR1|SLC6A2|SLC6A3|SLC6A4|TNF",
    "fdr_bh": 3.389810283979638e-16,
    "neg_log10_fdr": 15.469824607084925,
    "significant_fdr_0.05": true
   },
   {
    "disease": "Schizophrenia",
    "network_genes": 57,
    "disease_genes_score_ge_0.3": 350,
    "overlap": 16,
    "expected_overlap": 1.02,
    "odds_ratio": 22.327,
    "p_value": 2.4501230042368685e-15,
    "overlap_genes": "CHRM1|CHRNA4|CNR1|DRD1|DRD2|DRD3|HTR1A|HTR2A|HTR2C|OPRD1|OPRK1|OPRM1|SLC18A2|SLC6A2|SLC6A3|SLC6A4",
    "fdr_bh": 6.125307510592172e-15,
    "neg_log10_fdr": 14.212872103404095,
    "significant_fdr_0.05": true
   },
   {
    "disease": "Respiratory depression",
    "network_genes": 57,
    "disease_genes_score_ge_0.3": 3,
    "overlap": 3,
    "expected_overlap": 0.01,
    "odds_ratio": NaN,
    "p_value": 2.3680373905561214e-08,
    "overlap_genes": "OPRD1|OPRK1|OPRM1",
    "fdr_bh": 4.736074781112243e-08,
    "neg_log10_fdr": 7.324581448859462,
    "significant_fdr_0.05": true
   },
   {
    "disease": "Opioid use disorder",
    "network_genes": 57,
    "disease_genes_score_ge_0.3": 13,
    "overlap": 4,
    "expected_overlap": 0.04,
    "odds_ratio": 162.969,
    "p_value": 4.598459853650973e-08,
    "overlap_genes": "CNR1|OPRD1|OPRK1|OPRM1",
    "fdr_bh": 7.664099756084956e-08,
    "neg_log10_fdr": 7.115538851106537,
    "significant_fdr_0.05": true
   },
   {
    "disease": "Peripheral nervous system disorder",
    "network_genes": 57,
    "disease_genes_score_ge_0.3": 746,
    "overlap": 11,
    "expected_overlap": 2.18,
    "odds_ratio": 6.087,
    "p_value": 8.821402548784314e-06,
    "overlap_genes": "HRH1|HTR1A|KCNH2|OPRD1|OPRK1|OPRM1|SIGMAR1|SLC6A2|SLC6A3|SLC6A4|TH",
    "fdr_bh": 1.2602003641120448e-05,
    "neg_log10_fdr": 4.899560399239358,
    "significant_fdr_0.05": true
   },
   {
    "disease": "ADHD",
    "network_genes": 57,
    "disease_genes_score_ge_0.3": 275,
    "overlap": 7,
    "expected_overlap": 0.8,
    "odds_ratio": 10.017,
    "p_value": 1.4878435465544768e-05,
    "overlap_genes": "ADAM15|DRD2|HTR2A|SLC18A2|SLC6A2|SLC6A3|SLC6A4",
    "fdr_bh": 1.859804433193096e-05,
    "neg_log10_fdr": 4.730532721400632,
    "significant_fdr_0.05": true
   },
   {
    "disease": "Neuropathic pain",
    "network_genes": 57,
    "disease_genes_score_ge_0.3": 54,
    "overlap": 4,
    "expected_overlap": 0.16,
    "odds_ratio": 29.272,
    "p_value": 1.860486699768083e-05,
    "overlap_genes": "CNR1|OPRM1|SLC6A2|SLC6A4",
    "fdr_bh": 2.067207444186759e-05,
    "neg_log10_fdr": 4.684615939751471,
    "significant_fdr_0.05": true
   },
   {
    "disease": "Substance use disorder",
    "network_genes": 57,
    "disease_genes_score_ge_0.3": 121,
    "overlap": 2,
    "expected_overlap": 0.35,
    "odds_ratio": 5.905,
    "p_value": 0.04884654588447478,
    "overlap_genes": "ADAM15|OPRM1",
    "fdr_bh": 0.04884654588447478,
    "neg_log10_fdr": 1.3111661413894264,
    "significant_fdr_0.05": true
   }
  ],
  "background_sensitivity": {
   "source": "experiment/08_leakage_degree_audit.py; refit of the shipped Fisher test on the already-collected tables, no new data",
   "design": "refit the one-sided Fisher enrichment with the pre-declared CNS/PK panel as the background universe instead of the 19,500 protein-coding genes",
   "n_network_genes": 57,
   "n_network_genes_from_predeclared_panel": 46,
   "pct_network_genes_from_panel": 80.7,
   "panel_size": 63,
   "n_significant_panel_background": 0,
   "n_diseases": 10,
   "per_disease": [
    {
     "disease": "MDD",
     "disease_class": "central (psychiatric)",
     "n_network_genes": 57,
     "overlap_19500_background": 19,
     "disease_genes_score_ge_cut": 317,
     "n_network_genes_in_panel": 46,
     "overlap_panel_background": 19,
     "disease_genes_in_panel": 29,
     "odds_ratio_19500_background": 32.122,
     "p_value_19500_background": 2.1717135929854688e-20,
     "odds_ratio_panel_background": 0.493,
     "p_value_panel_background": 0.9362001737150774,
     "significant_panel_background_0.05": false
    },
    {
     "disease": "Bipolar disorder",
     "disease_class": "central (psychiatric)",
     "n_network_genes": 57,
     "overlap_19500_background": 15,
     "disease_genes_score_ge_cut": 168,
     "n_network_genes_in_panel": 46,
     "overlap_panel_background": 15,
     "disease_genes_in_panel": 23,
     "odds_ratio_19500_background": 45.028,
     "p_value_19500_background": 9.132769660420079e-19,
     "odds_ratio_panel_background": 0.544,
     "p_value_panel_background": 0.9107898074670397,
     "significant_panel_background_0.05": false
    },
    {
     "disease": "Pain",
     "disease_class": "nociceptive (central + peripheral)",
     "n_network_genes": 57,
     "overlap_19500_background": 16,
     "disease_genes_score_ge_cut": 286,
     "n_network_genes_in_panel": 46,
     "overlap_panel_background": 16,
     "disease_genes_in_panel": 25,
     "odds_ratio_19500_background": 27.712,
     "p_value_19500_background": 1.0169430851938916e-16,
     "odds_ratio_panel_background": 0.474,
     "p_value_panel_background": 0.9441327402589635,
     "significant_panel_background_0.05": false
    },
    {
     "disease": "Schizophrenia",
     "disease_class": "central (psychiatric)",
     "n_network_genes": 57,
     "overlap_19500_background": 16,
     "disease_genes_score_ge_cut": 350,
     "n_network_genes_in_panel": 46,
     "overlap_panel_background": 16,
     "disease_genes_in_panel": 21,
     "odds_ratio_19500_background": 22.327,
     "p_value_19500_background": 2.4501230042368685e-15,
     "odds_ratio_panel_background": 1.28,
     "p_value_panel_background": 0.46647540231649254,
     "significant_panel_background_0.05": false
    },
    {
     "disease": "Respiratory depression",
     "disease_class": "central (brainstem depressant endpoint)",
     "n_network_genes": 57,
     "overlap_19500_background": 3,
     "disease_genes_score_ge_cut": 3,
     "n_network_genes_in_panel": 46,
     "overlap_panel_background": 3,
     "disease_genes_in_panel": 3,
     "odds_ratio_19500_background": null,
     "p_value_19500_background": 2.3680373905561214e-08,
     "odds_ratio_panel_background": null,
     "p_value_panel_background": 0.382261841807056,
     "significant_panel_background_0.05": false
    },
    {
     "disease": "Opioid use disorder",
     "disease_class": "central (addiction)",
     "n_network_genes": 57,
     "overlap_19500_background": 4,
     "disease_genes_score_ge_cut": 13,
     "n_network_genes_in_panel": 46,
     "overlap_panel_background": 4,
     "disease_genes_in_panel": 4,
     "odds_ratio_19500_background": 162.969,
     "p_value_19500_background": 4.598459853650973e-08,
     "odds_ratio_panel_background": null,
     "p_value_panel_background": 0.2739543199617234,
     "significant_panel_background_0.05": false
    },
    {
     "disease": "Peripheral nervous system disorder",
     "disease_class": "peripheral",
     "n_network_genes": 57,
     "overlap_19500_background": 11,
     "disease_genes_score_ge_cut": 746,
     "n_network_genes_in_panel": 46,
     "overlap_panel_background": 11,
     "disease_genes_in_panel": 14,
     "odds_ratio_19500_background": 6.087,
     "p_value_19500_background": 8.821402548784314e-06,
     "odds_ratio_panel_background": 1.467,
     "p_value_panel_background": 0.43687281706233044,
     "significant_panel_background_0.05": false
    },
    {
     "disease": "ADHD",
     "disease_class": "central (psychiatric)",
     "n_network_genes": 57,
     "overlap_19500_background": 7,
     "disease_genes_score_ge_cut": 275,
     "n_network_genes_in_panel": 46,
     "overlap_panel_background": 6,
     "disease_genes_in_panel": 12,
     "odds_ratio_19500_background": 10.017,
     "p_value_19500_background": 1.4878435465544768e-05,
     "odds_ratio_panel_background": 0.275,
     "p_value_panel_background": 0.9883769686079049,
     "significant_panel_background_0.05": false
    },
    {
     "disease": "Neuropathic pain",
     "disease_class": "nociceptive (peripheral)",
     "n_network_genes": 57,
     "overlap_19500_background": 4,
     "disease_genes_score_ge_cut": 54,
     "n_network_genes_in_panel": 46,
     "overlap_panel_background": 4,
     "disease_genes_in_panel": 6,
     "odds_ratio_19500_background": 29.272,
     "p_value_19500_background": 1.860486699768083e-05,
     "odds_ratio_panel_background": 0.714,
     "p_value_panel_background": 0.8074527384961844,
     "significant_panel_background_0.05": false
    },
    {
     "disease": "Substance use disorder",
     "disease_class": "central (addiction)",
     "n_network_genes": 57,
     "overlap_19500_background": 2,
     "disease_genes_score_ge_cut": 121,
     "n_network_genes_in_panel": 46,
     "overlap_panel_background": 1,
     "disease_genes_in_panel": 2,
     "odds_ratio_19500_background": 5.905,
     "p_value_19500_background": 0.04884654588447478,
     "odds_ratio_panel_background": 0.356,
     "p_value_panel_background": 0.9303635432667691,
     "significant_panel_background_0.05": false
    }
   ],
   "reading": "46 of the 57 network genes (80.7%) are members of the pharmacologically pre-declared CNS/PK panel, so the 19,500-gene background makes the nervous-system overlap look far rarer than it is and every odds ratio is an over-estimate; against the panel background 0 of the 10 disease terms stays significant at 0.05, and the enrichment must be read as a consistency check on a deliberately CNS-weighted panel, not as a discovery"
  }
 },
 "clinicaltrials_audit": {
  "n_trials": 695,
  "n_excluding_opioid_or_benzo_couse": 292,
  "pct_excluding_couse": 42.0,
  "n_excluding_suicidality": 262
 },
 "faers_primary_metric": "class-restricted ROR [95% CI] + all-reports ROR [95% CI] + absolute reporting rates f11/f10/f01/f00",
 "faers_omega_validation": {
  "omega_status": "validated_both_universes",
  "formula": "Noren et al. 2008; g11 = 1 - 1/(max(r00,r10) + max(r00,r01) - r00 + 1) over the four mutually exclusive drug-exposure strata; E111 = g11 * n11_tot",
  "negative_control": "rash",
  "criterion": "Omega025 <= 0 for the inert control",
  "by_universe": {
   "all reports": {
    "n_rows": 4,
    "n_pass_omega025_le0": 4,
    "all_pass": true,
    "pairs_failing": [],
    "omega_025_values": {
     "FENTANYL + BUPRENORPHINE": -2.836,
     "METHADONE + FLUOXETINE": -0.983,
     "FENTANYL + LORAZEPAM": -0.696,
     "PHENTERMINE + FLUVOXAMINE": -10.495
    }
   },
   "class-restricted": {
    "n_rows": 3,
    "n_pass_omega025_le0": 3,
    "all_pass": true,
    "pairs_failing": [],
    "omega_025_values": {
     "FENTANYL + BUPRENORPHINE": -2.788,
     "METHADONE + FLUOXETINE": -2.577,
     "FENTANYL + LORAZEPAM": -1.825
    }
   }
  },
  "invariants_asserted": "g11 >= f00, g11 >= f10, g11 >= f01 (tol 1e-12), asserted on every computed row",
  "n_rows_invariants_ok": 14,
  "n_rows_not_estimable": 2,
  "interpretation": "The rash negative control (Omega025 <= 0) passes on 4/4 estimable pairs in the all reports universe; 3/3 estimable pairs in the class-restricted universe. The class-restricted column is the licensed comparison: in the all-reports universe the control is contaminated by indication and co-reporting channelling, so Omega there is read only alongside its class-restricted value. A pair with no co-exposed reports in a universe has no estimable Omega there and is excluded from that universe's denominator rather than counted as a pass."
 },
 "gtex": {
  "stats": {
   "pk_genes_liver_enriched": 11,
   "pk_genes_total": 12,
   "pd_genes_cns_enriched": 34,
   "pd_genes_total": 51,
   "abcb1_call": "CNS-enriched"
  },
  "heart_lv_summary": {
   "tissue": "Heart_Left_Ventricle",
   "kcnh2_heart_lv_tpm": 26.58,
   "kcnh2_liver_tpm": 0.13,
   "kcnh2_cns_max_tpm": 71.03,
   "abcb1_heart_lv_tpm": 1.48,
   "adra1a_heart_lv_tpm": 2.27,
   "pk_median_heart_lv_tpm": 0.03,
   "pd_median_heart_lv_tpm": 0.1
  },
  "exception_rows": [
   {
    "gene_symbol": "ABCB1",
    "gene_class": "PK",
    "liver_tpm": 7.279,
    "cns_max_tpm": 15.718,
    "log2_liver_over_cns": -1.11,
    "spatial_call": "CNS-enriched"
   },
   {
    "gene_symbol": "ADRA1A",
    "gene_class": "PD",
    "liver_tpm": 14.138,
    "cns_max_tpm": 1.343,
    "log2_liver_over_cns": 3.386,
    "spatial_call": "liver-enriched"
   },
   {
    "gene_symbol": "CHRNA4",
    "gene_class": "PD",
    "liver_tpm": 24.858,
    "cns_max_tpm": 8.127,
    "log2_liver_over_cns": 1.612,
    "spatial_call": "liver-enriched"
   },
   {
    "gene_symbol": "COMT",
    "gene_class": "PD",
    "liver_tpm": 42.684,
    "cns_max_tpm": 56.199,
    "log2_liver_over_cns": -0.397,
    "spatial_call": "shared/low"
   },
   {
    "gene_symbol": "DDIT3",
    "gene_class": "PD",
    "liver_tpm": 40.594,
    "cns_max_tpm": 62.832,
    "log2_liver_over_cns": -0.63,
    "spatial_call": "shared/low"
   },
   {
    "gene_symbol": "FOS",
    "gene_class": "PD",
    "liver_tpm": 69.419,
    "cns_max_tpm": 123.343,
    "log2_liver_over_cns": -0.829,
    "spatial_call": "shared/low"
   }
  ],
  "other_non_conforming_genes": [
   "HMOX1",
   "HSPA5",
   "JUN",
   "MAOA",
   "MAOB",
   "NR4A1",
   "SIGMAR1",
   "SLC6A2",
   "SOD1",
   "SOD2",
   "TAAR1",
   "TNF"
  ]
 },
 "limitations": [
  "Open Targets association lists truncated to the top 1500 targets per disease.",
  "FAERS is a spontaneous-reporting system: counts are reports, not patients; co-reporting and notoriety bias are not removable by disproportionality alone.",
  "Rodent GEO signals are Tier 3 extrapolations even after 1:1 ortholog mapping.",
  "Network convergence scores are Tier 4 computational hypotheses requiring experimental testing, not clinical guidance.",
  "BindingDB legacy axis2 SOAP bridge returned HTTP 404 and was recovered via the official REST endpoint (/rest/getLigandsByUniprots, 78,738 target-level rows across 10 UniProt targets, 22/22 databases usable (including TWOSIDES)); compound-level scoring edges remain anchored to ChEMBL + PubChem BioAssay.",
  "Two portfolio roles are declared overrides rather than pure argmax picks (role_focus2 and role_comparator3); both displaced pairs are retained in the portfolio record under caveat * keys with their exclusion reason, so the substitution is auditable and nothing was deleted.",
  "Transcriptomic antagonism calls from non-neural cancer lines (A549, VCAP, MCF7) are retired as a selection criterion; the class label is still computed but no longer picks a portfolio role.",
  "Omega is reported only where the four mutually exclusive exposure strata are all non-empty and non-degenerate, and only the universe in which the rash negative control passes Omega025 <= 0 should be read."
 ],
 "robustness": {
  "weight_sensitivity": {
   "source": "experiment/06_sensitivity_and_benchmark_analyses.py (A1)",
   "baseline_weights": {
    "S_PK": 0.25,
    "S_PD_AOP": 0.3,
    "S_TX": 0.2,
    "S_ClinPGx": 0.25
   },
   "n_models": 20,
   "n_loao": 4,
   "n_grid": 16,
   "recompute_check_spearman": 0.999978,
   "spearman_min": 0.8672,
   "spearman_max": 0.9989,
   "spearman_min_loao": 0.8672,
   "spearman_min_grid": 0.9782,
   "least_robust_model": "LOAO-S_PD_AOP",
   "focus_rank_excursion_all_models": {
    "FENTANYL + BUPRENORPHINE": {
     "shipped": 127,
     "min": 79,
     "max": 294,
     "span": 215
    },
    "METHADONE + FLUOXETINE": {
     "shipped": 3,
     "min": 1,
     "max": 17,
     "span": 16
    },
    "FENTANYL + LORAZEPAM": {
     "shipped": 1035,
     "min": 952,
     "max": 1191,
     "span": 239
    }
   },
   "focus_rank_excursion_grid_only": {
    "FENTANYL + BUPRENORPHINE": {
     "shipped": 127,
     "min": 88,
     "max": 204,
     "span": 116
    },
    "METHADONE + FLUOXETINE": {
     "shipped": 3,
     "min": 1,
     "max": 13,
     "span": 12
    },
    "FENTANYL + LORAZEPAM": {
     "shipped": 1035,
     "min": 1015,
     "max": 1055,
     "span": 40
    }
   },
   "focus_rank_excursion_loao_only": {
    "FENTANYL + BUPRENORPHINE": {
     "shipped": 127,
     "min": 79,
     "max": 294,
     "span": 215
    },
    "METHADONE + FLUOXETINE": {
     "shipped": 3,
     "min": 1,
     "max": 17,
     "span": 16
    },
    "FENTANYL + LORAZEPAM": {
     "shipped": 1035,
     "min": 952,
     "max": 1191,
     "span": 239
    }
   },
   "loao_models": [
    {
     "model": "LOAO-S_PK",
     "kind": "loao",
     "weights": {
      "S_PK": 0.0,
      "S_PD_AOP": 0.4,
      "S_TX": 0.2667,
      "S_ClinPGx": 0.3333
     },
     "spearman_vs_shipped": 0.9745,
     "kendall_free_top50_overlap": 33,
     "top50_jaccard": 0.4925,
     "focus_ranks": {
      "FENTANYL + BUPRENORPHINE": 83,
      "METHADONE + FLUOXETINE": 17,
      "FENTANYL + LORAZEPAM": 1025
     },
     "excluded_pair_rank": 3
    },
    {
     "model": "LOAO-S_PD_AOP",
     "kind": "loao",
     "weights": {
      "S_PK": 0.3571,
      "S_PD_AOP": 0.0,
      "S_TX": 0.2857,
      "S_ClinPGx": 0.3571
     },
     "spearman_vs_shipped": 0.8672,
     "kendall_free_top50_overlap": 28,
     "top50_jaccard": 0.3889,
     "focus_ranks": {
      "FENTANYL + BUPRENORPHINE": 259,
      "METHADONE + FLUOXETINE": 1,
      "FENTANYL + LORAZEPAM": 952
     },
     "excluded_pair_rank": 8
    },
    {
     "model": "LOAO-S_TX",
     "kind": "loao",
     "weights": {
      "S_PK": 0.3125,
      "S_PD_AOP": 0.375,
      "S_TX": 0.0,
      "S_ClinPGx": 0.3125
     },
     "spearman_vs_shipped": 0.9103,
     "kendall_free_top50_overlap": 36,
     "top50_jaccard": 0.5625,
     "focus_ranks": {
      "FENTANYL + BUPRENORPHINE": 79,
      "METHADONE + FLUOXETINE": 11,
      "FENTANYL + LORAZEPAM": 954
     },
     "excluded_pair_rank": 3
    },
    {
     "model": "LOAO-S_ClinPGx",
     "kind": "loao",
     "weights": {
      "S_PK": 0.3333,
      "S_PD_AOP": 0.4,
      "S_TX": 0.2667,
      "S_ClinPGx": 0.0
     },
     "spearman_vs_shipped": 0.9439,
     "kendall_free_top50_overlap": 39,
     "top50_jaccard": 0.6393,
     "focus_ranks": {
      "FENTANYL + BUPRENORPHINE": 294,
      "METHADONE + FLUOXETINE": 8,
      "FENTANYL + LORAZEPAM": 1191
     },
     "excluded_pair_rank": 1
    }
   ]
  },
  "pk_pd_quadrants": {
   "source": "experiment/06_sensitivity_and_benchmark_analyses.py (A2)",
   "n_pairs": 1261,
   "S_PD_AOP_median": 6.935,
   "counts_zero_split": {
    "Q1_PKpos_PDpos": 220,
    "Q2_PKzero_PDpos": 684,
    "Q3_PKpos_PDzero": 68,
    "Q4_PKzero_PDzero": 289
   },
   "counts_median_split": {
    "Q1_PKpos_PDhigh": 182,
    "Q2_PKzero_PDhigh": 447,
    "Q3_PKpos_PDlow": 106,
    "Q4_PKzero_PDlow": 526
   },
   "quadrant_profile_zero_split": {
    "Q1_PKpos_PDpos": {
     "n": 220,
     "mean_S_conv": 30.629,
     "median_rank": 173,
     "n_in_top50": 43
    },
    "Q2_PKzero_PDpos": {
     "n": 684,
     "mean_S_conv": 15.652,
     "median_rank": 605,
     "n_in_top50": 6
    },
    "Q3_PKpos_PDzero": {
     "n": 68,
     "mean_S_conv": 17.37,
     "median_rank": 552,
     "n_in_top50": 1
    },
    "Q4_PKzero_PDzero": {
     "n": 289,
     "mean_S_conv": 5.893,
     "median_rank": 1047,
     "n_in_top50": 0
    }
   },
   "top50_in_PK_and_PD_positive_quadrant": 43,
   "top50_share_of_Q1_pct": 86.0,
   "pair_locations": {
    "FENTANYL + BUPRENORPHINE": {
     "S_PK": 0.0,
     "S_PD_AOP": 49.018,
     "S_conv": 32.199,
     "rank": 127,
     "quadrant_median_split": "Q2_PKzero_PDhigh",
     "quadrant_zero_split": "Q2_PKzero_PDpos"
    },
    "METHADONE + FLUOXETINE": {
     "S_PK": 73.077,
     "S_PD_AOP": 39.156,
     "S_conv": 60.178,
     "rank": 3,
     "quadrant_median_split": "Q1_PKpos_PDhigh",
     "quadrant_zero_split": "Q1_PKpos_PDpos"
    },
    "FENTANYL + LORAZEPAM": {
     "S_PK": 0.0,
     "S_PD_AOP": 0.0,
     "S_conv": 4.598,
     "rank": 1033,
     "quadrant_median_split": "Q4_PKzero_PDlow",
     "quadrant_zero_split": "Q4_PKzero_PDzero"
    },
    "MDMA + FLUOXETINE": {
     "S_PK": 76.923,
     "S_PD_AOP": 94.612,
     "S_conv": 66.246,
     "rank": 1,
     "quadrant_median_split": "Q1_PKpos_PDhigh",
     "quadrant_zero_split": "Q1_PKpos_PDpos"
    }
   }
  },
  "methadone_partner_alternatives": {
   "source": "experiment/06_sensitivity_and_benchmark_analyses.py (A3)",
   "n_methadone_psych_partners": 14,
   "fluoxetine_reference": {
    "partner": "FLUOXETINE",
    "rank": 3,
    "S_PK": 73.077,
    "S_PD_AOP": 39.156,
    "S_TX": 52.31,
    "S_ClinPGx": 78.797,
    "S_conv": 60.178,
    "shared_pgx_genes": 3,
    "shared_pgx_gene_list": "ABCB1|CYP2D6|SLC6A4",
    "has_cyp_pk_edge": true,
    "interaction_class": "Strong"
   },
   "n_lower_on_PK_PD_and_PGx": 1,
   "n_PK_free_partners": 0,
   "pct_PK_free": 0.0,
   "lowest_burden_alternative": {
    "partner": "ESCITALOPRAM",
    "rank": 168,
    "S_PK": 15.385,
    "S_PD_AOP": 34.088,
    "S_TX": 7.473,
    "S_ClinPGx": 57.469,
    "S_conv": 29.934,
    "shared_pgx_genes": 3,
    "shared_pgx_gene_list": "CYP2C19|CYP2D6|SLC6A4",
    "has_cyp_pk_edge": true,
    "interaction_class": "Strong"
   },
   "escitalopram": {
    "partner": "ESCITALOPRAM",
    "rank": 168,
    "S_PK": 15.385,
    "S_PD_AOP": 34.088,
    "S_TX": 7.473,
    "S_ClinPGx": 57.469,
    "S_conv": 29.934,
    "shared_pgx_genes": 3,
    "shared_pgx_gene_list": "CYP2C19|CYP2D6|SLC6A4",
    "has_cyp_pk_edge": true,
    "interaction_class": "Strong"
   },
   "sertraline": {
    "partner": "SERTRALINE",
    "rank": 4,
    "S_PK": 73.077,
    "S_PD_AOP": 47.402,
    "S_TX": 12.455,
    "S_ClinPGx": 97.199,
    "S_conv": 59.28,
    "shared_pgx_genes": 5,
    "shared_pgx_gene_list": "ABCB1|CYP2B6|CYP2C19|CYP2D6|SLC6A4",
    "has_cyp_pk_edge": true,
    "interaction_class": "Strong"
   },
   "S_conv_drop_vs_fluoxetine": 30.244,
   "rank_drop_vs_fluoxetine": 165
  },
  "methadone_escitalopram_contrast": {
   "source": "experiment/07_methadone_escitalopram_contrast.py; scores from the frozen 1261-pair table, edges from chem_target_edges.csv, ClinPGx from clinpgx_annotations.csv, FAERS re-queried on 2026-12-14",
   "role": "METHADONE-track low-burden contrast, symmetric to FENTANYL + LORAZEPAM in the FENTANYL track",
   "fluoxetine": {
    "rank": 3,
    "S_PK": 73.077,
    "S_PD_AOP": 39.156,
    "S_TX": 52.31,
    "S_ClinPGx": 78.797,
    "S_conv": 60.178,
    "interaction_class": "Strong",
    "shared_pgx_gene_list": "ABCB1|CYP2D6|SLC6A4",
    "n_pk_edges": 4,
    "n_cyp_inhibition_edges": 3,
    "cyp_edges_into_methadone": [
     "FLUOXETINE -| CYP2D6 (p=6.2)",
     "FLUOXETINE -| CYP2C19 (p=7.4)",
     "FLUOXETINE -| CYP3A4 (p=5.4)"
    ]
   },
   "escitalopram": {
    "rank": 168,
    "S_PK": 15.385,
    "S_PD_AOP": 34.088,
    "S_TX": 7.473,
    "S_ClinPGx": 57.469,
    "S_conv": 29.934,
    "interaction_class": "Strong",
    "shared_pgx_gene_list": "CYP2C19|CYP2D6|SLC6A4",
    "n_pk_edges": 1,
    "n_cyp_inhibition_edges": 1,
    "cyp_edges_into_methadone": [
     "ESCITALOPRAM -| CYP2C19 (p=5.5)"
    ]
   },
   "sertraline": {
    "rank": 4,
    "S_PK": 73.077,
    "S_PD_AOP": 47.402,
    "S_TX": 12.455,
    "S_ClinPGx": 97.199,
    "S_conv": 59.28,
    "interaction_class": "Strong",
    "shared_pgx_gene_list": "ABCB1|CYP2B6|CYP2C19|CYP2D6|SLC6A4",
    "n_pk_edges": 4,
    "n_cyp_inhibition_edges": 3,
    "cyp_edges_into_methadone": [
     "SERTRALINE -| CYP2D6 (p=5.9)",
     "SERTRALINE -| CYP3A4 (p=6.1)",
     "SERTRALINE -| CYP2C19 (p=6.5)"
    ]
   },
   "delta_fluoxetine_minus_escitalopram": {
    "S_PK": 57.692,
    "S_PD_AOP": 5.068,
    "S_TX": 44.837,
    "S_ClinPGx": 21.328,
    "S_conv": 30.244
   },
   "clinpgx_fluoxetine": {
    "pharmacogenes_annotated": [
     "CYP2B6",
     "CYP2C19",
     "CYP2D6",
     "CYP3A4",
     "OPRM1",
     "SLC6A4"
    ],
    "n_phenoconversion_cells": 9,
    "phenoconversion_cells": [
     "METHADONE CYP2D6 IM->PM",
     "METHADONE CYP2D6 NM->PM",
     "METHADONE CYP2D6 UM->IM",
     "METHADONE CYP2C19 IM->PM",
     "METHADONE CYP2C19 NM->PM",
     "METHADONE CYP2C19 UM->IM",
     "METHADONE CYP3A4 IM->PM",
     "METHADONE CYP3A4 NM->PM",
     "METHADONE CYP3A4 UM->IM"
    ],
    "phenoconverted_genes": [
     "CYP2C19",
     "CYP2D6",
     "CYP3A4"
    ]
   },
   "clinpgx_escitalopram": {
    "pharmacogenes_annotated": [
     "CYP2B6",
     "CYP2C19",
     "CYP2D6",
     "CYP3A4",
     "OPRM1",
     "SLC6A4"
    ],
    "n_phenoconversion_cells": 3,
    "phenoconversion_cells": [
     "METHADONE CYP2C19 IM->PM",
     "METHADONE CYP2C19 NM->PM",
     "METHADONE CYP2C19 UM->IM"
    ],
    "phenoconverted_genes": [
     "CYP2C19"
    ]
   },
   "faers_query_date": "2026-12-14",
   "faers_escitalopram": {
    "ESCITALOPRAM_serotonin_all": {
     "n111": 2,
     "n11_tot": 396,
     "ROR": 5.555,
     "ROR_lo95": 1.384,
     "ROR_hi95": 22.29,
     "omega": -2.096,
     "omega_025": -4.689
    },
    "ESCITALOPRAM_serotonin_class": {
     "n111": 1,
     "n11_tot": 19,
     "ROR": 4.736,
     "ROR_lo95": 0.632,
     "ROR_hi95": 35.512,
     "omega": 0.927,
     "omega_025": -2.856
    },
    "ESCITALOPRAM_rash_all": {
     "n111": 13,
     "n11_tot": 396,
     "omega_025": -0.933,
     "neg_control_passes_omega025_le0": true
    },
    "ESCITALOPRAM_rash_class": {
     "n111": 0,
     "n11_tot": 19,
     "omega_025": -12.275,
     "neg_control_passes_omega025_le0": true
    },
    "FLUOXETINE_serotonin_all_requery": {
     "n111": 19,
     "n11_tot": 1336,
     "ROR": 15.8,
     "omega_025": -1.517
    },
    "FLUOXETINE_serotonin_class_requery": {
     "n111": 1,
     "n11_tot": 61,
     "ROR": 1.42,
     "omega_025": -4.033
    },
    "class_restricted_serotonin_sparse": true,
    "all_reports_serotonin_sparse": true
   },
   "faers_escitalopram_rows": [
    {
     "adverse_event": "serotonin syndrome",
     "universe": "all reports",
     "n111": 2,
     "n11_tot": 396,
     "ROR": 5.555,
     "ROR_lo95": 1.384,
     "ROR_hi95": 22.29,
     "omega": -2.096,
     "omega_025": -4.689
    },
    {
     "adverse_event": "serotonin syndrome",
     "universe": "class-restricted",
     "n111": 1,
     "n11_tot": 19,
     "ROR": 4.736,
     "ROR_lo95": 0.632,
     "ROR_hi95": 35.512,
     "omega": 0.927,
     "omega_025": -2.856
    },
    {
     "adverse_event": "rash",
     "universe": "all reports",
     "n111": 13,
     "n11_tot": 396,
     "ROR": 1.043,
     "ROR_lo95": 0.6,
     "ROR_hi95": 1.813,
     "omega": 0.005,
     "omega_025": -0.933
    },
    {
     "adverse_event": "rash",
     "universe": "class-restricted",
     "n111": 0,
     "n11_tot": 19,
     "ROR": null,
     "ROR_lo95": null,
     "ROR_hi95": null,
     "omega": -1.951,
     "omega_025": -12.275
    }
   ],
   "faers_fluoxetine_requery_drift": [
    {
     "adverse_event": "serotonin syndrome",
     "universe": "all reports",
     "shipped_n111": 19,
     "requery_n111": 19,
     "shipped_n11_tot": 1336,
     "requery_n11_tot": 1336,
     "shipped_omega_025": -1.517,
     "requery_omega_025": -1.517
    },
    {
     "adverse_event": "serotonin syndrome",
     "universe": "class-restricted",
     "shipped_n111": 1,
     "requery_n111": 1,
     "shipped_n11_tot": 61,
     "requery_n11_tot": 61,
     "shipped_omega_025": -4.033,
     "requery_omega_025": -4.033
    },
    {
     "adverse_event": "rash",
     "universe": "all reports",
     "shipped_n111": 32,
     "requery_n111": 32,
     "shipped_n11_tot": 1336,
     "requery_n11_tot": 1336,
     "shipped_omega_025": -0.983,
     "requery_omega_025": -0.983
    },
    {
     "adverse_event": "rash",
     "universe": "class-restricted",
     "shipped_n111": 2,
     "requery_n111": 2,
     "shipped_n11_tot": 61,
     "requery_n11_tot": 61,
     "shipped_omega_025": -2.577,
     "requery_omega_025": -2.577
    }
   ],
   "reading": "METHADONE + ESCITALOPRAM (rank 168, S_conv 29.934) carries 1 CYP inhibition edge (ESCITALOPRAM -| CYP2C19 (p=5.5)) against 3 for FLUOXETINE, and 3 ClinPGx phenoconversion cells against 9; in FAERS the class-restricted serotonin-syndrome cell holds 1 co-exposed reports with no Omega025 above 0. It is a relatively lower-burden contrast inside the cohort, not a recommended substitution and not evidence of safety"
  },
  "faers_leakage_ablation": {
   "source": "experiment/08_leakage_degree_audit.py on data/processed/pair_convergence_scores.csv; no new external data",
   "motivation": "the FAERS co-use term inside S_ClinPGx is derived from the same pharmacovigilance query that Stage 2 reports, so it is a potential Stage-1 leakage path from the outcome back into the ranking that selected the pairs",
   "design": "the shipped S_ClinPGx carries no FAERS term (sub-weights renormalised to 0.40/0.75 and 0.35/0.75); this audit re-adds 0.25*norm(faers_log_couse) under the earlier 0.40/0.35/0.25 weighting and re-scores all 1261 pairs",
   "renormalised_subweights": {
    "shared_pgx_genes": 0.5333,
    "psych_network": 0.4667
   },
   "reconstruction_check_spearman": 1.0,
   "n_pairs_with_nonzero_faers_term": 12,
   "pct_pairs_with_nonzero_faers_term": 0.95,
   "spearman_S_conv_shipped_vs_ablated": 0.9985,
   "spearman_S_ClinPGx_shipped_vs_ablated": 0.9949,
   "top50_overlap_of_50": 49,
   "max_abs_rank_change": 346,
   "focus_ranks": {
    "FENTANYL + BUPRENORPHINE": {
     "shipped_rank": 127,
     "ablated_rank": 130,
     "rank_change": 3,
     "carries_faers_term": false,
     "shipped_S_ClinPGx": 69.975,
     "ablated_S_ClinPGx": 69.975,
     "shipped_S_conv": 32.199,
     "ablated_S_conv": 32.199
    },
    "METHADONE + FLUOXETINE": {
     "shipped_rank": 3,
     "ablated_rank": 4,
     "rank_change": 1,
     "carries_faers_term": false,
     "shipped_S_ClinPGx": 78.797,
     "ablated_S_ClinPGx": 78.797,
     "shipped_S_conv": 60.178,
     "ablated_S_conv": 60.178
    },
    "FENTANYL + LORAZEPAM": {
     "shipped_rank": 1035,
     "ablated_rank": 1036,
     "rank_change": 1,
     "carries_faers_term": false,
     "shipped_S_ClinPGx": 18.392,
     "ablated_S_ClinPGx": 18.393,
     "shipped_S_conv": 4.598,
     "ablated_S_conv": 4.598
    },
    "FENTANYL + MIDAZOLAM": {
     "shipped_rank": 256,
     "ablated_rank": 117,
     "rank_change": -139,
     "carries_faers_term": true,
     "shipped_S_ClinPGx": 40.788,
     "ablated_S_ClinPGx": 72.09,
     "shipped_S_conv": 25.317,
     "ablated_S_conv": 33.143
    }
   },
   "reading": "FAERS is excluded from Stage-1 scoring, so no pair is ranked by the same source that validates it in Stage 2. The term would have been non-zero on only 12 of 1261 pairs, and re-adding it leaves the cohort ordering essentially unchanged (Spearman 0.9985, 49 of the Top-50 retained): FENTANYL + BUPRENORPHINE would move from its shipped rank 127 to 130; METHADONE + FLUOXETINE would move from its shipped rank 3 to 4; FENTANYL + LORAZEPAM would move from its shipped rank 1035 to 1036; FENTANYL + MIDAZOLAM would move from its shipped rank 256 to 117. The shipped selection therefore rests on prior pharmacology and cross-MIE evidence, not on co-reporting counts."
  },
  "target_degree_confounding": {
   "source": "experiment/08_leakage_degree_audit.py on data/processed/pair_convergence_scores.csv; no new external data",
   "motivation": "a convergence score built from database edge counts can reward the best-studied drugs rather than the most interacting ones, so the ranking has to survive a control for how many Tier-2 targets each drug carries",
   "design": "OLS S_conv ~ log1p(n_targets_a) + log1p(n_targets_b) + log1p(n_targets_a):log1p(n_targets_b) over all 1261 pairs; the cohort is re-ranked on the residuals",
   "r_squared": 0.5775,
   "r_squared_adj": 0.5765,
   "coefficients": [
    {
     "term": "intercept",
     "beta": 0.9346,
     "se": 1.0748,
     "t": 0.87,
     "p_value": 0.38470404341531234
    },
    {
     "term": "log1p(n_targets_a)",
     "beta": 0.2949,
     "se": 0.7573,
     "t": 0.389,
     "p_value": 0.6969895516160988
    },
    {
     "term": "log1p(n_targets_b)",
     "beta": 4.3667,
     "se": 0.4962,
     "t": 8.8,
     "p_value": 4.435016635379967e-18
    },
    {
     "term": "log1p(n_targets_a):log1p(n_targets_b)",
     "beta": 3.1912,
     "se": 0.3527,
     "t": 9.047,
     "p_value": 5.430145553677455e-19
    }
   ],
   "spearman_S_conv_vs_degree_product": 0.7342,
   "spearman_residual_vs_degree_product": -0.0812,
   "spearman_shipped_vs_degree_controlled_rank": 0.4829,
   "spearman_shipped_vs_percentile_normalised": 0.9624,
   "top50_overlap_degree_controlled_of_50": 30,
   "top50_overlap_percentile_of_50": 29,
   "focus_ranks": {
    "FENTANYL + BUPRENORPHINE": {
     "shipped_rank": 127,
     "degree_controlled_rank": 85,
     "percentile_rank": 294,
     "n_targets_a": 8,
     "n_targets_b": 4,
     "residual": 12.303
    },
    "METHADONE + FLUOXETINE": {
     "shipped_rank": 3,
     "degree_controlled_rank": 5,
     "percentile_rank": 3,
     "n_targets_a": 5,
     "n_targets_b": 16,
     "residual": 30.143
    },
    "FENTANYL + LORAZEPAM": {
     "shipped_rank": 1035,
     "degree_controlled_rank": 335,
     "percentile_rank": 1095,
     "n_targets_a": 8,
     "n_targets_b": 0,
     "residual": 3.015
    },
    "FENTANYL + MIDAZOLAM": {
     "shipped_rank": 256,
     "degree_controlled_rank": 433,
     "percentile_rank": 128,
     "n_targets_a": 8,
     "n_targets_b": 6,
     "residual": 1.593
    }
   },
   "reading": "target degree is a real confounder: S_conv correlates with the raw degree product at Spearman 0.7342 and OLS explains 57.75% of variance. Re-ranking on residuals leaves METHADONE + FLUOXETINE at rank 5 and FENTANYL + MIDAZOLAM at rank 433 (whole-cohort Spearman 0.4829, 30/50 Top-50 retained); FENTANYL + LORAZEPAM moves from 1035 to 335. Percentile normalisation reproduces the shipped order at Spearman 0.9624."
  },
  "twosides_cohort_benchmark": {
   "meta": {
    "source": "nSIDES / TWOSIDES (Tatonetti Lab, effect_nsides-2019-11-13), stored at data/processed/twosides_cohort_pairs_summary.csv",
    "query_date": "2026-12-14",
    "rows_scanned": 42920391,
    "elapsed_seconds": 499.7,
    "n_pool_drugs_in_twosides": 56,
    "pool_drugs_absent_from_twosides": [
     "BENZFETAMINE",
     "ETHYLMORPHINE",
     "ETORPHINE",
     "LEVMETAMFETAMINE",
     "LEVORPHANOL",
     "MDMA",
     "METAMFETAMINE RACEMATE",
     "PHENAZEPAM"
    ],
    "n_pairs_both_drugs_in_twosides": 980,
    "n_pairs_with_any_twosides_row": 780,
    "primary_positive_definition": "At least one TWOSIDES condition with PRR >= 2.0 and co-exposed report count A >= 5 (identical to PRR >= 2.0 & A >= 5 & PRR_lo95 > 1.0 in this cohort)",
    "delong_method": "Exact two-sided correlated ROC comparison (DeLong et al. 1988; Sun & Xu 2014 fast structural components)"
   },
   "benchmarks": {
    "full_cohort_prr2_a5": {
     "description": "All 1,261 pairs; positive = >=1 TWOSIDES condition with PRR >= 2.0 and A >= 5",
     "n_pairs": 1261,
     "n_positive": 706,
     "prevalence": 0.5599,
     "metrics": {
      "S_conv": {
       "auroc": 0.7017,
       "auroc_ci95": [
        0.6728,
        0.7306
       ],
       "auprc": 0.7218,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 40,
        "precision_at_k_shipped_order": 0.8,
        "expected_hits_tie_averaged": 40.0,
        "precision_at_k_tie_averaged": 0.8,
        "boundary_tie_group_size": 1,
        "lift_at_k_tie_averaged": 1.429
       }
      },
      "S_base": {
       "auroc": 0.6504,
       "auroc_ci95": [
        0.6235,
        0.6773
       ],
       "auprc": 0.6524,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 33,
        "precision_at_k_shipped_order": 0.66,
        "expected_hits_tie_averaged": 32.86,
        "precision_at_k_tie_averaged": 0.6571,
        "boundary_tie_group_size": 42,
        "lift_at_k_tie_averaged": 1.174
       }
      },
      "S_PK": {
       "auroc": 0.5583,
       "auroc_ci95": [
        0.5356,
        0.5811
       ],
       "auprc": 0.6038,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 40,
        "precision_at_k_shipped_order": 0.8,
        "expected_hits_tie_averaged": 39.16,
        "precision_at_k_tie_averaged": 0.7831,
        "boundary_tie_group_size": 32,
        "lift_at_k_tie_averaged": 1.399
       }
      },
      "S_indirect": {
       "auroc": 0.6934,
       "auroc_ci95": [
        0.6642,
        0.7226
       ],
       "auprc": 0.7131,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 39,
        "precision_at_k_shipped_order": 0.78,
        "expected_hits_tie_averaged": 39.0,
        "precision_at_k_tie_averaged": 0.78,
        "boundary_tie_group_size": 1,
        "lift_at_k_tie_averaged": 1.393
       }
      }
     },
     "delong_tests": {
      "S_conv_vs_S_base": {
       "auc_1": 0.7017,
       "auc_2": 0.6504,
       "delta_auc": 0.0513,
       "se_diff": 0.0125,
       "z": 4.1066,
       "p_value": 4.015e-05
      },
      "S_PK_vs_S_base": {
       "auc_1": 0.5583,
       "auc_2": 0.6504,
       "delta_auc": -0.0921,
       "se_diff": 0.017,
       "z": -5.4232,
       "p_value": 5.855e-08
      },
      "S_conv_vs_S_PK": {
       "auc_1": 0.7017,
       "auc_2": 0.5583,
       "delta_auc": 0.1434,
       "se_diff": 0.0139,
       "z": 10.2951,
       "p_value": 7.417e-25
      },
      "S_indirect_vs_S_base": {
       "auc_1": 0.6934,
       "auc_2": 0.6504,
       "delta_auc": 0.043,
       "se_diff": 0.0136,
       "z": 3.1559,
       "p_value": 0.0016
      }
     }
    },
    "covered_subset_prr2_a5": {
     "description": "980 pairs with both drugs present in TWOSIDES (56/64 drugs); positive = PRR >= 2.0 and A >= 5",
     "n_pairs": 980,
     "n_positive": 706,
     "prevalence": 0.7204,
     "metrics": {
      "S_conv": {
       "auroc": 0.7366,
       "auroc_ci95": [
        0.7033,
        0.7698
       ],
       "auprc": 0.8769,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 50,
        "precision_at_k_shipped_order": 1.0,
        "expected_hits_tie_averaged": 50.0,
        "precision_at_k_tie_averaged": 1.0,
        "boundary_tie_group_size": 1,
        "lift_at_k_tie_averaged": 1.388
       }
      },
      "S_base": {
       "auroc": 0.6959,
       "auroc_ci95": [
        0.6672,
        0.7246
       ],
       "auprc": 0.8252,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 47,
        "precision_at_k_shipped_order": 0.94,
        "expected_hits_tie_averaged": 46.27,
        "precision_at_k_tie_averaged": 0.9255,
        "boundary_tie_group_size": 62,
        "lift_at_k_tie_averaged": 1.285
       }
      },
      "S_PK": {
       "auroc": 0.5688,
       "auroc_ci95": [
        0.5425,
        0.5951
       ],
       "auprc": 0.7656,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 48,
        "precision_at_k_shipped_order": 0.96,
        "expected_hits_tie_averaged": 46.59,
        "precision_at_k_tie_averaged": 0.9319,
        "boundary_tie_group_size": 27,
        "lift_at_k_tie_averaged": 1.294
       }
      },
      "S_indirect": {
       "auroc": 0.7311,
       "auroc_ci95": [
        0.6975,
        0.7648
       ],
       "auprc": 0.8726,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 49,
        "precision_at_k_shipped_order": 0.98,
        "expected_hits_tie_averaged": 49.0,
        "precision_at_k_tie_averaged": 0.98,
        "boundary_tie_group_size": 1,
        "lift_at_k_tie_averaged": 1.36
       }
      }
     },
     "delong_tests": {
      "S_conv_vs_S_base": {
       "auc_1": 0.7366,
       "auc_2": 0.6959,
       "delta_auc": 0.0407,
       "se_diff": 0.0161,
       "z": 2.5316,
       "p_value": 0.01136
      },
      "S_PK_vs_S_base": {
       "auc_1": 0.5688,
       "auc_2": 0.6959,
       "delta_auc": -0.1271,
       "se_diff": 0.0192,
       "z": -6.6149,
       "p_value": 3.718e-11
      },
      "S_conv_vs_S_PK": {
       "auc_1": 0.7366,
       "auc_2": 0.5688,
       "delta_auc": 0.1678,
       "se_diff": 0.0155,
       "z": 10.7983,
       "p_value": 3.508e-27
      },
      "S_indirect_vs_S_base": {
       "auc_1": 0.7311,
       "auc_2": 0.6959,
       "delta_auc": 0.0352,
       "se_diff": 0.0174,
       "z": 2.0215,
       "p_value": 0.04323
      }
     }
    },
    "full_cohort_prr5_a10": {
     "description": "All 1,261 pairs; sensitivity high-stringency positive = PRR >= 5.0 and A >= 10",
     "n_pairs": 1261,
     "n_positive": 593,
     "prevalence": 0.4703,
     "metrics": {
      "S_conv": {
       "auroc": 0.7057,
       "auroc_ci95": [
        0.6771,
        0.7343
       ],
       "auprc": 0.6497,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 38,
        "precision_at_k_shipped_order": 0.76,
        "expected_hits_tie_averaged": 38.0,
        "precision_at_k_tie_averaged": 0.76,
        "boundary_tie_group_size": 1,
        "lift_at_k_tie_averaged": 1.616
       }
      },
      "S_base": {
       "auroc": 0.643,
       "auroc_ci95": [
        0.6156,
        0.6704
       ],
       "auprc": 0.5662,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 31,
        "precision_at_k_shipped_order": 0.62,
        "expected_hits_tie_averaged": 31.05,
        "precision_at_k_tie_averaged": 0.621,
        "boundary_tie_group_size": 42,
        "lift_at_k_tie_averaged": 1.32
       }
      },
      "S_PK": {
       "auroc": 0.5613,
       "auroc_ci95": [
        0.5379,
        0.5848
       ],
       "auprc": 0.5155,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 36,
        "precision_at_k_shipped_order": 0.72,
        "expected_hits_tie_averaged": 33.94,
        "precision_at_k_tie_averaged": 0.6787,
        "boundary_tie_group_size": 32,
        "lift_at_k_tie_averaged": 1.443
       }
      },
      "S_indirect": {
       "auroc": 0.6976,
       "auroc_ci95": [
        0.6687,
        0.7264
       ],
       "auprc": 0.641,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 37,
        "precision_at_k_shipped_order": 0.74,
        "expected_hits_tie_averaged": 37.0,
        "precision_at_k_tie_averaged": 0.74,
        "boundary_tie_group_size": 1,
        "lift_at_k_tie_averaged": 1.574
       }
      }
     },
     "delong_tests": {
      "S_conv_vs_S_base": {
       "auc_1": 0.7057,
       "auc_2": 0.643,
       "delta_auc": 0.0627,
       "se_diff": 0.0127,
       "z": 4.9527,
       "p_value": 7.318e-07
      },
      "S_PK_vs_S_base": {
       "auc_1": 0.5613,
       "auc_2": 0.643,
       "delta_auc": -0.0817,
       "se_diff": 0.0173,
       "z": -4.7305,
       "p_value": 2.24e-06
      },
      "S_conv_vs_S_PK": {
       "auc_1": 0.7057,
       "auc_2": 0.5613,
       "delta_auc": 0.1443,
       "se_diff": 0.0137,
       "z": 10.5069,
       "p_value": 8.028e-26
      },
      "S_indirect_vs_S_base": {
       "auc_1": 0.6976,
       "auc_2": 0.643,
       "delta_auc": 0.0546,
       "se_diff": 0.0138,
       "z": 3.9414,
       "p_value": 8.101e-05
      }
     }
    },
    "full_cohort_target_endpoints_prr2_a5": {
     "description": "All 1,261 pairs; CNS/cardiac/respiratory/serotonergic/QT/overdose endpoint with PRR >= 2.0 and A >= 5",
     "n_pairs": 1261,
     "n_positive": 553,
     "prevalence": 0.4385,
     "metrics": {
      "S_conv": {
       "auroc": 0.6908,
       "auroc_ci95": [
        0.6615,
        0.72
       ],
       "auprc": 0.6177,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 39,
        "precision_at_k_shipped_order": 0.78,
        "expected_hits_tie_averaged": 39.0,
        "precision_at_k_tie_averaged": 0.78,
        "boundary_tie_group_size": 1,
        "lift_at_k_tie_averaged": 1.779
       }
      },
      "S_base": {
       "auroc": 0.6183,
       "auroc_ci95": [
        0.5902,
        0.6464
       ],
       "auprc": 0.5129,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 27,
        "precision_at_k_shipped_order": 0.54,
        "expected_hits_tie_averaged": 26.81,
        "precision_at_k_tie_averaged": 0.5362,
        "boundary_tie_group_size": 42,
        "lift_at_k_tie_averaged": 1.223
       }
      },
      "S_PK": {
       "auroc": 0.5796,
       "auroc_ci95": [
        0.5557,
        0.6035
       ],
       "auprc": 0.4998,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 37,
        "precision_at_k_shipped_order": 0.74,
        "expected_hits_tie_averaged": 34.53,
        "precision_at_k_tie_averaged": 0.6906,
        "boundary_tie_group_size": 32,
        "lift_at_k_tie_averaged": 1.575
       }
      },
      "S_indirect": {
       "auroc": 0.6866,
       "auroc_ci95": [
        0.6571,
        0.716
       ],
       "auprc": 0.6132,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 38,
        "precision_at_k_shipped_order": 0.76,
        "expected_hits_tie_averaged": 38.0,
        "precision_at_k_tie_averaged": 0.76,
        "boundary_tie_group_size": 1,
        "lift_at_k_tie_averaged": 1.733
       }
      }
     },
     "delong_tests": {
      "S_conv_vs_S_base": {
       "auc_1": 0.6908,
       "auc_2": 0.6183,
       "delta_auc": 0.0724,
       "se_diff": 0.0129,
       "z": 5.6348,
       "p_value": 1.753e-08
      },
      "S_PK_vs_S_base": {
       "auc_1": 0.5796,
       "auc_2": 0.6183,
       "delta_auc": -0.0387,
       "se_diff": 0.0176,
       "z": -2.2046,
       "p_value": 0.02748
      },
      "S_conv_vs_S_PK": {
       "auc_1": 0.6908,
       "auc_2": 0.5796,
       "delta_auc": 0.1112,
       "se_diff": 0.014,
       "z": 7.9491,
       "p_value": 1.879e-15
      },
      "S_indirect_vs_S_base": {
       "auc_1": 0.6866,
       "auc_2": 0.6183,
       "delta_auc": 0.0682,
       "se_diff": 0.014,
       "z": 4.8717,
       "p_value": 1.106e-06
      }
     }
    },
    "covered_subset_target_endpoints_prr2_a5": {
     "description": "980 covered pairs; CNS/cardiac/respiratory/serotonergic/QT/overdose endpoint with PRR >= 2.0 and A >= 5",
     "n_pairs": 980,
     "n_positive": 553,
     "prevalence": 0.5643,
     "metrics": {
      "S_conv": {
       "auroc": 0.6954,
       "auroc_ci95": [
        0.6627,
        0.7281
       ],
       "auprc": 0.7523,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 48,
        "precision_at_k_shipped_order": 0.96,
        "expected_hits_tie_averaged": 48.0,
        "precision_at_k_tie_averaged": 0.96,
        "boundary_tie_group_size": 1,
        "lift_at_k_tie_averaged": 1.701
       }
      },
      "S_base": {
       "auroc": 0.6262,
       "auroc_ci95": [
        0.5949,
        0.6575
       ],
       "auprc": 0.6488,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 40,
        "precision_at_k_shipped_order": 0.8,
        "expected_hits_tie_averaged": 37.39,
        "precision_at_k_tie_averaged": 0.7477,
        "boundary_tie_group_size": 62,
        "lift_at_k_tie_averaged": 1.325
       }
      },
      "S_PK": {
       "auroc": 0.5877,
       "auroc_ci95": [
        0.562,
        0.6134
       ],
       "auprc": 0.6324,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 41,
        "precision_at_k_shipped_order": 0.82,
        "expected_hits_tie_averaged": 40.78,
        "precision_at_k_tie_averaged": 0.8156,
        "boundary_tie_group_size": 27,
        "lift_at_k_tie_averaged": 1.445
       }
      },
      "S_indirect": {
       "auroc": 0.6949,
       "auroc_ci95": [
        0.6622,
        0.7276
       ],
       "auprc": 0.7522,
       "precision_at_50": {
        "k": 50,
        "hits_shipped_order": 47,
        "precision_at_k_shipped_order": 0.94,
        "expected_hits_tie_averaged": 47.0,
        "precision_at_k_tie_averaged": 0.94,
        "boundary_tie_group_size": 1,
        "lift_at_k_tie_averaged": 1.666
       }
      }
     },
     "delong_tests": {
      "S_conv_vs_S_base": {
       "auc_1": 0.6954,
       "auc_2": 0.6262,
       "delta_auc": 0.0692,
       "se_diff": 0.0149,
       "z": 4.6585,
       "p_value": 3.185e-06
      },
      "S_PK_vs_S_base": {
       "auc_1": 0.5877,
       "auc_2": 0.6262,
       "delta_auc": -0.0385,
       "se_diff": 0.0195,
       "z": -1.9724,
       "p_value": 0.04856
      },
      "S_conv_vs_S_PK": {
       "auc_1": 0.6954,
       "auc_2": 0.5877,
       "delta_auc": 0.1077,
       "se_diff": 0.0154,
       "z": 7.0053,
       "p_value": 2.464e-12
      },
      "S_indirect_vs_S_base": {
       "auc_1": 0.6949,
       "auc_2": 0.6262,
       "delta_auc": 0.0687,
       "se_diff": 0.0162,
       "z": 4.2339,
       "p_value": 2.297e-05
      }
     }
    }
   }
  }
 },
 "clinical_literature": {
  "source": "NCBI PubMed E-utilities (efetch.fcgi XML live verification)",
  "verified_date": "2026-12-14",
  "n_studies": 8,
  "pmids": [
   "10950475",
   "24306340",
   "2122773",
   "35224799",
   "15961980",
   "6106621",
   "17329992",
   "28723731"
  ],
  "studies": [
   {
    "domain": "methadone_fluoxetine",
    "role": "Clinical CYP2D6 pharmacokinetic interaction (methadone + fluoxetine)",
    "pmid": "10950475",
    "authors": [
     "Eap CB",
     "Bertschy G",
     "Powell K",
     "Baumann P"
    ],
    "year": 1997,
    "journal": "J Clin Psychopharmacol",
    "volume": "17",
    "issue": "2",
    "pages": "113-7",
    "doi": "10.1097/00004714-199704000-00010",
    "title": "Fluvoxamine and fluoxetine do not interact in the same way with the metabolism of the enantiomers of methadone",
    "citation": "Eap CB, Bertschy G, Powell K, Baumann P. Fluvoxamine and fluoxetine do not interact in the same way with the metabolism of the enantiomers of methadone. J Clin Psychopharmacol. 1997;17:113-7. PMID: 10950475.",
    "abstract_verified_chars": 743,
    "pubmed_verified_date": "2026-12-14",
    "key_empirical_findings": "In 7 opioid-dependent patients maintained on racemic methadone and co-medicated with fluoxetine (compared with 6 co-medicated with fluvoxamine), fluoxetine selectively increased plasma concentrations of the active (R)-methadone enantiomer via strong CYP2D6 inhibition, whereas fluvoxamine elevated both (R)- and (S)-methadone.",
    "locked_numbers": {
     "n_fluoxetine_patients": 7,
     "n_fluvoxamine_patients": 6
    }
   },
   {
    "domain": "methadone_fluoxetine",
    "role": "Psychiatric inpatient cohort for drug-induced long QT involving methadone and fluoxetine",
    "pmid": "24306340",
    "authors": [
     "Girardin FR",
     "Gex-Fabry M",
     "Berney P",
     "Shah D",
     "Gaspoz JM",
     "Dayer P"
    ],
    "year": 2013,
    "journal": "Am J Psychiatry",
    "volume": "170",
    "issue": "12",
    "pages": "1468-76",
    "doi": "10.1176/appi.ajp.2013.12060860",
    "title": "Drug-induced long QT in adult psychiatric inpatients: the 5-year cross-sectional ECG Screening Outcome in Psychiatry study",
    "citation": "Girardin FR, Gex-Fabry M, Berney P, Shah D, Gaspoz JM, Dayer P. Drug-induced long QT in adult psychiatric inpatients: the 5-year cross-sectional ECG Screening Outcome in Psychiatry study. Am J Psychiatry. 2013;170:1468-76. PMID: 24306340.",
    "abstract_verified_chars": 1836,
    "pubmed_verified_date": "2026-12-14",
    "key_empirical_findings": "Among 6,790 adult psychiatric inpatients screened over 5 years, 0.9% (N = 62) met drug-induced long QT criteria (QTc >= 500 ms), with 5 sudden cardiac deaths and 7 torsades de pointes events; both methadone and fluoxetine were significantly more frequent in drug-induced long QT cases than in normal-ECG controls (N = 143), and 85.5% of cases carried >= 2 risk factors.",
    "locked_numbers": {
     "n_inpatients_screened": 6790,
     "drug_induced_lqt_pct": 0.9,
     "n_lqt_cases": 62,
     "n_controls": 143,
     "qtc_threshold_ms": 500,
     "n_sudden_cardiac_death": 5,
     "n_tdp": 7,
     "pct_cases_ge2_risk_factors": 85.5
    }
   },
   {
    "domain": "fentanyl_midazolam",
    "role": "Human volunteer clinical study of fentanyl + midazolam hypoxemia and apnea",
    "pmid": "2122773",
    "authors": [
     "Bailey PL",
     "Pace NL",
     "Ashburn MA",
     "Moll JW",
     "East KA",
     "Stanley TH"
    ],
    "year": 1990,
    "journal": "Anesthesiology",
    "volume": "73",
    "issue": "5",
    "pages": "826-30",
    "doi": "10.1097/00000542-199011000-00005",
    "title": "Frequent hypoxemia and apnea after sedation with midazolam and fentanyl",
    "citation": "Bailey PL, Pace NL, Ashburn MA, Moll JW, East KA, Stanley TH. Frequent hypoxemia and apnea after sedation with midazolam and fentanyl. Anesthesiology. 1990;73:826-30. PMID: 2122773.",
    "abstract_verified_chars": 1800,
    "pubmed_verified_date": "2026-12-14",
    "key_empirical_findings": "In 12 human volunteers, midazolam alone (0.05 mg/kg) caused no significant respiratory effects and fentanyl alone (2.0 ug/kg) produced hypoxemia (SpO2 < 90%) in 6/12 (50%) and apnea in 0/12, whereas fentanyl + midazolam produced hypoxemia in 11/12 (91.7%) and apnea (>= 15 s) in 6/12 (50%); in HHS post-marketing reports, 78% of midazolam-associated deaths were respiratory and 57% involved a co-administered opioid.",
    "locked_numbers": {
     "n_volunteers": 12,
     "hypoxemia_combo_n": 11,
     "apnea_combo_n": 6,
     "apnea_fentanyl_alone_n": 0,
     "hhs_midazolam_deaths_respiratory_pct": 78,
     "hhs_midazolam_deaths_opioid_couse_pct": 57
    }
   },
   {
    "domain": "fentanyl_midazolam",
    "role": "Large human cohort of concurrent opioid + benzodiazepine overdose risk",
    "pmid": "35224799",
    "authors": [
     "Lo-Ciganic WH",
     "Hincapie-Castillo J",
     "Wang T",
     "Ge Y",
     "Jones BL",
     "Huang JL",
     "Chang CY",
     "Wilson DL",
     "Lee JK",
     "Reisfield GM",
     "Kwoh CK",
     "Delcher C",
     "Nguyen KA",
     "Zhou L",
     "Shorr RI",
     "Guo J",
     "Marcum ZA",
     "Harle CA",
     "Park H",
     "Winterstein A",
     "Yang S",
     "Huang PL",
     "Adkins L",
     "Gellad WF"
    ],
    "year": 2022,
    "journal": "Addiction",
    "volume": "117",
    "issue": "7",
    "pages": "1982-1997",
    "doi": "10.1111/add.15857",
    "title": "Dosing profiles of concurrent opioid and benzodiazepine use associated with overdose risk among US Medicare beneficiaries: group-based multi-trajectory models",
    "citation": "Lo-Ciganic WH, Hincapie-Castillo J, Wang T, Ge Y, Jones BL, Huang JL, et al. Dosing profiles of concurrent opioid and benzodiazepine use associated with overdose risk among US Medicare beneficiaries: group-based multi-trajectory models. Addiction. 2022;117:1982-1997. PMID: 35224799.",
    "abstract_verified_chars": 2876,
    "pubmed_verified_date": "2026-12-14",
    "key_empirical_findings": "In 37,879 US Medicare fee-for-service beneficiaries initiating opioids with concurrent benzodiazepine exposure, five elevated co-use trajectories (32.3% of the cohort) carried increased 6-month opioid overdose risk, reaching HR = 6.98 (95% CI: 3.11-15.64) for very-high-dose opioid (>150 MME) plus high-dose benzodiazepine (>40 DME) use.",
    "locked_numbers": {
     "n_beneficiaries": 37879,
     "max_overdose_hr": 6.98,
     "max_overdose_hr_ci_lo": 3.11,
     "max_overdose_hr_ci_hi": 15.64
    }
   },
   {
    "domain": "lorazepam_ugt_cyp_independence",
    "role": "Human PK/PD study demonstrating UGT2B15-dependent glucuronidation of lorazepam",
    "pmid": "15961980",
    "authors": [
     "Chung JY",
     "Cho JY",
     "Yu KS",
     "Kim JR",
     "Jung HR",
     "Lim KS",
     "Jang IJ",
     "Shin SG"
    ],
    "year": 2005,
    "journal": "Clin Pharmacol Ther",
    "volume": "77",
    "issue": "6",
    "pages": "486-94",
    "doi": "10.1016/j.clpt.2005.02.006",
    "title": "Effect of the UGT2B15 genotype on the pharmacokinetics, pharmacodynamics, and drug interactions of intravenous lorazepam in healthy volunteers",
    "citation": "Chung JY, Cho JY, Yu KS, Kim JR, Jung HR, Lim KS, et al. Effect of the UGT2B15 genotype on the pharmacokinetics, pharmacodynamics, and drug interactions of intravenous lorazepam in healthy volunteers. Clin Pharmacol Ther. 2005;77:486-94. PMID: 15961980.",
    "abstract_verified_chars": 1893,
    "pubmed_verified_date": "2026-12-14",
    "key_empirical_findings": "In 24 healthy volunteers receiving intravenous lorazepam, UGT2B15*2/*2 homozygotes exhibited 0.58-fold (95% CI: 0.43-0.72; P < 0.0001) lower basal systemic clearance than UGT2B15*1/*1 carriers; UGT inhibition with valproate reduced clearance by 20% and rifampin induction increased clearance by 140%.",
    "locked_numbers": {
     "n_volunteers": 24,
     "ugt2b15_2_2_clearance_ratio": 0.58,
     "ci_lo": 0.43,
     "ci_hi": 0.72,
     "valproate_clearance_change_pct": -20,
     "rifampin_clearance_change_pct": 140
    }
   },
   {
    "domain": "lorazepam_ugt_cyp_independence",
    "role": "Human CYP-inhibition sparing study for lorazepam glucuronidation",
    "pmid": "6106621",
    "authors": [
     "Patwardhan RV",
     "Yarborough GW",
     "Desmond PV",
     "Johnson RF",
     "Schenker S",
     "Speeg KV"
    ],
    "year": 1980,
    "journal": "Gastroenterology",
    "volume": "79",
    "issue": "5 Pt 1",
    "pages": "912-6",
    "doi": "",
    "title": "Cimetidine spares the glucuronidation of lorazepam and oxazepam",
    "citation": "Patwardhan RV, Yarborough GW, Desmond PV, Johnson RF, Schenker S, Speeg KV. Cimetidine spares the glucuronidation of lorazepam and oxazepam. Gastroenterology. 1980;79:912-6. PMID: 6106621.",
    "abstract_verified_chars": 592,
    "pubmed_verified_date": "2026-12-14",
    "key_empirical_findings": "In 8 healthy subjects pretreated with the broad cytochrome P450 inhibitor cimetidine (300 mg four times daily for 1 week), disposition and elimination of lorazepam were unaltered, demonstrating that lorazepam's exclusive glucuronidation pathway spares CYP-mediated drug-drug interactions.",
    "locked_numbers": {
     "n_subjects": 8,
     "cimetidine_daily_dose_mg": 1200
    }
   },
   {
    "domain": "individual_pgx_cohort_methadone",
    "role": "Patient cohort measuring CYP2B6*6/*6 QTc prolongation under methadone maintenance",
    "pmid": "17329992",
    "authors": [
     "Eap CB",
     "Crettol S",
     "Rougier JS",
     "Schläpfer J",
     "Sintra Grilo L",
     "Déglon JJ",
     "Besson J",
     "Croquette-Krokar M",
     "Carrupt PA",
     "Abriel H"
    ],
    "year": 2007,
    "journal": "Clin Pharmacol Ther",
    "volume": "81",
    "issue": "5",
    "pages": "719-28",
    "doi": "10.1038/sj.clpt.6100120",
    "title": "Stereoselective block of hERG channel by (S)-methadone and QT interval prolongation in CYP2B6 slow metabolizers",
    "citation": "Eap CB, Crettol S, Rougier JS, Schläpfer J, Sintra Grilo L, Déglon JJ, et al. Stereoselective block of hERG channel by (S)-methadone and QT interval prolongation in CYP2B6 slow metabolizers. Clin Pharmacol Ther. 2007;81:719-28. PMID: 17329992.",
    "abstract_verified_chars": 1172,
    "pubmed_verified_date": "2026-12-14",
    "key_empirical_findings": "In 179 patients receiving racemic (R,S)-methadone, CYP2B6*6/*6 slow metabolizers (n = 11) had significantly longer mean QTc (439 +/- 25 ms) than non-*6/*6 extensive metabolizers (n = 168; 421 +/- 25 ms; P = 0.017; +18 ms difference) and higher odds of prolonged QTc (OR = 4.5, 95% CI: 1.2-17.7; P = 0.03), consistent with 3.5-fold more potent hERG block by (S)-methadone (IC50 = 2 uM vs 7 uM for (R)-methadone).",
    "locked_numbers": {
     "n_patients": 179,
     "n_cyp2b6_6_6": 11,
     "n_non_6_6": 168,
     "qtc_6_6_ms": 439,
     "qtc_6_6_sd_ms": 25,
     "qtc_non_6_6_ms": 421,
     "qtc_non_6_6_sd_ms": 25,
     "qtc_diff_ms": 18,
     "qtc_p_value": 0.017,
     "prolonged_qtc_or": 4.5,
     "prolonged_qtc_or_ci_lo": 1.2,
     "prolonged_qtc_or_ci_hi": 17.7,
     "prolonged_qtc_p_value": 0.03,
     "s_vs_r_herg_potency_fold": 3.5,
     "s_methadone_herg_ic50_uM": 2,
     "r_methadone_herg_ic50_uM": 7
    }
   },
   {
    "domain": "individual_pgx_cohort_methadone",
    "role": "Patient TDM cohort measuring CYP2B6*6/*6 steady-state methadone serum concentration",
    "pmid": "28723731",
    "authors": [
     "Kringen MK",
     "Chalabianloo F",
     "Bernard JP",
     "Bramness JG",
     "Molden E",
     "Høiseth G"
    ],
    "year": 2017,
    "journal": "Ther Drug Monit",
    "volume": "39",
    "issue": "5",
    "pages": "550-555",
    "doi": "10.1097/FTD.0000000000000437",
    "title": "Combined Effect of CYP2B6 Genotype and Other Candidate Genes on a Steady-State Serum Concentration of Methadone in Opioid Maintenance Treatment",
    "citation": "Kringen MK, Chalabianloo F, Bernard JP, Bramness JG, Molden E, Høiseth G. Combined Effect of CYP2B6 Genotype and Other Candidate Genes on a Steady-State Serum Concentration of Methadone in Opioid Maintenance Treatment. Ther Drug Monit. 2017;39:550-555. PMID: 28723731.",
    "abstract_verified_chars": 1534,
    "pubmed_verified_date": "2026-12-14",
    "key_empirical_findings": "Across 155 steady-state serum samples from 62 opioid-maintenance patients, homozygous CYP2B6*6/*6 carriers had an estimated mean methadone concentration-to-dose (C/D) ratio of 17.8 nmol/L/mg versus 9.2 nmol/L/mg in noncarriers (1.93-fold / >90% higher; P < 0.001), whereas CYP2B6*6 heterozygotes (9.1 nmol/L/mg) did not differ from noncarriers.",
    "locked_numbers": {
     "n_samples": 155,
     "n_patients": 62,
     "cd_ratio_6_6_nmol_L_mg": 17.8,
     "cd_ratio_noncarrier_nmol_L_mg": 9.2,
     "cd_ratio_het_nmol_L_mg": 9.1,
     "fold_increase_6_6_vs_noncarrier": 1.93,
     "p_value_lt": 0.001
    }
   }
  ]
 },
 "cross_source_join": {
  "source": "experiment/lock_cross_source_join.py",
  "design": "ChEMBL activities and the BindingDB official-REST recovery were joined at record level on UniProt target + primary PubMed identifier + assay type + numeric affinity; ChEMBL document identifiers were resolved to PMIDs through the ChEMBL document endpoint and cached, and no new affinity data was collected",
  "n_shared_targets": 10,
  "n_chembl_documents_resolved": 394,
  "n_rows_sharing_target_and_pmid": 21848,
  "n_record_level_agreements": 709,
  "example": {
   "target_uniprot": "P31645",
   "gene_symbol": "SLC6A4",
   "target_pref_name": "Sodium-dependent serotonin transporter",
   "compound": "FLUOXETINE",
   "molecule_chembl_id": "CHEMBL41",
   "bindingdb_monomerid": 30130,
   "shared_pmid": 9871604,
   "chembl_document_chembl_id": "CHEMBL1130764",
   "assay_type": "Kd",
   "value_nM_chembl": 0.81,
   "value_nM_bindingdb": 0.81,
   "pchembl_value": 9.09,
   "query_date": "2026-12-14"
  }
 },
 "twosides_crosscheck": {
  "source": "http://tatonettilab-resources.s3-us-west-1.amazonaws.com/nsides/TWOSIDES.csv.xz",
  "release": "nSIDES / TWOSIDES (Tatonetti Lab), effect_nsides-2019-11-13",
  "query_date": "2026-12-14",
  "rows_scanned": 42920391,
  "rows_matching_core_pairs": 4971,
  "rows_on_the_three_endpoints": 27,
  "method": "PRR against a propensity-score-matched control group, as published; no value recomputed here",
  "elapsed_seconds": 447.4,
  "rows": [
   {
    "pair": "FENTANYL + BUPRENORPHINE",
    "endpoint": "QT prolongation",
    "meddra_term": "Electrocardiogram QT prolonged",
    "A": 2,
    "B": 1419,
    "C": 23,
    "D": 14187,
    "PRR": 0.87,
    "PRR_error": 0.737,
    "mean_reporting_frequency": 0.001407
   },
   {
    "pair": "FENTANYL + BUPRENORPHINE",
    "endpoint": "QT prolongation",
    "meddra_term": "Torsade de pointes",
    "A": 1,
    "B": 1420,
    "C": 11,
    "D": 14199,
    "PRR": 0.909,
    "PRR_error": 1.044,
    "mean_reporting_frequency": 0.000704
   },
   {
    "pair": "FENTANYL + BUPRENORPHINE",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory arrest",
    "A": 42,
    "B": 1379,
    "C": 47,
    "D": 14163,
    "PRR": 8.936,
    "PRR_error": 0.211,
    "mean_reporting_frequency": 0.029557
   },
   {
    "pair": "FENTANYL + BUPRENORPHINE",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory failure",
    "A": 22,
    "B": 1399,
    "C": 84,
    "D": 14126,
    "PRR": 2.619,
    "PRR_error": 0.238,
    "mean_reporting_frequency": 0.015482
   },
   {
    "pair": "FENTANYL + BUPRENORPHINE",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory depression",
    "A": 17,
    "B": 1404,
    "C": 15,
    "D": 14195,
    "PRR": 11.333,
    "PRR_error": 0.353,
    "mean_reporting_frequency": 0.011963
   },
   {
    "pair": "FENTANYL + BUPRENORPHINE",
    "endpoint": "respiratory depression",
    "meddra_term": "Apnoea",
    "A": 8,
    "B": 1413,
    "C": 7,
    "D": 14203,
    "PRR": 11.429,
    "PRR_error": 0.517,
    "mean_reporting_frequency": 0.00563
   },
   {
    "pair": "FENTANYL + BUPRENORPHINE",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory rate decreased",
    "A": 4,
    "B": 1417,
    "C": 2,
    "D": 14208,
    "PRR": 20.0,
    "PRR_error": 0.866,
    "mean_reporting_frequency": 0.002815
   },
   {
    "pair": "FENTANYL + BUPRENORPHINE",
    "endpoint": "serotonin syndrome",
    "meddra_term": "Serotonin syndrome",
    "A": 17,
    "B": 1404,
    "C": 15,
    "D": 14195,
    "PRR": 11.333,
    "PRR_error": 0.353,
    "mean_reporting_frequency": 0.011963
   },
   {
    "pair": "FENTANYL + LORAZEPAM",
    "endpoint": "QT prolongation",
    "meddra_term": "Electrocardiogram QT prolonged",
    "A": 13,
    "B": 2664,
    "C": 58,
    "D": 26712,
    "PRR": 2.241,
    "PRR_error": 0.306,
    "mean_reporting_frequency": 0.004856
   },
   {
    "pair": "FENTANYL + LORAZEPAM",
    "endpoint": "QT prolongation",
    "meddra_term": "Torsade de pointes",
    "A": 6,
    "B": 2671,
    "C": 15,
    "D": 26755,
    "PRR": 4.0,
    "PRR_error": 0.483,
    "mean_reporting_frequency": 0.002241
   },
   {
    "pair": "FENTANYL + LORAZEPAM",
    "endpoint": "QT prolongation",
    "meddra_term": "Long QT syndrome",
    "A": 1,
    "B": 2676,
    "C": 4,
    "D": 26766,
    "PRR": 2.5,
    "PRR_error": 1.118,
    "mean_reporting_frequency": 0.000374
   },
   {
    "pair": "FENTANYL + LORAZEPAM",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory failure",
    "A": 98,
    "B": 2579,
    "C": 128,
    "D": 26642,
    "PRR": 7.656,
    "PRR_error": 0.133,
    "mean_reporting_frequency": 0.036608
   },
   {
    "pair": "FENTANYL + LORAZEPAM",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory arrest",
    "A": 19,
    "B": 2658,
    "C": 89,
    "D": 26681,
    "PRR": 2.135,
    "PRR_error": 0.252,
    "mean_reporting_frequency": 0.007097
   },
   {
    "pair": "FENTANYL + LORAZEPAM",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory depression",
    "A": 16,
    "B": 2661,
    "C": 27,
    "D": 26743,
    "PRR": 5.926,
    "PRR_error": 0.315,
    "mean_reporting_frequency": 0.005977
   },
   {
    "pair": "FENTANYL + LORAZEPAM",
    "endpoint": "respiratory depression",
    "meddra_term": "Apnoea",
    "A": 9,
    "B": 2668,
    "C": 14,
    "D": 26756,
    "PRR": 6.429,
    "PRR_error": 0.427,
    "mean_reporting_frequency": 0.003362
   },
   {
    "pair": "FENTANYL + LORAZEPAM",
    "endpoint": "respiratory depression",
    "meddra_term": "Hypoventilation",
    "A": 6,
    "B": 2671,
    "C": 7,
    "D": 26763,
    "PRR": 8.571,
    "PRR_error": 0.556,
    "mean_reporting_frequency": 0.002241
   },
   {
    "pair": "FENTANYL + LORAZEPAM",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory rate decreased",
    "A": 5,
    "B": 2672,
    "C": 9,
    "D": 26761,
    "PRR": 5.556,
    "PRR_error": 0.557,
    "mean_reporting_frequency": 0.001868
   },
   {
    "pair": "FENTANYL + LORAZEPAM",
    "endpoint": "serotonin syndrome",
    "meddra_term": "Serotonin syndrome",
    "A": 10,
    "B": 2667,
    "C": 23,
    "D": 26747,
    "PRR": 4.348,
    "PRR_error": 0.378,
    "mean_reporting_frequency": 0.003736
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "endpoint": "QT prolongation",
    "meddra_term": "Electrocardiogram QT prolonged",
    "A": 20,
    "B": 555,
    "C": 10,
    "D": 5740,
    "PRR": 20.0,
    "PRR_error": 0.385,
    "mean_reporting_frequency": 0.034783
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "endpoint": "QT prolongation",
    "meddra_term": "Torsade de pointes",
    "A": 10,
    "B": 565,
    "C": 1,
    "D": 5749,
    "PRR": 100.0,
    "PRR_error": 1.048,
    "mean_reporting_frequency": 0.017391
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "endpoint": "QT prolongation",
    "meddra_term": "Long QT syndrome",
    "A": 1,
    "B": 574,
    "C": 4,
    "D": 5746,
    "PRR": 2.5,
    "PRR_error": 1.117,
    "mean_reporting_frequency": 0.001739
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory arrest",
    "A": 48,
    "B": 527,
    "C": 16,
    "D": 5734,
    "PRR": 30.0,
    "PRR_error": 0.285,
    "mean_reporting_frequency": 0.083478
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory depression",
    "A": 14,
    "B": 561,
    "C": 6,
    "D": 5744,
    "PRR": 23.333,
    "PRR_error": 0.486,
    "mean_reporting_frequency": 0.024348
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory failure",
    "A": 5,
    "B": 570,
    "C": 28,
    "D": 5722,
    "PRR": 1.786,
    "PRR_error": 0.484,
    "mean_reporting_frequency": 0.008696
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "endpoint": "respiratory depression",
    "meddra_term": "Apnoea",
    "A": 3,
    "B": 572,
    "C": 3,
    "D": 5747,
    "PRR": 10.0,
    "PRR_error": 0.815,
    "mean_reporting_frequency": 0.005217
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "endpoint": "respiratory depression",
    "meddra_term": "Respiratory rate decreased",
    "A": 1,
    "B": 574,
    "C": 3,
    "D": 5747,
    "PRR": 3.333,
    "PRR_error": 1.154,
    "mean_reporting_frequency": 0.001739
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "endpoint": "serotonin syndrome",
    "meddra_term": "Serotonin syndrome",
    "A": 8,
    "B": 567,
    "C": 8,
    "D": 5742,
    "PRR": 10.0,
    "PRR_error": 0.498,
    "mean_reporting_frequency": 0.013913
   }
  ],
  "methods_pmid": "22422992"
 },
 "independent_action_framework": {
  "model": "Independent Action: risks p0 (neither), pA, pB, pAB over one shared follow-up; excess risk Ei = (pi - p0)/(1 - p0); expected joint effect EA + EB - EA*EB; compare CI of EAB - (EA + EB - EA*EB) against prespecified equivalence margin delta",
  "sider_version": "SIDER 4.1",
  "determination": "Indeterminate on public spontaneous reports (openFDA FAERS, TWOSIDES) and single-drug labels (SIDER 4.1) alone"
 },
 "faers_qt_supplementary": {
  "meta": {
   "pair": "METHADONE + FLUOXETINE",
   "query_date": "2026-12-14",
   "openfda_universes": {
    "all reports": "Unrestricted openFDA FAERS (_exists_:patient)",
    "class-restricted": "Table 5a universe: patient.drug.openfda.pharm_class_epc:\"Serotonin Reuptake Inhibitor\" (rash neg-control passes Omega025 = -2.577)",
    "class-restricted (Opioid Agonist)": "Sensitivity opioid-class universe: patient.drug.openfda.pharm_class_epc:\"Opioid Agonist\" (rash neg-control passes Omega025 = -1.721)"
   },
   "twosides_source": "data/processed/twosides_core_pairs_all_conditions.csv (effect_nsides-2019-11-13)",
   "endpoints_queried": [
    "electrocardiogram qt prolonged",
    "torsade de pointes",
    "long qt syndrome"
   ]
  },
  "openfda_faers_rows": [
   {
    "pair": "METHADONE + FLUOXETINE",
    "adverse_event": "electrocardiogram qt prolonged",
    "universe": "all reports",
    "n11_tot": 1336,
    "n111": 60,
    "expected_E111": 36.89,
    "n10_tot": 45159,
    "n101": 875,
    "n01_tot": 132284,
    "n011": 1343,
    "n00_tot": 20875380,
    "n001": 33718,
    "n_reports_total": 21054159,
    "cell_partition_delta": 0,
    "cell_event_partition_delta": 0,
    "estimable": true,
    "ROR": 27.5,
    "ROR_lo95": 21.223,
    "ROR_hi95": 35.635,
    "f11": 0.04491018,
    "f10": 0.01937598,
    "f01": 0.0101524,
    "f00": 0.0016152,
    "g11": 0.02761339,
    "omega": 0.694,
    "omega_025": 0.266,
    "omega_estimable": true,
    "omega_invariants_ok": true
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "adverse_event": "electrocardiogram qt prolonged",
    "universe": "class-restricted",
    "n11_tot": 61,
    "n111": 2,
    "expected_E111": 2.71,
    "n10_tot": 945,
    "n101": 42,
    "n01_tot": 6902,
    "n011": 48,
    "n00_tot": 81812,
    "n001": 1254,
    "n_reports_total": 89720,
    "cell_partition_delta": 0,
    "cell_event_partition_delta": 0,
    "estimable": true,
    "ROR": 2.227,
    "ROR_lo95": 0.544,
    "ROR_hi95": 9.126,
    "f11": 0.03278689,
    "f10": 0.04444444,
    "f01": 0.00695451,
    "f00": 0.01532782,
    "g11": 0.04444444,
    "omega": -0.361,
    "omega_025": -2.954,
    "omega_estimable": true,
    "omega_invariants_ok": true
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "adverse_event": "electrocardiogram qt prolonged",
    "universe": "class-restricted (Opioid Agonist)",
    "n11_tot": 228,
    "n111": 18,
    "expected_E111": 3.73,
    "n10_tot": 10219,
    "n101": 108,
    "n01_tot": 6573,
    "n011": 55,
    "n00_tot": 341978,
    "n001": 851,
    "n_reports_total": 358998,
    "cell_partition_delta": 0,
    "cell_event_partition_delta": 0,
    "estimable": true,
    "ROR": 30.241,
    "ROR_lo95": 18.614,
    "ROR_hi95": 49.132,
    "f11": 0.07894737,
    "f10": 0.01056855,
    "f01": 0.00836756,
    "f00": 0.00248846,
    "g11": 0.01635307,
    "omega": 2.129,
    "omega_025": 1.337,
    "omega_estimable": true,
    "omega_invariants_ok": true
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "adverse_event": "torsade de pointes",
    "universe": "all reports",
    "n11_tot": 1336,
    "n111": 59,
    "expected_E111": 14.72,
    "n10_tot": 45159,
    "n101": 402,
    "n01_tot": 132284,
    "n011": 330,
    "n00_tot": 20875380,
    "n001": 7060,
    "n_reports_total": 21054159,
    "cell_partition_delta": 0,
    "cell_event_partition_delta": 0,
    "estimable": true,
    "ROR": 124.785,
    "ROR_lo95": 96.029,
    "ROR_hi95": 162.152,
    "f11": 0.04416168,
    "f10": 0.00890188,
    "f01": 0.00249463,
    "f00": 0.0003382,
    "g11": 0.01102157,
    "omega": 1.966,
    "omega_025": 1.534,
    "omega_estimable": true,
    "omega_invariants_ok": true
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "adverse_event": "torsade de pointes",
    "universe": "class-restricted",
    "n11_tot": 61,
    "n111": 0,
    "expected_E111": 1.1,
    "n10_tot": 945,
    "n101": 17,
    "n01_tot": 6902,
    "n011": 14,
    "n00_tot": 81812,
    "n001": 259,
    "n_reports_total": 89720,
    "cell_partition_delta": 0,
    "cell_event_partition_delta": 0,
    "estimable": false,
    "ROR": null,
    "ROR_lo95": null,
    "ROR_hi95": null,
    "f11": 0.0,
    "f10": 0.01798942,
    "f01": 0.0020284,
    "f00": 0.00316579,
    "g11": 0.01798942,
    "omega": -1.676,
    "omega_025": -11.999,
    "omega_estimable": true,
    "omega_invariants_ok": true
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "adverse_event": "torsade de pointes",
    "universe": "class-restricted (Opioid Agonist)",
    "n11_tot": 228,
    "n111": 4,
    "expected_E111": 1.37,
    "n10_tot": 10219,
    "n101": 40,
    "n01_tot": 6573,
    "n011": 18,
    "n00_tot": 341978,
    "n001": 220,
    "n_reports_total": 358998,
    "cell_partition_delta": 0,
    "cell_event_partition_delta": 0,
    "estimable": true,
    "ROR": 23.027,
    "ROR_lo95": 8.508,
    "ROR_hi95": 62.325,
    "f11": 0.01754386,
    "f10": 0.00391428,
    "f01": 0.00273848,
    "f00": 0.00064332,
    "g11": 0.00599576,
    "omega": 1.269,
    "omega_025": -0.496,
    "omega_estimable": true,
    "omega_invariants_ok": true
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "adverse_event": "long qt syndrome",
    "universe": "all reports",
    "n11_tot": 1336,
    "n111": 5,
    "expected_E111": 2.17,
    "n10_tot": 45159,
    "n101": 48,
    "n01_tot": 132284,
    "n011": 89,
    "n00_tot": 20875380,
    "n001": 2348,
    "n_reports_total": 21054159,
    "cell_partition_delta": 0,
    "cell_event_partition_delta": 0,
    "estimable": true,
    "ROR": 31.822,
    "ROR_lo95": 13.212,
    "ROR_hi95": 76.647,
    "f11": 0.00374251,
    "f10": 0.00106291,
    "f01": 0.00067279,
    "f00": 0.00011248,
    "g11": 0.00162216,
    "omega": 1.044,
    "omega_025": -0.518,
    "omega_estimable": true,
    "omega_invariants_ok": true
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "adverse_event": "long qt syndrome",
    "universe": "class-restricted",
    "n11_tot": 61,
    "n111": 1,
    "expected_E111": 0.07,
    "n10_tot": 945,
    "n101": 0,
    "n01_tot": 6902,
    "n011": 1,
    "n00_tot": 81812,
    "n001": 99,
    "n_reports_total": 89720,
    "cell_partition_delta": 0,
    "cell_event_partition_delta": 0,
    "estimable": true,
    "ROR": 14.926,
    "ROR_lo95": 2.049,
    "ROR_hi95": 108.756,
    "f11": 0.01639344,
    "f10": 0.0,
    "f01": 0.00014489,
    "f00": 0.00121009,
    "g11": 0.00121009,
    "omega": 1.386,
    "omega_025": -2.397,
    "omega_estimable": true,
    "omega_invariants_ok": true
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "adverse_event": "long qt syndrome",
    "universe": "class-restricted (Opioid Agonist)",
    "n11_tot": 228,
    "n111": 0,
    "expected_E111": 0.07,
    "n10_tot": 10219,
    "n101": 3,
    "n01_tot": 6573,
    "n011": 0,
    "n00_tot": 341978,
    "n001": 65,
    "n_reports_total": 358998,
    "cell_partition_delta": 0,
    "cell_event_partition_delta": 0,
    "estimable": false,
    "ROR": null,
    "ROR_lo95": null,
    "ROR_hi95": null,
    "f11": 0.0,
    "f10": 0.00029357,
    "f01": 0.0,
    "f00": 0.00019007,
    "g11": 0.00029357,
    "omega": -0.181,
    "omega_025": -10.505,
    "omega_estimable": true,
    "omega_invariants_ok": true
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "adverse_event": "rash",
    "universe": "class-restricted (Opioid Agonist)",
    "is_negative_control": true,
    "n11_tot": 228,
    "n111": 8,
    "expected_E111": 11.59,
    "n10_tot": 10219,
    "n101": 103,
    "n01_tot": 6573,
    "n011": 196,
    "n00_tot": 341978,
    "n001": 17389,
    "n_reports_total": 358998,
    "cell_partition_delta": 0,
    "estimable": true,
    "ROR": 0.701,
    "ROR_lo95": 0.346,
    "ROR_hi95": 1.42,
    "f11": 0.03508772,
    "f10": 0.01007926,
    "f01": 0.02981896,
    "f00": 0.0508483,
    "g11": 0.0508483,
    "omega": -0.509,
    "omega_025": -1.721,
    "omega_estimable": true,
    "omega_invariants_ok": true,
    "neg_control_passes_omega025_le0": true
   }
  ],
  "twosides_qt_rows": [
   {
    "pair": "METHADONE + FLUOXETINE",
    "meddra_term": "Electrocardiogram QT prolonged",
    "A": 20,
    "B": 555,
    "C": 10,
    "D": 5740,
    "PRR": 20.0,
    "PRR_error": 0.385,
    "PRR_ci95_approx": [
     9.407,
     42.52
    ],
    "mean_reporting_frequency": 0.034783
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "meddra_term": "Torsade de pointes",
    "A": 10,
    "B": 565,
    "C": 1,
    "D": 5749,
    "PRR": 100.0,
    "PRR_error": 1.048,
    "PRR_ci95_approx": [
     12.824,
     779.813
    ],
    "mean_reporting_frequency": 0.017391
   },
   {
    "pair": "METHADONE + FLUOXETINE",
    "meddra_term": "Long QT syndrome",
    "A": 1,
    "B": 574,
    "C": 4,
    "D": 5746,
    "PRR": 2.5,
    "PRR_error": 1.117,
    "PRR_ci95_approx": [
     0.28,
     22.331
    ],
    "mean_reporting_frequency": 0.001739
   }
  ]
 },
 "_note": "Bulk arrays (full database provenance, 64-compound registry, 48-row ClinPGx matrix, 30-gene GTEx panel, FAERS rows, Top-10 listings, INCB exclusion rows) are omitted here; their compressed form is in the six source tables below."
}
```


===== SOURCE DATA C4: experiment/tables/table4_clinpgx_psych_overlap.md (numeric reference only - do NOT copy this layout; compress to the template in report_schema.md 1.3) =====
## 4b. Open Targets psychiatric enrichment (one-sided Fisher, BH-FDR)

| disease | network_genes | disease_genes_score_ge_0.3 | overlap | expected_overlap | odds_ratio | p_value | fdr_bh | significant_fdr_0.05 |
|---|---|---|---|---|---|---|---|---|
| MDD | 57 | 317 | 19 | 0.93 | 32.122 | 2.17e-20 | 2.17e-19 | True |
| Bipolar disorder | 57 | 168 | 15 | 0.49 | 45.028 | 9.13e-19 | 4.57e-18 | True |
| Pain | 57 | 286 | 16 | 0.84 | 27.712 | 1.02e-16 | 3.39e-16 | True |
| Schizophrenia | 57 | 350 | 16 | 1.02 | 22.327 | 2.45e-15 | 6.13e-15 | True |
| Respiratory depression | 57 | 3 | 3 | 0.01 | nan | 2.37e-08 | 4.74e-08 | True |
| Opioid use disorder | 57 | 13 | 4 | 0.04 | 162.969 | 4.6e-08 | 7.66e-08 | True |
| Peripheral nervous system disorder | 57 | 746 | 11 | 2.18 | 6.087 | 8.82e-06 | 1.26e-05 | True |
| ADHD | 57 | 275 | 7 | 0.8 | 10.017 | 1.49e-05 | 1.86e-05 | True |
| Neuropathic pain | 57 | 54 | 4 | 0.16 | 29.272 | 1.86e-05 | 2.07e-05 | True |
| Substance use disorder | 57 | 121 | 2 | 0.35 | 5.905 | 0.0488 | 0.0488 | True |

## 4c. ClinicalTrials.gov co-use exclusion audit

| n_trials | n_excluding_opioid_or_benzo_couse | pct_excluding_couse | n_excluding_suicidality |
|---|---|---|---|
| 695 | 292 | 42.0 | 262 |

===== SOURCE DATA C5: experiment/tables/table5_faers_disproportionality.md (numeric reference only - do NOT copy this layout; compress to the template in report_schema.md 1.3) =====
# Table 5. openFDA FAERS disproportionality and stress tests

**Primary metric (fixed): class-restricted ROR [95% CI] + all-reports ROR [95% CI] + absolute reporting rates f11/f10/f01/f00.** The absolute reporting rates are shown for the class-restricted universe, which is the one the Omega validation below licenses.

## 5a. Primary metric

| pair | adverse_event | neg_control | class-restricted ROR [95% CI] | all-reports ROR [95% CI] | f11 (both drugs) | f10 (A only) | f01 (B only) | f00 (neither) | Omega025 (class-restr.) | Omega025 (all reports) |
|---|---|---|---|---|---|---|---|---|---|---|
| FENTANYL + BUPRENORPHINE | respiratory depression | False | 1.379 [0.966, 1.969] | 14.346 [10.329, 19.926] | 0.9086% | 0.9607% | 0.3690% | 0.6474% | -0.679 | -1.172 |
| FENTANYL + BUPRENORPHINE | rash | True | 0.256 [0.191, 0.344] | 0.33 [0.246, 0.442] | 1.3189% | 2.3439% | 6.5194% | 5.6243% | -2.788 | -2.836 |
| METHADONE + FLUOXETINE | serotonin syndrome | False | 1.42 [0.197, 10.257] | 15.8 [10.043, 24.856] | 1.6393% | 1.5873% | 1.6372% | 1.1148% | -4.033 | -1.517 |
| METHADONE + FLUOXETINE | rash | True | 1.046 [0.255, 4.284] | 0.754 [0.531, 1.071] | 3.2787% | 0.5291% | 2.3616% | 3.2342% | -2.577 | -0.983 |
| FENTANYL + LORAZEPAM | respiratory depression | False | 0.795 [0.56, 1.128] | 9.441 [6.801, 13.107] | 0.5294% | 0.9865% | 0.4339% | 0.5554% | -1.477 | -1.835 |
| FENTANYL + LORAZEPAM | rash | True | 0.615 [0.531, 0.712] | 0.983 [0.854, 1.132] | 3.1100% | 2.2576% | 9.3390% | 5.7217% | -1.825 | -0.696 |
| PHENTERMINE + FLUVOXAMINE | respiratory depression | False | not estimable (0 co-exposed reports) | not estimable (0 co-exposed reports) | - | - | - | - | nan | -10.352 |
| PHENTERMINE + FLUVOXAMINE | rash | True | not estimable (0 co-exposed reports) | not estimable (0 co-exposed reports) | - | - | - | - | nan | -10.495 |

## 5b. Full four-cell counts and Noren Omega, per universe

| pair | adverse_event | universe | n11_tot | n111 | n10_tot | n101 | n01_tot | n011 | n00_tot | n001 | cell_partition_delta | g11 | expected_E111 | omega | omega_025 | omega_estimable | omega_invariants_ok |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| FENTANYL + BUPRENORPHINE | respiratory depression | all reports | 4237 | 36 | 111863 | 1139 | 121453 | 424 | 20816606 | 11003 | 0 | 0.01308772 | 55.45 | -0.616 | -1.172 | True | True |
| FENTANYL + BUPRENORPHINE | respiratory depression | class-restricted | 3412 | 31 | 96804 | 930 | 92416 | 341 | 166366 | 1077 | 0 | 0.00960704 | 32.78 | -0.079 | -0.679 | True | True |
| FENTANYL + BUPRENORPHINE | rash | all reports | 4237 | 45 | 111863 | 2423 | 121453 | 6591 | 20816606 | 654424 | 0 | 0.05426791 | 229.93 | -2.34 | -2.836 | True | True |
| FENTANYL + BUPRENORPHINE | rash | class-restricted | 3412 | 45 | 96804 | 2269 | 92416 | 6025 | 166366 | 9357 | 0 | 0.06519434 | 222.44 | -2.293 | -2.788 | True | True |
| METHADONE + FLUOXETINE | serotonin syndrome | all reports | 1336 | 19 | 45159 | 297 | 132284 | 2452 | 20875380 | 16457 | 0 | 0.02412107 | 32.23 | -0.747 | -1.517 | True | True |
| METHADONE + FLUOXETINE | serotonin syndrome | class-restricted | 61 | 1 | 945 | 15 | 6902 | 113 | 81812 | 912 | 0 | 0.02104789 | 1.28 | -0.25 | -4.033 | True | True |
| METHADONE + FLUOXETINE | rash | all reports | 1336 | 32 | 45159 | 588 | 132284 | 3798 | 20875380 | 659065 | 0 | 0.0315714 | 42.18 | -0.393 | -0.983 | True | True |
| METHADONE + FLUOXETINE | rash | class-restricted | 61 | 2 | 945 | 5 | 6902 | 163 | 81812 | 2646 | 0 | 0.03234244 | 1.97 | 0.016 | -2.577 | True | True |
| FENTANYL + LORAZEPAM | respiratory depression | all reports | 6419 | 36 | 109681 | 1139 | 174355 | 684 | 20763704 | 10743 | 0 | 0.0137235 | 88.09 | -1.279 | -1.835 | True | True |
| FENTANYL + LORAZEPAM | respiratory depression | class-restricted | 6045 | 32 | 94171 | 929 | 15901 | 69 | 242881 | 1349 | 0 | 0.00986503 | 59.63 | -0.888 | -1.477 | True | True |
| FENTANYL + LORAZEPAM | rash | all reports | 6419 | 199 | 109681 | 2269 | 174355 | 7447 | 20763704 | 653568 | 0 | 0.04271171 | 274.17 | -0.461 | -0.696 | True | True |
| FENTANYL + LORAZEPAM | rash | class-restricted | 6045 | 188 | 94171 | 2126 | 15901 | 1485 | 242881 | 13897 | 0 | 0.09339035 | 564.54 | -1.584 | -1.825 | True | True |
| PHENTERMINE + FLUVOXAMINE | respiratory depression | all reports | 2 | 0 | 13012 | 4 | 2438 | 12 | 21038707 | 12586 | 0 | 0.00492207 | 0.01 | -0.028 | -10.352 | True | True |
| PHENTERMINE + FLUVOXAMINE | respiratory depression | class-restricted | 0 | 0 | 404 | 0 | 80 | 2 | 358514 | 2377 | 0 | nan | nan | nan | nan | False | None |
| PHENTERMINE + FLUVOXAMINE | rash | all reports | 2 | 0 | 13012 | 330 | 2438 | 62 | 21038707 | 663091 | 0 | 0.03151767 | 0.06 | -0.171 | -10.495 | True | True |
| PHENTERMINE + FLUVOXAMINE | rash | class-restricted | 0 | 0 | 404 | 14 | 80 | 3 | 358514 | 17679 | 0 | nan | nan | nan | nan | False | None |

## 5c. Omega negative-control validation

- Formula: Noren et al. 2008; g11 = 1 - 1/(max(r00,r10) + max(r00,r01) - r00 + 1) over the four mutually exclusive drug-exposure strata; E111 = g11 * n11_tot
- Status: **validated_both_universes**
- Invariants asserted on every row: g11 >= f00, g11 >= f10, g11 >= f01 (tol 1e-12), asserted on every computed row; rows passing = 14, rows not estimable = 2

| universe | rows | rows with Omega025 <= 0 | all pass | failing pairs |
|---|---:|---:|---|---|
| all reports | 4 | 4 | YES | - |
| class-restricted | 3 | 3 | YES | - |

The rash negative control (Omega025 <= 0) passes on 4/4 estimable pairs in the all reports universe; 3/3 estimable pairs in the class-restricted universe. The class-restricted column is the licensed comparison: in the all-reports universe the control is contaminated by indication and co-reporting channelling, so Omega there is read only alongside its class-restricted value. A pair with no co-exposed reports in a universe has no estimable Omega there and is excluded from that universe's denominator rather than counted as a pass.

Negative control = `rash`. The comparable-universe restriction re-runs each contingency table inside the relevant pharmacologic class. Rows with `estimable = False` have zero co-exposed reports of the event, so no ROR is defined and none is reported; Omega is still defined there because its expectation is built from the single-drug strata, and those rows are marked by `omega_estimable`.

===== REJECTION CHECKLIST (verify each line against your draft; if anything above conflicts with it, this checklist wins) =====
1. First two characters of the reply are '# '. Nothing precedes the title, and the title itself contains no spelled-out number: 'Twenty-Two Databases' fails, '22 Databases' passes, and leaving the count out of the title passes too.
2. Exactly 6 lines begin with '![' and end with '.png)': fig1 in Section 2.1, fig2 in Section 3, fig3 in Section 4.1, fig4 in Section 4.2, fig5 in Section 4.3, fig6 in Section 4.4 - each AFTER that (sub)section's first paragraph, never directly under its heading. Section 3 has no subsections and is where this is failed most often: write '## 3. ...', then the opening paragraph, then the fig2 image line.
   WRONG: **Fig1: Per-compound database record coverage ...**
   RIGHT: ![Fig1: Per-compound database record coverage ...](experiment/figures/fig1_pipeline_coverage.png)
   Table captions are bold; figure captions are never bold, and the image line is never wrapped in '**'. It stands alone and its first character is '!'. Search your draft for 'Fig1:' through 'Fig6:' and confirm each sits inside a standalone '![...](...)' line.
   fig5 and fig6 are the two most often dropped. Write these two lines literally, each on its own line, inside Sections 4.3 and 4.4:
   ![Fig5: <caption>](experiment/figures/fig5_psych_clinpgx_gtex.png)
   ![Fig6: <caption>](experiment/figures/fig6_faers_stress_evidence_tiers.png)
   EVERY IMAGE LINE HAS PROSE OF ITS OWN SUBSECTION ABOVE IT. A heading followed straight by a figure is a build failure.
   WRONG: ### 4.1 High-risk psychiatric co-medication: METHADONE + FLUOXETINE   then immediately   ![Fig3: ...](...)
   RIGHT: ### 4.1 ...   then the first paragraph of 4.1   then ![Fig3: ...](...)
   The finished draft carries exactly 6 image lines before '## References' - one per figure, each in the single section named above - so check the count as you close the body. Section 5 is prose only, and every figure has already appeared by then.
3. Exactly 17 placeholder lines, one per table, each written once, in the section Rule 0 assigns it, directly under the paragraph that discusses it. Your reply contains no pipe character '|' at all, no bold '**Table ...**' caption and no table footnote: captions, tables and footnotes are injected for you. No placeholder after '## References'.
4. LENGTH IS COUNTED IN SENTENCES, BECAUSE THAT IS WHAT YOU CAN VERIFY. The body is **103-113 sentences**, and **no sentence exceeds 26 words**. That arithmetic keeps your prose inside 2,540-2,740 words; the 17 injected captions and footnotes add 810 more, giving a compiled body of 3,350-3,550 words. Anything outside 3,300-3,600 words is a build warning and does not ship, and the PDF must be <= 14 A4 pages. No paragraph of yours runs past 88 words: the longest paragraph in the last rejected draft was 328 words, which is four paragraphs' worth of budget spent in one.
   COUNT THE SENTENCES OF EACH SECTION BEFORE YOU ANSWER. This is the whole budget, and a draft that respects it cannot overshoot:
     Abstract             1 paragraph  x 8 sentences  =   8
     1. Introduction      3 paragraphs x 3 sentences  =   9
     2.1 / 2.2 / 2.3      2 paragraphs x 3-4 sentences = 21
     3.                   7 paragraphs x 3 sentences  =  21
     4.1 4 x 3, 4.2 3 x 3, 4.3 3 x 4 + 1 x 3, 4.4 2 x 3 = 42
     5.                   3 paragraphs x 3 sentences  =   9
                                                   total 110
   Equivalent prose-word ceilings, injected captions and footnotes excluded, and NOT ONE OF THEM IS A SUGGESTION: Abstract 200, Introduction 230, Section 2 (all three subsections) 490, Section 3 490, Section 4 1,070, Section 5 335 - 2,815 words in all. The 17 injected captions and 12 footnotes measure 810 words, so 2,655 of your words compile to a body of about 3,465 and a PDF of 13-14 pages. Drafts of this manuscript come in at 3,900 prose words, which compiles to 4,700 and does not ship.
   Drafts of this manuscript overrun every one of these, most often Section 4 by about 260 words, Section 2 by about 150 and the Abstract by about 60. When a section is over, delete qualifying clauses, merge two sentences into one, and cut every sentence that repeats a value already in a table of that section; never delete a required placeholder, figure, anchor value, PMID or citation to buy room.
   IF YOUR DRAFT RUNS PAST 3,550 COMPILED WORDS, CUT IN THIS ORDER, and stop as soon as you are inside: (1) every clause that repeats a rank, score, ROR, Omega, TPM or cell count that a table of the same section already prints; (2) the second half of any sentence that restates what the first half said; (3) qualifying clauses such as 'which is to say', 'it should be noted that', 'taken together'. Never cut a placeholder, a figure line, an anchor value, a PMID or a citation.
   THE CHEAPEST 250 WORDS TO CUT: a value printed in a table of the same section is NOT restated in prose. Name the finding and cite the table. Sections 4.3 and 4.4 are where this is violated worst - every ROR, Omega, n111, E111, TPM, odds ratio, per-axis score and phenoconversion-cell count is already a cell of Table 4a, 4b, 4d, 5a or 6a.
   WRONG: FENTANYL + BUPRENORPHINE respiratory depression reaches ROR = 1.379 (95% CI 0.966-1.969), Omega = -0.079 and Omega025 = -0.679 with n111 = 31 against E111 = 32.78, while FENTANYL + LORAZEPAM reaches ROR = 0.795, Omega = -0.888 and Omega025 = -1.477 with n111 = 32 against E111 = 59.63.
   RIGHT: FENTANYL + BUPRENORPHINE respiratory depression is not super-additive (Omega025 = -0.679), and the PK-sparing contrast sits clearly below expectation too (Table 5a).
   CHECK THE LONGEST SENTENCE OF EVERY PARAGRAPH. The last drafts respected the sentence COUNT and then wrote them at 31-37 words each, which is how a 117-sentence body reached 3,640 words. Any sentence of 27 words or more must be split in two or shortened; a paragraph of 4 sentences is at most 100 words, never 130.
   A LONG SENTENCE IS REPLACED BY ITS SHORTER VERSION, NEVER FOLLOWED BY IT. The last draft wrote the Table 3d paragraph of Section 3 in full and then closed it by giving the same pair counts and means a second time. Within one paragraph each count, mean and share appears once; the Table 3d paragraph ends on why the two fentanyl pairs sit at S_PK = 0.
   THE ABSTRACT IS 8 SENTENCES AND AT MOST 205 WORDS. It carries many required figures, so write it as 8 dense sentences of 22-26 words, not as 10-12 explanatory ones. If it runs past 205 words, cut connective and interpretive phrasing and keep every numeral.
   WRONG (abstract sentence, 41 words): Across the integrated resource, which combined 22 of 22 usable databases into a single harmonised evidence layer retaining 249,554 rows in total, we then proceeded to score each of the 1,261 candidate pairs on four complementary convergence axes.
   RIGHT (abstract sentence, 24 words): Integration of 22/22 usable databases (including TWOSIDES) retained 249,554 integrated pipeline rows, and all 1,261 candidate pairs were scored on four convergence axes.
   WRONG: Taken together, these observations indicate that the convergence score, as it has been constructed here, is able to recover pairs whose pharmacokinetic and pharmacodynamic evidence is mutually reinforcing, and that it does so in a manner which is relatively robust to the particular choice of axis weights.
   RIGHT: The score recovers pairs whose PK and PD evidence is mutually reinforcing, and is robust to the choice of axis weights.
Write at most 6 footnotes of at most 25 words each (Tables 1b, 3c, 3d, 4a, 5a, 6a); Tables 4b and 4c carry none.
5. INLINE NUMBERED CITATIONS AND 32 REFERENCES: cite databases, methods and clinical/PGx studies inline using bracketed numbers ('[1]', '[2, 3]', '[23, 24]', '[31, 32]') at least 15 times across the body prose, and cite at least 5 PubMed-verified PMIDs from clinical_literature ('PMID: 10950475', 'PMID: 24306340', 'PMID: 2122773', 'PMID: 35224799', 'PMID: 15961980', 'PMID: 6106621', 'PMID: 17329992', 'PMID: 28723731'). Reproduce all 32 bracket-numbered reference entries ('[1]' to '[32]') from report_schema.md verbatim (with volumes, issues, pages, DOIs and official URLs) as the LAST thing in the reply. Do not append a self-audit, checklist, compliance note or anything else after them.
6. No internal keys, no 'nan', no non-Latin character, no '||'; potency is 'pChEMBL = X'; LINCS 0.000 is 'null/zero', never 'negative'.
7. No sentence about the manuscript's own construction.
8. ARABIC NUMERALS for every data figure, in the H1 TITLE, the Abstract and the body, including at the start of a sentence: '354 unique INCB entries', '319 single-CID entities', '50 INCB substances', '14 psychiatric co-medications', '64 compounds', '1,261 pairs', '22/22 databases', '249,554 rows', '78,738 rows', '34,623 -> 1,177', '96.6%', '42.0%', '0-6 scale', '0-100 scale'.
   WRONG: Forty-six INCB substances ... one thousand one hundred nine pairs ... ninety-six point six two percent ... a zero-to-one-hundred scale
   RIGHT: The Stage-0 cutoff retains 50 INCB substances ... 1,261 pairs ... 96.6% ... a 0-100 scale
   Search your draft for 'thirteen', 'fourteen', 'eighteen', 'twenty', 'twenty-four', 'forty', 'forty-six', 'forty-eight', 'fifty', 'sixty', 'sixty-four', 'hundred', 'thousand', 'point five': every hit is a build failure. Words for 1-12 are allowed only where they are structural ('two-stage design', 'three core pairs'), never where they report data.
9. THE ABSTRACT IS FACT- AND LOGIC-LOCKED. It must state the objective Stage-0 funnel of 354 unique INCB entries (178 Yellow List 65th edition, 176 Green List 36th edition) -> 319 single PubChem CIDs -> 50 surviving INCB substances (17 Yellow, 33 Green) paired with 14 psychiatric co-medications, giving a 64-compound pool and 1,261 candidate pairs across 22/22 usable databases (including TWOSIDES, retaining 249,554 integrated pipeline rows with BindingDB recovered via official REST). Stale '24 INCB', '38 compounds', '480 pairs', '46 INCB', and '48 INCB' are factually wrong and rejected. Its ablation sentence must run in this direction: of the 215 S_base = 0 cross-MIE pairs, 0/215 enter the S_indirect Top-50 and 5/215 the Top-100, so cross-MIE convergence alone cannot reach the upper ranks, which PK inhibition and ClinPGx evidence drive. No double negative such as 'zero baseline pairs did not enter the indirect top fifty'.
10. NO PIPE CHARACTER ANYWHERE IN YOUR REPLY. Because the tables are injected, a '|' in your text can only come from a table you drew by hand or from the notation '|log2FC|', and both are rejected. Write 'abs(log2FC) >= 1.0' and 'FLUOXETINE inhibits CYP2D6 (pChEMBL = 6.2)' in prose as well. Search your draft for '|' before answering; the count must be zero.
10b. SECTION 3 ALWAYS CARRIES THE LEAKAGE-ABLATION AND DEGREE-CONTROL PARAGRAPH (the paragraph the map calls 3b). It is a required result, not an optional robustness aside, and it is the paragraph most often dropped when a draft runs long. If Section 3 is over its ceiling, shorten other paragraphs; never delete this one. It must state all ten of these figures: S_ClinPGx carries NO FAERS term, the term it would have carried is non-zero on only 12 of 1,261 pairs, restoring it leaves Spearman = 0.9985 with 49 of the Top-50 retained, and FENTANYL + MIDAZOLAM would move from 256 to 117; S_conv correlates with the raw target-degree product at Spearman = 0.7342, an OLS explains 57.75% of its variance, and re-ranking on its residuals leaves METHADONE + FLUOXETINE at rank 5 and FENTANYL + BUPRENORPHINE at 85 (whole-cohort Spearman = 0.4829, 30 of the Top-50 retained) while FENTANYL + LORAZEPAM moves from 1,035 to 335.
   WRONG (the paragraph omitted, or reduced to a claim): Further robustness checks confirmed that the ranking is not driven by pharmacovigilance leakage or by how well studied each drug is.
   RIGHT: S_ClinPGx carries no FAERS term, so the Section 4.4 check is independent of the ranking; the excluded term would have been non-zero on only 12 of 1,261 pairs, and restoring it leaves the ordering intact (Spearman = 0.9985, 49 of the Top-50 retained) while moving FENTANYL + MIDAZOLAM from 256 to 117. Target degree is a real confounder: S_conv tracks the raw degree product at Spearman = 0.7342 and an OLS on it explains 57.75% of the variance. Re-ranking on that model's residuals holds METHADONE + FLUOXETINE at rank 5 and lifts FENTANYL + BUPRENORPHINE to 85 (whole-cohort Spearman = 0.4829, 30 of the Top-50 retained), while FENTANYL + LORAZEPAM moves from 1,035 to 335.
11. THE THREE FRAMES of report_schema.md section 3.0 appear once each, exactly where that section assigns them: the double blind spot in 4.3 paragraph 2, the two-compartment sequence in 4.1 paragraphs 1-2, the three failure modes of automated interaction mining in Section 5 paragraph 1, each set up by the Introduction sentence named there.
   'Frame A', 'Frame B' and 'Frame C' are labels internal to the specification: NEVER write them in the manuscript, and never write a sentence about how a finding is being presented ('reported as an audit protocol rather than suppressed', 'rather than as three apologies'). WRONG: Frame A names the coincidence that matters here: the trial gap and the matrix are two independent gaps.
   RIGHT: The trial-exclusion gap and the phenoconversion matrix are two independent gaps that fall on the same co-exposed patients.
   Every prohibition listed with them holds - in particular no ABCB1 phenoconversion and no blood-brain-barrier or brain-concentration claim. Table 3d's quadrant map is a DESCRIPTIVE landscape of this 1,261-pair cohort: never write the token '2 x 2', never call a quadrant antagonistic, protective or mitigating, and read FENTANYL + LORAZEPAM's both-zero position as lorazepam's 0 Tier-2 affinity edges (missing evidence), not as absent pharmacodynamic liability. The Section 4.1 partner-substitution result (0 of 14 METHADONE partners PK-free, ESCITALOPRAM the only one lower on PK, PD and ClinPGx at once) is a within-cohort database comparison and never prescribing advice. Write that result as '0 of the 14 METHADONE partners are free of a PK edge (11 carry CYP inhibition and 3 carry ABCB1 efflux only)': CLOZAPINE, CITALOPRAM and VENLAFAXINE carry an ABCB1 efflux edge and no CYP inhibition at all, so '0 are free of a CYP inhibition edge' is false and is a build failure.
   SECTION 2.1 SAYS IN ONE SENTENCE WHY THESE 14 CO-MEDICATIONS. Directly after the sentence that pairs the 50 surviving INCB substances with the 14 psychiatric co-medications, write exactly one more sentence giving the composition of that set, and no second sentence about it anywhere: the 14 comprise 10 major monoaminergic antidepressants (6 SSRI, 2 SNRI, 1 NDRI, 1 TCA) and 4 representative antipsychotics (1 FGA, 3 SGA), selected as the first-line clinical co-medication classes that map directly onto the 63-gene CNS/PK panel and onto the CYP-inhibition, receptor and ion-channel axes (full 14-drug panel in Table 3e). Never expose raw local paths such as 'experiment/tables/table1_incb_database_provenance.md' in prose. This single sentence is the one place in the manuscript allowed to exceed 26 words - up to 45 - because it is a compressed enumeration. Name no individual drug of the 14 inside it.
   RIGHT: These 14 comprise 10 monoaminergic antidepressants (6 SSRI, 2 SNRI, 1 NDRI, 1 TCA) and 4 representative antipsychotics (1 FGA, 3 SGA), the first-line clinical co-medication classes mapping directly onto the 63-gene CNS/PK panel and its CYP-inhibition, receptor and ion-channel axes (full 14-drug panel in Table 3e).
   WRONG: The 14 psychiatric co-medications are commonly co-prescribed drugs, among them fluoxetine, sertraline and haloperidol.
   RETIRED PANELS (DO NOT CITE): in Section 2.1 cite Fig1 with no panel letter, and keep the CTD figures out of 2.1:
   WRONG: Fig1 Panel A carries the 22/22 database provenance and Fig1 Panel B the 34,623 -> 1,177 CTD reduction.
   RIGHT: Per-compound record coverage across databases is plotted in Fig1, and database provenance by functional group is given in Table 1a.
   Fig2 has ONLY Panels A (ablation) and B (GEO volcano) - cite Table 3d for the quadrant landscape (never 'Fig2 Panel C'); Fig5 is a SINGLE panel (Open Targets 63-gene panel check) - cite Table 4a for ClinPGx and Table 6a for GTEx (never 'Fig5 Panel B' or 'Fig5 Panel C').
   Section 4.1 paragraph 4 is the compressed METHADONE partner-mitigation contrast, directly followed by <<TABLE_3e>>: of 14 partners, 0 are free of a PK edge (11 CYP inhibition, 3 ABCB1 efflux only), only ESCITALOPRAM (rank 168/1,261, S_conv 29.934, S_PK 15.385, single CYP2C19 edge at pChEMBL = 5.5) is lower on PK, PD and ClinPGx at once, while SERTRALINE carries identical S_PK = 73.077 and higher S_ClinPGx = 97.199 (Table 3e); the 2026-12-14 FAERS check for METHADONE + ESCITALOPRAM is sparse (396 all-reports co-exposures, 2 serotonin-syndrome reports; 1 of 19 class-restricted; Omega025 < 0 in both); write it as 'too sparse to evaluate, not evidence of safety'. Never write 'safer'.
12. THE TWO RESIDUAL ERRATA OF THE PREVIOUS VERSION. (a) The INCB sources are the 'Yellow List' (65th edition) and the 'Green List' (36th edition), and the two tracks are 'Yellow List x Green List' (561 pairs) and 'INCB x psychiatric' (700 pairs). The word 'Ladder' must not appear: 'Yellow-Ladder' and 'Green-Ladder' are build failures. (b) Metaboliser phenotypes are UPPER CASE everywhere, prose included: 'IM/NM', 'PM', 'UM', and the shifts as 'IM/NM -> PM' and 'UM -> IM'. WRONG: each shifting an im/nm to pm and um to im. RIGHT: each shifting IM/NM -> PM and UM -> IM. (c) The paragraph that introduces Table 4a is mechanistic prose: it names which substrate is converted by which inhibitor and what that means for the patient, and it carries no cell, gene or row tallies at all - that arithmetic belongs to the table's injected footnote, which is written for you. Write it like this: the converting cells are METHADONE CYP2D6, CYP2C19 and CYP3A4 under fluoxetine, each shifting IM/NM -> PM and UM -> IM, so a genotypic normal or intermediate metaboliser becomes a functional poor metaboliser by co-medication alone. Every converting cell of Table 4a is a METHADONE row under fluoxetine; keep fentanyl out of the phenoconversion sentence entirely and let Table 4a speak for the matrix.
13. THE THREE RESIDUAL ERRATA OF THE LAST VERSION, each an instant build failure. (a) No drafting instruction may appear as manuscript text: in Section 4.3, name the enriched disorders themselves and never describe how many of them the prose is allowed to name - the word 'illustrative' is rejected anywhere in the document. (b) The database is the CTD (Comparative Toxicogenomics Database); the transposition 'CDT' is rejected. (c) In the Noren estimator the co-exposed stratum size is n11_tot and its event count is n111; the token 'n111_tot' is rejected.
14. THE FOUR RESIDUAL ERRATA OF THE LAST VERSION, each an instant build failure.
   (0) THE MANUSCRIPT NEVER REFERS TO ITS OWN PROSE, and never says how many items it is naming. In Section 4.3, state the enrichment as a finding about the disorders. WRONG: all 6 psychiatric disorders are enriched, of which the prose names MDD (19/57, OR 32.122) and opioid use disorder. RIGHT: all 6 psychiatric disorders are enriched at BH-FDR < 0.05 in the 57-gene network, most strongly MDD (19/57, OR 32.122) and opioid use disorder (4/57, OR 162.969). The strings 'the prose names', 'of which the prose' and 'no more than three of them' are rejected.
   (a) S_TX IS THE TRANSCRIPTOMIC AXIS. The Abstract must name the four axes as pharmacokinetic, pharmacodynamic-AOP, transcriptomic and clinical-pharmacogenomic. WRONG: the four-axis convergence score combines PK, PD-AOP, toxicity and ClinPGx terms. RIGHT: the four-axis convergence score combines pharmacokinetic, pharmacodynamic-AOP, transcriptomic and clinical-pharmacogenomic terms. Toxicity is the endpoint the whole score predicts, never one of its four terms, and the word 'transcriptomic' must appear in the Abstract.
   (b) THE HEAVIEST WEIGHT IS ON S_PD_AOP, NOT S_PK. S_conv = 0.25 * S_PK + 0.30 * S_PD_AOP + 0.20 * S_TX + 0.25 * S_ClinPGx, so 0.30 on the pharmacodynamic/AOP axis is the largest single weight. WRONG: S_conv = 0.25 * S_PK + 0.30 * S_PD_AOP + 0.20 * S_TX + 0.25 * S_ClinPGx weights pharmacokinetic amplification most heavily. RIGHT: the four weights were fixed before scoring, with the pharmacodynamic and AOP axis carrying the largest single weight at 0.30. Do not give the heaviest, largest or dominant weight to PK or to exposure anywhere in the document.
   (c) SECTION 2.1 HOLDS TABLES 1a, 1b AND 1c AND NOTHING ELSE. Tables 2a and 2b are printed under Section 2.2, and 2.1 carries no sentence about CTD filtering, the GEO cuts, orthologs or GDS5047: '34,623', '1,177', '96.6%', 'abs(log2FC)', 'ortholog', 'sensitivity cut' and 'GDS5047' must not appear anywhere in 2.1. That whole accounting belongs to 2.2 alone.
   (d) NO PARENTHETICAL ABOUT HOW A ROW OR A TABLE CAME TO EXIST. The phrase 'merged row' or 'merged rows' is rejected anywhere, and so is any sentence about a table having been compressed, merged, injected or assigned a budget.
15. S_BASE RUNS 0-6, NOT 0-5. The observed range of the direct shared-target count in the 1,261-pair table is 0 to 6, so Section 2.3 writes 'an integer 0-6 scale'. The strings '0-5 scale' and '0-5 integer' are rejected wherever they appear.
16. THE TWO NEW AUDITS OF SECTION 3 PARAGRAPH 3b (3 sentences, no table, no figure; every figure below is locked and must be printed exactly).
   (a) FAERS is NOT in the Stage-1 score. S_ClinPGx is (0.40/0.75) * norm(shared_pgx_genes_unique) + (0.35/0.75) * norm(psych_mean_score * psych_network_genes), with no FAERS term, so the Section 4.4 post-marketing check is independent of the ranking that chose the pairs - say that in one clause. The sensitivity analysis gives the cost of that exclusion: the term would have been non-zero on only 12 of 1,261 pairs, and restoring it under the earlier 0.40/0.35/0.25 weighting gives Spearman = 0.9985 against the shipped ordering with 49 of the Top-50 retained. METHADONE + FLUOXETINE never carried the term and holds rank 3 of 1,261 either way; FENTANYL + MIDAZOLAM did carry it, sits at 256 under the shipped score and would sit at 117 with the term restored, which is why it is no longer a portfolio pair.
   (b) BECAUSE OF (a), state Core Pair 1's selection basis as pharmacology and cross-MIE evidence: FENTANYL + BUPRENORPHINE is the top-ranked Yellow x Green pair under the direction-agnostic Track-1 rule, converging on 4 shared direct targets (OPRM1, OPRK1, OPRD1, KCNH2), 1 cross-MIE link and 21 shared key events, with S_PK = 0.0 because no CYP or transporter edge between the two is measured. Say in the same sentence that the convergence is bidirectional - a full OPRM1 agonist with a partial agonist/antagonist can deepen the shared respiratory and KCNH2 liability or blunt analgesia - and that Track 1 admits potentiating and opposing pairs alike. The PK-isolating LORAZEPAM substitution is stated against FENTANYL + MIDAZOLAM (rank 256, S_PK = 23.077), never against Core Pair 1, which carries S_PK = 0.0 itself. Say what the pair IS and move on - never write a sentence about the manuscript's own sentences.
   (c) Target-degree confounding control: S_conv correlates with the raw target-degree product at Spearman = 0.7342 and an OLS on log1p(n_targets_a), log1p(n_targets_b) and their interaction explains 57.75% of its variance. Re-ranking all 1,261 pairs on that model's residuals leaves METHADONE + FLUOXETINE at rank 5 and FENTANYL + BUPRENORPHINE at 85 (whole-cohort Spearman = 0.4829, 30 of the Top-50 retained); FENTANYL + LORAZEPAM moves from 1,035 to 335, which separates lorazepam's 0 Tier-2 target edges as missing evidence from genuine absence of convergence.
   Never call either audit a validation of the score, never write that the leakage-free or degree-controlled ranking is the correct one, and never use the degree control to upgrade FENTANYL + LORAZEPAM, whose role stays the pre-declared PK-sparing contrast at its shipped rank of 1,033.
17. SECTION 4.3 OPEN TARGETS AND EMPIRICAL PGX COHORTS: (a) Do NOT claim MDD OR = 32.122 against 19,500 genes only to retract it; introduce Open Targets concisely from the start as a 63-gene panel-background consistency check (46 of 57 network genes belong to the pre-declared 63-gene CNS/PK panel; 0 of 10 nervous-system terms reach p < 0.05; Table 4b, Fig5 [16]), and shift the main axis of psychiatric linkage to DailyMed FDA indications/warnings [20], CTD therapeutic literature [8], and ClinicalTrials.gov (292/695 = 42.0% co-use exclusion, 262 suicidality exclusion; Table 4c [17]). (b) Section 4.3 opens on the ClinPGx paragraph, so its four tables print in manifest order 4a, 4b, 4c, 4d. In that first paragraph, connect the ClinPGx phenoconversion shifts (IM/NM -> PM, UM -> IM; Table 4a [14, 15]) to the PubMed-verified patient cohort measurements: CYP2B6\*6/\*6 methadone patients showing longer QTc (439 vs 421 ms, +18 ms, p = 0.017; OR = 4.5, 95% CI 1.2-17.7, n = 179; PMID: 17329992 [29]) and 1.93-fold higher steady-state C/D ratio (17.8 vs 9.2 nmol/L/mg, p < 0.001, n = 62 / 155 samples; PMID: 28723731 [30]).
18. THE FOUR RESIDUAL ERRATA OF VERSION 8, each an instant build failure.
   (a) STAR ALLELES CARRY ESCAPED ASTERISKS. A bare '*' opens Markdown emphasis, so the allele is deleted from the compiled PDF and DOCX. Write CYP2B6\*6/\*6, non-\*6/\*6 and UGT2B15\*2/\*2, in the Abstract and everywhere else. (A post-processing pass escapes any allele asterisk you miss, so this can no longer fail the build, but write it correctly.)
   (b) ONE BLANK LINE BETWEEN EVERY REFERENCE ENTRY, so [1] to [32] render as 32 separate entries instead of one run-on paragraph. Consecutive '[N] ...' lines with no blank line between them fail the build.
   (c) SECTION 4.3 CARRIES THE 63-GENE PANEL-BACKGROUND REFIT ONLY. The genome-wide gene-universe background is retired, and so is every odds ratio and BH-FDR enrichment claim computed against it: '32.122', '162.969', '19,500' and any sentence reporting a psychiatric disorder as enriched are rejected.
   WRONG: Open Targets serves only as a panel-background consistency check in which 0 of 10 terms reach p < 0.05. All 10 nervous-system terms are enriched at BH-FDR < 0.05 in the 57-gene network, most strongly MDD (19/57, OR 32.122) and opioid use disorder (4/57, OR 162.969).
   RIGHT: Because 46 of the 57 network genes originate from the pre-declared 63-gene CNS/PK panel, Open Targets serves only as a panel-background consistency check in which 0 of 10 nervous-system terms reach p < 0.05 (Table 4b, Fig5 [16]). The primary clinical axis of psychiatric disease linkage rests on DailyMed [20], CTD [8] and the ClinicalTrials.gov exclusion audit (292 of 695, 42.0%, 262 suicidality; Table 4c [17]).
   (d) A PARAGRAPH ENDS ON ITS LAST PIECE OF EVIDENCE, never on a sentence stating what the paragraph is allowed to say.
   WRONG: This is a within-cohort database comparison and never prescribing guidance, no claim may be made about any drug outside the cohort, the sparse FAERS cell may never be read as evidence of safety, and the word safer may not be used of any pair, the permitted framing being a relatively lower-burden contrast within this cohort.
   RIGHT: In both tracks the lower-burden partner is the one that removes pharmacokinetic edges, and in both tracks the receptor-level liability is untouched.
19. THE EXCLUDED DATA-DRIVEN RANK-1 PAIR IS MDMA + FLUOXETINE, in Section 3 and again in the Section 5 direction-blindness item. S_conv = 66.246 and S_base = 5 are its scores. METHADONE + FLUOXETINE is core pair 2 at rank 3 with S_conv = 60.178: it was selected for the deep dive, never excluded and never self-contradictory.
   WRONG: The data-driven rank-1 pair METHADONE + FLUOXETINE (S_conv = 66.246, S_base = 5) is excluded because fluoxetine's SLC6A4 blockade counteracts the SERT-dependent MDMA neurotoxicity its CYP inhibition would amplify.
   RIGHT: The data-driven rank-1 pair MDMA + FLUOXETINE (S_conv = 66.246, S_base = 5) is excluded because fluoxetine's SLC6A4 blockade counteracts the SERT-dependent MDMA neurotoxicity its CYP inhibition would amplify.
   WRONG: Direction blindness: the data-driven rank-1 pair METHADONE + FLUOXETINE scores highest because convergence counts shared mechanism without a sign.
   RIGHT: Direction blindness: the data-driven rank-1 pair MDMA + FLUOXETINE scores highest because convergence counts shared mechanism without a sign.
   Search the finished draft for '66.246' and for 'rank-1': every hit must name MDMA + FLUOXETINE.
   THE SENTENCE CARRYING 66.246 MUST END BEFORE METHADONE + FLUOXETINE IS NAMED. Even when the attribution is correct, one sentence may never hold both 66.246 and METHADONE + FLUOXETINE: close the exclusion sentence with a full stop, then open a new sentence for the retained pairs. This applies in the Abstract, in Section 3 and anywhere else the two are discussed together, and it is the single most frequent build failure of this task.
   WRONG: Stage 1 filtered the data-driven rank-1 pair MDMA + FLUOXETINE (S_conv = 66.246) for a PK-PD self-contradiction and retained three core combinations: METHADONE + FLUOXETINE (S_conv = 60.178), FENTANYL + BUPRENORPHINE (S_conv = 32.199) and FENTANYL + LORAZEPAM.
   RIGHT: Stage 1 filtered the data-driven rank-1 pair MDMA + FLUOXETINE (S_conv = 66.246) for a PK-PD self-contradiction. The three retained core combinations are METHADONE + FLUOXETINE (S_conv = 60.178), FENTANYL + BUPRENORPHINE (S_conv = 32.199) and FENTANYL + LORAZEPAM.
   WRONG: Excluding MDMA + FLUOXETINE (66.246), the highest-scoring retained pair is METHADONE + FLUOXETINE at rank 3.
   RIGHT: The data-driven rank-1 pair MDMA + FLUOXETINE (66.246) is excluded. The highest-scoring retained pair is METHADONE + FLUOXETINE at rank 3.
   Section 5 also carries no sentence about how its own limitations are distributed across the document.
   WRONG: The six declared limitation classes are consolidated here and none is re-argued in Sections 2-4.
   RIGHT: The six declared limitation classes are consolidated here.
20. STAGE-0 OBJECTIVE FUNNEL (replaces the retired 24-compound purposive sample), stated in Section 2.1's first paragraph, and what the Stage-0 cutoff excludes, stated in Table 6b's third row. Starting from all 354 unique entries in the INCB Yellow List 65th edition (178) and Green List 36th edition (176), 35 non-entity entries (28 statistical codes, 5 mixtures, 2 structural ambiguities) are excluded to give 319 PubChem single-CID entities (145 Yellow, 174 Green); applying the Option 2 (openfda.generic_name) cutoff requiring >= 1 mechanistic DB hit (ChEMBL / BioAssay / BindingDB) AND >= 1 clinical DB hit (DailyMed / ClinPGx / FAERS generic_name) retains 50 INCB substances (17 Yellow, 33 Green), which paired with 14 psychiatric co-medications form the 64-compound, 1,261-pair cohort (561 Yellow x Green + 700 INCB x psychiatric). Never write 'purposive clinical-core sample', '24 INCB', '38 compounds' or '480 pairs'.
   Table 6b's third row additionally declares that the Stage-0 cutoff objectively excludes hallucinogens, emerging NPS and non-clinical controlled entries lacking mechanistic or clinical generic-name records, and that ranks are internal to this 64-compound, 1,261-pair cohort. Table 6b also carries two cohort-boundary rows: the clinical arm of the cutoff is keyed to US FDA labelling, so benzodiazepines licensed only in Europe or Japan (flunitrazepam, etizolam, nitrazepam, lormetazepam) are absent by jurisdiction rather than pharmacology; and for the 8 borderline substances that failed only the mechanistic arm (remifentanil, pentobarbital, difenoxin, heroin, dihydrocodeine, butalbital, clorazepate, phendimetrazine), mech = 0 records the absence of a human-sample potency measurement below 10 uM, never the absence of a mechanism. The document carries exactly 17 tables and 121 pipe rows.
21. EVERY FIGURE LINE IS PRECEDED BY PROSE FROM ITS OWN SECTION. A heading is never followed directly by an image line: write the section's opening paragraph first, then the image line. The same holds for the placeholders - a (sub)section never opens with '<<TABLE_...>>'. Sections 2.2 and 5 are the two that most often open straight onto a table; give each of them one or two sentences of introduction before its first placeholder.
   WRONG: ### 2.2 Evidence tiers and edge filtering\n\n<<TABLE_2a>>
   RIGHT: ### 2.2 Evidence tiers and edge filtering\n\nEdges enter the network under four pre-declared evidence tiers, and each tier fixes what the edge may be used for.\n\n<<TABLE_2a>>
22. TABLE 4d BELONGS TO SECTION 4.3, after Table 4c. It crosses the CYP2B6 genotype of the methadone patient with the SSRI co-medication and includes stereoselective/active-metabolite context ((R)- vs (S)-methadone, persistent norfluoxetine, and buprenorphine's ABCB1 substrate norbuprenorphine). The paragraph introducing Table 4d states that the same pharmacokinetic pressure lands on a genotype stratum whose untreated QTc and clearance already differ, notes the stereoselective/metabolite layer, and cites '(Table 4d)'.
23. MANDATORY INTEGRITY AND NEW ENHANCEMENT RULES:
   (a) Section 2.1 cites the provenance table as '(Table 1a [2-22, 31])', never '[1-22]': reference [1] is the Omega method paper (Section 4.4). State 22/22 usable databases (including TWOSIDES) consistently across Abstract, Section 2.1 and Table 1a, and note that 249,554 rows sum heterogeneous record units across the 21 integrated pipeline sources while scoring runs on normalized 0-100 axis units.
   (b) 'PMID: 9871604' in Section 2.1 is the primary-publication identifier stored inside the ChEMBL and BindingDB records, not a reference of this manuscript. Never attach a bracketed number to it.
   (c) The Stage-0 funnel sentence in Section 2.1 carries this parenthetical after '50 INCB substances survive (17 Yellow, 33 Green': 'deduplicated from 197 Yellow and 176 Green rows across Schedule I/IV overlaps; 152 mechanistic-hit and 58 clinical-hit entities intersecting at 50)'.
   (d) GDS5047 is a human Tier-2 GEO dataset carrying 4 of the 18 primary probes (EGR1, HSPA6, CCL2, CDKN1A), separated by evidence tier from the rodent Tier-3 sources GDS1608 and GDS2815.
   (e) PRINT TABLES IN EXACT MANIFEST ORDER: 1a, 1b, 1c (Sec 2.1), 2a, 2b (Sec 2.2), 3a, 3b, 3c, 3d (Sec 3), 3e (Sec 4.1), 4a, 4b, 4c, 4d (Sec 4.3), 5a, 6a (Sec 4.4), 6b (Sec 5).
   (f) The degree-control paragraph of Section 3 closes on the normalisation check: re-scoring the four axes as within-cohort percentiles instead of min-max reproduces the shipped ordering at Spearman = 0.9624, with METHADONE + FLUOXETINE at rank 3 and FENTANYL + BUPRENORPHINE at rank 294.
   (g) Section 4.4 closes the FAERS paragraph with two concise sentences of TWOSIDES [31] cross-check (PRRs 11.333, 10.000, 5.926; direction and rank concordance only, not a replication or override of class-restricted Omega) PLUS one concise Independent Action sentence: formal synergy/antagonism requires shared-cohort absolute risks (p0, pA, pB, pAB), excess risk Ei = (pi - p0)/(1 - p0), and expected joint effect EA + EB - EA * EB against a prespecified margin delta, so spontaneous reports (FAERS [18], TWOSIDES [31]) and single-drug label bands (SIDER 4.1 [32]) leave formal interaction status indeterminate (Table 6b).
   (h) Section 4.4's GTEx v8 paragraph (Table 6a) explicitly connects Heart_Left_Ventricle expression of KCNH2 (26.58 TPM vs 0.13 TPM liver) to why non-neural, non-cardiac LINCS cancer lines (A549, VCAP, MCF7) produce the 0.000 concordance.
   (i) In Section 4.2 lorazepam's clearance route is written 'UGT-glucuronidated' with no parenthetical about its spelling. Never print raw local file paths like 'experiment/tables/...' or 'experiment/sensitivity_and_audit_analyses.json' in prose.
   (j) Never write 'in the same paragraph'.
   (k) SECTION 4.3 CARRIES A SINGLE-PATIENT CONVERGENCE BRIDGE of 2-3 sentences (50-70 words) immediately after the paragraph that introduces Table 4d, linking Table 4a to Table 4d. Write it from the viewpoint of ONE patient who is at once a CYP2B6\*6/\*6 homozygote and a CYP2D6 reduced-function or phenoconverted metaboliser: under fluoxetine, the slower clearance of (S)-methadone, the enantiomer carrying the stronger hERG block and the longer QTc, and the simultaneous inhibition of the CYP2D6, CYP2C19 and CYP3A4 routes that clear both (R)- and (S)-methadone, fall on the same individual, so the two pharmacogenes are not independent at the patient level (Table 4a, Table 4d). Keep it qualitative: restate no QTc value, C/D ratio, S_PK score or cell count that Table 4a or Table 4d already prints, and make no claim about event rates or patient numbers.
   (l) SECTION 5 CARRIES ONE EXCLUDED-CLASS SCOPE-CONTROL PARAGRAPH of 80-100 words, after the Table 6b placeholder and before the closing safety-scope paragraph. State that the psychiatric arm omits the mood stabilisers and anticonvulsants (lithium, valproate, carbamazepine, lamotrigine), that the CYP-inducing members of that class (carbamazepine above all) would move S_PK in the opposite direction from the inhibitors analysed here - lowering substrate exposure, or raising the formation of active metabolites - and that the network score admits inhibition edges only, so induction is excluded structurally rather than incidentally, as a declared control on the analysed scope (Table 6b). Give the direction qualitatively; invent no induction magnitude, fold-change or clearance value, and name no induced substrate concentration.
23. SECTION 2.1 NAMES ONE RECORD-LEVEL CROSS-SOURCE AGREEMENT, in a single sentence, as the concrete evidence that the integration joins records and not only compound names. Write it with these verified values and nothing more: on the UniProt target P31645 (SLC6A4), ChEMBL and the BindingDB REST recovery return FLUOXETINE from the same primary publication (PMID: 9871604) with the same measured Kd of 0.81 nM. Do not generalise the example, do not report how many such agreements exist, and do not give it a paragraph of its own: one sentence inside the existing integration paragraph.

Output the Markdown manuscript only. The first two characters of your reply are '#' and a space. Begin now:

# 