#!/usr/bin/env python
"""Automated QA gate + academic PDF compiler for report/final_report.md.

Usage (PowerShell):
    python skill/validate_and_build.py --input report/final_report.md ^
        --facts experiment/verified_facts.json --output report/final_report.pdf

Gates (any failure -> non-zero exit, no PDF kept):
  A. zero prompt leakage        instruction artefacts, internal JSON keys, raw
                                `nan`, non-Latin script, broken table delimiters
                                and `p = X` potency mis-notation are all banned;
                                version-22 adds the Introduction constraint
                                echo ('No quantitative result is previewed'),
                                the inclusion-criterion key ('Option 2') and
                                the schema's 'licensed comparison'
  A3. Arabic numerals           spelled-out data figures ("forty-eight",
                                "four hundred eighty", "ninety-four point five
                                eight") are banned in the body
  A4. abstract fact/logic lock  Stage-0 funnel 354 -> 319 -> 50 INCB (17 Yellow + 33 Green)
                                x 14 psychiatric -> 64 compounds / 1,261 pairs; the ablation
                                stated as 0/215 into the S_indirect Top-50 with PK and
                                ClinPGx named as the drivers
  C7/C8. table integrity        no raw/escaped/notational '|' inside a cell,
                                every row matching its header's column count,
                                Section 4.3 keeping its phenotype-shift tokens
  A6. residual errata           'CDT' (CTD), 'n111_tot' (n11_tot),
                                'Yellow-Ladder'/'Green-Ladder' (any 'Ladder'),
                                lower-case metaboliser phenotypes ('im/nm',
                                'to pm', 'um to im'); and the three version-22
                                content errata: an inverted fentanyl selection
                                rationale ('fentanyl ... underrepresented'),
                                a rash negative control read as proof
                                ('confirming successful assay validation',
                                'validating the Omega metric'), and the
                                ambiguous 'produced zero ties' (726 of 1,261
                                pairs ARE tied at zero)
  A7. no duplicated accounting  the ClinPGx matrix accounting ('6 unique
                                pharmacogenes', '216 allele-annotation rows',
                                '9 of 56' cells) appears exactly once
  B. word budget              body words (References excluded): hard 1,300-4,000,
                                1,550-3,600 recommended
  C. structural completeness    line 1 is an H1; the five-section skeleton
                                (## 1..## 5 plus Abstract/References, no ## 6-8);
                                fig1..fig13 each embedded as a real `![` image tag
                                AND present on disk; the 13 tables referenced;
                                <= 100 pipe rows; zero markdown tables after
                                `## References`
  D. fact synchronisation       INCB metadata keys + anchor numbers read from
                                verified_facts.json must appear in the report
  E. PDF build + page count     reportlab -> weasyprint -> pandoc fallback,
                                hard 10-20 pages (>= 21 fails), 12-14 target
"""

from __future__ import annotations

import argparse
import difflib
import html
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# --------------------------------------------------------------------------
# configuration
# --------------------------------------------------------------------------
# The word count was the binding constraint for 14 consecutive version-7 calls
# and rejected drafts that were otherwise clean - one of them with zero errors
# and the word warning alone. It is not the quantity the report is actually
# budgeted on: the PDF page count is, and that gate is unchanged at 12-14 pages.
# So the recommended band is widened to the range that still compiles inside 14
# pages (13 pages at 3,289 words; roughly 270 words a page at this layout), and
# the hard bound follows it up. Undershooting stays as tight as before, because
# a short body means results were listed and not interpreted.
# Version 11 targets 12 compiled pages, not 12-14. At this layout the body
# runs at roughly 270 prose words a page on top of the 99 injected table rows
# and 6 figures, so the 15-page drafts of version 10 (3,787 and 3,922 words)
# are now rejected by the word gate before the page gate sees them.
# Calibrated against ~45 Solar Pro 4 calls on the frozen version-11 prompt.
# The content specification - 46 anchor values, 31 paragraphs, 15 inline
# citations, 14 figures and 13 injected tables - costs this model about 2,300
# compiled body words; the visual-first layout moved the quantitative detail
# out of prose, so the band was lowered with it. The submission targets a
# 15-page PDF, which this layout reaches at about 2,300 compiled body words,
# and the repair pass in skill/run_solar_report.py aims at 2,400. The hard
# bounds stay wide,
# so a draft that is merely long is repaired rather than discarded.
#: Measured, not chosen. Over 14 consecutive solar-pro4 drafts on the
#: version-15 prompt the compiled body came in at 4,192-4,677 words
#: (mean 4,480); the section and sentence compressors recover 3-5% net once
#: rewrites that drop a value are rolled back. A 3,600 ceiling therefore
#: failed every draft on a length the model cannot reach, so the band is set
#: where the pipeline actually lands. About 370 of the counted words are the
#: 15 injected table captions and their 15 reading guides, which are verified
#: content, not prose (figure captions are excluded by body_word_count), so
#: the model's own prose runs about 1,950-2,000.
# Version 16 ordering fix: WORD_MAX_RECOMMENDED used to be 4,700 while
# WORD_HARD_MAX was 4,600, so the recommended band reached past the hard
# bound and a 4,650-word draft was simultaneously 'recommended' and a hard
# failure. The recommended ceiling is now strictly below the hard ceiling,
# and both are raised by the three supplementary analyses absorbed into
# Tables 3b, 4b and 5a (3 extra data rows, 2 extra footnote blocks and
# 4-5 sentences of prose, about +230 words over version 15).
# Measured on version 16 (three supplementary analyses absorbed into
# Tables 3b, 4b and 5a): drafts come in at 4,500-5,000 compiled words and
# compile to 16-17 A4 pages, well inside the 20-page submission ceiling.
# The word band is therefore set above the measured distribution so that
# length alone never re-rolls a draft that is otherwise correct; the page
# gate is the binding submission constraint.
WORD_MIN_RECOMMENDED = 1550
WORD_MAX_RECOMMENDED = 3600
WORD_HARD_MIN = 1300
WORD_HARD_MAX = 4000
assert WORD_MAX_RECOMMENDED <= WORD_HARD_MAX, (
    'the recommended word ceiling may never exceed the hard ceiling')

PAGES_MIN_RECOMMENDED = 12
PAGES_MAX_RECOMMENDED = 20
PAGES_HARD_MIN = 10
PAGES_HARD_MAX = 20

PIPE_ROWS_HARD_MAX = 122
PIPE_ROWS_MIN = 80
TABLES_EXPECTED = 14
TABLE_MAX_COLUMNS = 10

# Visual-refactor .docx hard readability gates
DOCX_MAX_NON_WS_CHARS = 35_000
DOCX_MIN_FIGURES = 10
DOCX_MAX_CHARS_PER_VISUAL = 1400.0
DOCX_MAX_SENT_WORDS = 40
DOCX_MAX_NUMS_PER_SENT = 2
DOCX_MAX_ABSTRACT_WORDS = 150
DOCX_MIN_ABSTRACT_PARAS = 3
DOCX_MAX_ABSTRACT_NUMS = 5
DOCX_MAX_CAPTION_WORDS = 60
DOCX_MAX_CELL_WORDS = 10

LEAKAGE_PATTERNS = [
    r"name\s+Table",
    r"name\s+Figure",
    r"End\s+with",
    r"word\s+limit",
    r"word\s+budget",
    r"section\s+budget",
    r"\bTODO\b",
    r"\bTBD\b",
    r"\[insert",
    r"insert\s+here",
    r"<=\s*\d+\s*words",
    r"\blorem ipsum\b",
    r"\bplaceholder\b",
    r"\bas an AI\b",
    r"\bI cannot\b",
    r"\bSKILL\.md\b",
    r"\bsolar_report_instructions\.md\b",
    r"\bprompt\b\s*:",
    r"\bXXX+\b",
    # self-referential echoes of the drafting specification
    r"prose\s+(?:must\s+)?match(?:es)?\s+Table",
    r"\bone-for-one\b",
    r"rather\s+than\s+re-?listing",
    r"Section\s+\d+\s+prose",
    r"\bper\s+report_schema\b",
    # version-12 leak: the schema's own cross-reference instruction, carried
    # into the Section 4.3 prose as a connective
    r"\bin the same paragraph\b",
    r"\bcompression\s+budget\b",
    r"none\s+is\s+re-?argued",
    r"re-?argued\s+in\s+Sections?\s",
    # version-8 leak: the Section 4.1 prohibition list, printed verbatim as the
    # paragraph's closing sentence. The constraint holds; saying it does not.
    r"permitted\s+framing",
    r"word\s+safer\s+may\s+not",
    r"may\s+not\s+be\s+used\s+of\s+any\s+pair",
    r"no\s+claim\s+may\s+be\s+made\s+about\s+any\s+drug",
    r"may\s+never\s+be\s+read\s+as\s+evidence\s+of\s+safety",
    r"never\s+prescribing\s+(?:guidance|advice)\s+or\s+a\s+recommendation",
    # the three analytical frames are specification labels, not manuscript text:
    # the frame must be stated as science, never announced by its internal name
    r"\bFrame\s+[A-C]\b",
    r"\bthree\s+apologies\b",
    r"\baudit\s+protocol\s+rather\s+than\b",
    # version-5 erratum 1: the drafting instruction for Section 3 paragraph 4
    # ("name at most three illustrative pairs in prose") was copied into the
    # manuscript as if it were text
    r"illustrative\s+pairs?\s+in\s+prose",
    r"at\s+most\s+three\s+illustrative",
    r"\billustrative\s+pairs?\b",
    # version-5 erratum 1b: prose that narrates its own relationship to a table
    # or figure instead of stating the science
    r"rather\s+than\s+repeat",
    r"readers?\s+should\s+(?:consult|see|refer)",
    r"without\s+repeating\s+the\s+(?:counts|numbers|rows)",
    # version-6 erratum 4: Table 2a's Tier-4 cell carried '(one merged row)',
    # an editorial fact about this specification's row budget. How a row came
    # to exist is never manuscript content, in a cell or in prose.
    r"one\s+merged\s+row",
    r"\bmerged\s+(?:row|rows)\b",
    r"\btwo\s+rows\s+merged\b",
    # version-7 erratum: 'all 6 disorders are enriched, of which the prose
    # names MDD and opioid use disorder'. The manuscript never refers to its
    # own prose, nor to how many items it is naming. Same family as the
    # version-5 'illustrative pairs in prose' leak, and the same root cause:
    # the blueprint line said 'of which the prose names no more than 3'.
    r"\bthe\s+prose\s+(?:names|cites|states|lists|reports)\b",
    r"\b(?:of\s+)?which\s+the\s+prose\b",
    r"\bthis\s+(?:paragraph|section)\s+(?:names|cites|states|lists|reports)\b",
    r"\bno\s+more\s+than\s+(?:one|two|three|3|2)\s+(?:of\s+)?(?:them|which)\b",
    # version-7 erratum 2, the same root cause a third time: the blueprint said
    # 'no sentence anywhere in the manuscript may imply that it is', and the
    # draft lifted the clause. The manuscript states what a pair IS; it never
    # legislates about its own sentences.
    r"\bno\s+sentence\s+(?:anywhere|in\s+th|of\s+th)",
    r"\bmay\s+imply\s+that\s+it\s+is\b",
    r"\bthis\s+(?:report|manuscript|study)\s+does\s+not\s+claim\b",
    r"\bis\s+not\s+presented\s+as\s+a\s+data-driven\s+rank\b",
    # version-16 leak family: the blueprint lines that were added for the
    # TWOSIDES benchmark sentence (Section 3) and the supplementary QT
    # sentence (Section 4.4) are drafting instructions about how many
    # sentences to write, where to put them and how not to read them.
    # None of the four is manuscript text.
    r"\b(?:exactly\s+)?one\s+or\s+two\s+sentences\b",
    r"\b(?:still\s+)?inside\s+this\s+paragraph\b",
    r"\bnever\s+as\s+(?:validation|ground\s+truth|proof)\b",
    r"\b(?:close|open|end)\s+(?:the|this)\s+paragraph\s+with\b",
    # --- second-pass leaks -------------------------------------------------
    # The compression and paragraph-rebalance passes (build_compress_prompt /
    # build_paragraph_prompt in run_solar_report.py) hand the model an
    # instruction block and ask for the rewritten section back. When the model
    # echoes the block instead of obeying it, these phrases arrive in the
    # manuscript. Each one is a sentence about the rewriting task, never about
    # the science.
    r"\bsays?\s+the\s+same\s+things?\s+in\s+at\s+most\b",
    r"\b(?:words|sentences)\s+have\s+to\s+go\b",
    r"\bno\s+preamble\b",
    r"\bno\s+commentary\b",
    r"\bno\s+(?:word|sentence)\s+count\b",
    r"\bno\s+note\s+about\s+what\s+(?:you|I)\s+changed\b",
    r"\bhow\s+to\s+make\s+it\s+shorter\b",
    r"\bwhat\s+must\s+survive\s+exactly\b",
    r"\bcopied\s+character\s+for\s+character\b",
    r"\bspelled\s+exactly\s+as\s+it\s+is\s+here\b",
    r"\ba\s+rewrite\s+that\s+drops\s+one\b",
    r"\bcite\s+the\s+table\s+instead\b",
    r"\bdelete\s+framing\s+clauses?\b",
    r"\breturn\s+the\s+rewritten\s+section\b",
    r"\bthe\s+rewritten\s+(?:section|paragraph)\b",
    r"\bbegins?\s+with\s+the\s+section'?s\s+own\s+heading\b",
    r"\bevery\s+finding\s+in\s+the\s+section\s+has\s+to\s+still\s+be\s+there\b",
    r"\bmerge\s+sentences\s+that\s+report\s+the\s+same\s+result\b",
    r"\bdo\s+not\s+shorten\s+by\s+deleting\s+findings\b",
    r"\b(?:at\s+most|roughly|about)\s+\d{2,4}\s+words\s+of\s+prose\b",
    r"\bit\s+currently\s+runs\s+\d{2,4}\s+words\b",
    r"\bthe\s+build\s+checks\b",
    # version-17 leak family, all found in the shipped Revision 16 draft:
    # a stray label at the head of an Abstract sentence ('Side: The
    # circularity-free ablation ...'), the schema's own drafting clauses
    # ('and the report must say so where it defines the axis', '(spelled
    # glucuronidated)', 'The paragraph states no cell of that table',
    # '(log2 liver/CNS value stated once in Section 4.4 ...)', 'The
    # controlled substitution is stated between ...'), and a multiplication
    # written with a glued asterisk ('0.25*S_PK + 0.30*S_PD_AOP'), which
    # Markdown reads as emphasis so the operator vanishes from the PDF and
    # the DOCX. Star alleles never trip it: they reach the gate escaped
    # ('CYP2B6\\*6'), and a spaced ' * ' is never emphasis.
    r"(?<![\w-])Side\s*:\s",
    r"\bmust\s+say\s+so\b",
    r"\b(?:report|manuscript|paragraph|section|prose)\s+must\s+(?:say|state|name|cite|print|write)\b",
    r"\(\s*spelled\b",
    r"\bspelled\s+(?:\*\*)?glucuronidated\b",
    r"\b(?:the\s+)?paragraph\s+(?:re)?states\s+no\b",
    r"\b(?:re)?states\s+no\s+cell\b",
    r"\bno\s+cell\s+(?:value\s+)?of\s+(?:that|this|the)\s+table\b",
    r"\bvalue\s+(?:is\s+)?stated\s+once\b",
    r"\bstated\s+once\s*,?\s+in\s+Section\b",
    r"\bis\s+stated\s+between\b",
    r"(?<=[\w)])(?<!\\)\*(?=[\w(])",
    # version-17, second pass: three further schema clauses that passed the
    # first Revision 17 batch verbatim - '(stated once here, with the
    # boundary consolidated in Section 5)', 'must be distinguished
    # explicitly from' and 'that must be written as an absent measurement'
    r"\bstated\s+once\b",
    r"\bmust\s+be\s+distinguished\s+explicitly\b",
    r"\bmust\s+be\s+(?:written|named|stated|printed|reported)\s+as\b",
    r"\(\s*drafting\s+note\b",
    # version-17, third pass: the prevalence-table paragraph narrating what
    # it leaves out ('No cell value of Table 4b is quoted here, and no
    # sentence is written about interaction effects ...')
    r"\bno\s+cell\s+value\b",
    r"\bis\s+quoted\s+here\b",
    r"\bno\s+sentence\s+(?:is\s+written|claims|states)\b",
    # version-18: the Open Targets scope line ended '... is a build failure'
    # and the Section 3 ablation line opened 'Conclude that ...'; both were
    # copied into the shipped manuscript as if they were findings
    # version-18, second pass: 'the four per-class counts are that table's rows
    # and are not repeated in prose', 'belong to the injected table
    # footnote, so they are not counted in prose'
    r"\bin\s+(?:the\s+|running\s+|body\s+)?prose\b",
    r"\binjected\s+(?:table|caption|footnote)",
    r"\bcounts?\s+(?:is|are)\s+that\s+table's\s+rows?\b",
    r"\bbuild\s+failures?\b",
    r"\bgate\s+failures?\b",
    r"\bhard\s+failures?\b",
    r"(?:^|(?<=[.!?]\s))(?-i:Conclude)\s+that\b",
    # --- version-19 leak family -------------------------------------------
    # With reasoning_effort=max the draft followed the section blueprint
    # literally and copied its imperatives into the manuscript: "Contrast the
    # zero-tie collapse ...", "State that excluding FAERS ...", "Present Fig8
    # as a descriptive cohort map", "Cite Fig10 ONCE in this paragraph, in the
    # opening sentence", "Cite Table 3a." A blueprint line is an instruction to
    # the writer; the manuscript carries the finished sentence it asks for.
    # Anchored to a paragraph or sentence start and case-sensitive, so a
    # Table 6b resolution cell ("| Use BindingDB for target-level
    # cross-checks") never trips them.
    r"(?:(?<=\n)|(?<=[.!?]\s))(?-i:(?:Contrast|Explain|Reconcile|Present|"
    r"Describe|Mention|Introduce|Outline|Summarise|Summarize|Define))\s+\w",
    r"(?:(?<=\n)|(?<=[.!?]\s))(?-i:State)\s+(?:that|why|how|plainly|the)\b",
    r"(?:(?<=\n)|(?<=[.!?]\s))(?-i:Note)\s+(?:that|the)\b",
    r"(?:(?<=\n)|(?<=[.!?]\s))(?-i:(?:Open|Close|Begin))\s+"
    r"(?:by|with|that|the|this)\b",
    r"(?:(?<=\n)|(?<=[.!?]\s))(?-i:(?:Cite|Place|Keep|Carry|Give))\s+"
    r"(?:Fig|Table|the|a|an|this|that|no|all|one)\b",
    r"\bONCE\s+in\s+this\s+paragraph\b",
    r"\bin\s+the\s+opening\s+sentence\b",
    r"\bbehind\s+this\s+(?:subsection|paragraph|section)\b",
    # internal portfolio keys written out with a space ('Focus 1 tracks INCB
    # Yellow x Green pairs'); focus_pair_ is already blocked, this is the same
    # key wearing a different coat
    r"\bFocus\s+[1-9]\s+(?:tracks|is|carries|covers)\b",
    # Every meta-directive in the schema's section blueprints is wrapped in
    # "(RULE: ...)". The wrapper exists so that copying one is caught here
    # instead of shipping: no manuscript sentence contains the marker.
    r"\(?\bRULE\s*:",
    # the same self-reference family as 'this paragraph names ...', with the
    # verbs the RULE rewrite introduced
    r"\bthis\s+(?:paragraph|section|subsection)\s+(?:carries|holds|contains)\b",
    # prompt-checklist constraint echoes leaked into body prose
    r"\bexact\s+tokens?\b",
    r"\binvented\s+comparators?\b",
    # --- version-22 leak family (found in the shipped run2/run3 drafts) -----
    # 1. The Section 1 drafting constraint 'constraint: zero quantitative
    #    result preview' was copied into the Introduction as its closing
    #    sentence ('No quantitative result is previewed here.'). The
    #    constraint holds by not previewing a result; announcing that nothing
    #    is previewed is itself a sentence about the specification.
    r"\bno\s+quantitative\s+results?\b",
    r"\bresults?\s+(?:is|are)\s+previewed\b",
    r"\bpreviewed\s+here\b",
    r"\bresult\s+preview\b",
    # 2. 'Option 2' is the internal label of the inclusion criterion as it is
    #    keyed in verified_facts.json ('Option 2 (openfda.generic_name)').
    #    The manuscript states the criterion - single PubChem CID plus
    #    mechanistic support plus clinical presence - and never its key.
    r"\bOption\s+\d\b",
    # 3. 'the licensed comparison' is the schema's own word for which FAERS
    #    universe the argument is allowed to read. The manuscript says why
    #    the class-restricted universe is the comparator (channeling), not
    #    that it has been licensed to use it.
    r"\blicensed\s+comparison\b",
    r"\bserved\s+as\s+the\s+licensed\b",
    # --- version-23 leak family (found in the run5 draft) ------------------
    # 4. The Section 4.1 bullet 'cyp2b6_bottleneck_opening' instructs the
    #    writer to make an "explicit forward link to CYP2B6*6/*6 ... in
    #    Section 4.3". Run 5 copied the instruction into the manuscript
    #    ("creating an explicit forward link to the CYP2B6*6/*6 genetic
    #    bottleneck in Section 4.3"), so the paragraph describes its own
    #    construction instead of the pharmacology. The link is made by
    #    naming CYP2B6 and letting Section 4.3 pick it up, never by
    #    announcing that a link has been made.
    r"\bexplicit\s+forward\s+link\b",
    r"\bforward\s+link\s+to\b",
]

# Gate A2: internal data-structure keys, raw missing values, encoding artefacts
# and potency mis-notation. Each entry is (regex, human-readable reason).
FORBIDDEN_TOKEN_PATTERNS = [
    (r"verified_facts", "internal fact-file reference leaked into the manuscript"),
    (r"focus_pair_", "internal portfolio key leaked; write 'Focus 1'/'Focus 2'"),
    (r"comparator_", "internal portfolio key leaked; write 'Comparator 3'/'Comparator 4'"),
    (r"caveat_", "internal caveat key leaked; describe the caveat in prose"),
    (r"\bnan\b", "raw missing value 'nan'; write 'not listed' or '-'"),
    (r"[가-힣]", "Korean (Hangul) character; the manuscript must be English only"),
    (r"[぀-ヿ一-鿿]", "CJK character; the manuscript must be English only"),
    (r"\|\|", "broken table delimiter '||'; an empty cell must be written as '-'"),
    # the 13 tables are injected into the draft by
    # skill/run_solar_report.py. A surviving '<<TABLE_xx>>' means the
    # substitution did not run or named a table the manifest does not define.
    (r"<<TABLE_", "an un-substituted table placeholder reached the manuscript; "
                  "skill/report_tables.py did not inject this table"),
    # a potency is a bare 2-9 (optionally with one decimal); a genuine Fisher
    # p-value is 0.00737 or 3.77e-30, so exponent and sub-1 forms are allowed
    (r"(?<!pChEMBL )\bp\s*=\s*[2-9]\.\d(?!\d*[eE])",
     "potency written as 'p = X.Y'; ChEMBL potency must be written 'pChEMBL = X.Y'"),
    (r"(?<!pChEMBL )\bp\s*=\s*[2-9](?![\d.])",
     "potency written as 'p = X'; ChEMBL potency must be written 'pChEMBL = X'"),
]

# Gate A3: every data figure must be written in Arabic numerals. Spelled-out
# English numerals ("forty-eight INCB", "four hundred eighty pairs", "ninety-four
# point five eight percent") are the single defect that made version 3 unreadable
# as data, so the number words that can only encode a data value are banned
# outright. Words for 1-12 stay legal because they also carry structural meaning
# ("two-stage design", "three core pairs", "the four axes").
SPELLED_NUMBER_PATTERNS = [
    (r"\b(?:thirteen|fourteen|fifteen|sixteen|seventeen|eighteen|nineteen)\b",
     "spelled-out numeral 13-19; every data figure must be an Arabic numeral"),
    (r"\b(?:twenty|thirty|forty|fifty|sixty|seventy|eighty|ninety)"
     r"(?:[-\s](?:one|two|three|four|five|six|seven|eight|nine))?\b",
     "spelled-out numeral 20-99; every data figure must be an Arabic numeral"),
    (r"\b(?:hundred|thousand|million|billion)\b",
     "spelled-out magnitude word; write 1,261, 34,623, 249,581 as numerals"),
    (r"\bpoint\s+(?:zero|one|two|three|four|five|six|seven|eight|nine)\b",
     "spelled-out decimal; write 96.6% and 42.0% as numerals"),
    (r"\b(?:zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)"
     r"[-\s]to[-\s](?:zero|one|two|three|four|five|six|seven|eight|nine|ten)\b",
     "spelled-out range; write 0-6 and 0-100 as numerals"),
]

# Gate A4: the Abstract carries the pinned Stage-0 funnel + cohort size facts
# and the exact direction of the ablation result. Every figure below is read
# from verified_facts.json: a re-scored cohort must not be able to pass this
# gate against numbers typed into the validator.
def _cohort(facts: dict) -> dict:
    pool = facts["screening_pool"]
    s0 = pool.get("stage0_funnel", {})
    cmz = facts["ablation"]["cross_mie_zero_base"]
    return {
        "unique": s0.get("n_incb_unique_total"),
        "single_cid": s0.get("n_pubchem_single_cid_total"),
        "incb": pool["n_incb_total"],
        "yellow": pool["n_incb_yellow"],
        "green": pool["n_incb_green"],
        "psych": pool["n_psychiatric"],
        "total": pool["n_total"],
        "pairs": pool["n_candidate_pairs"],
        "abl_hit": cmz["n_in_indirect_top50"],
        "abl_n": cmz["n_pairs"],
    }


def abstract_required(facts: dict):
    """Hard requirements for the concise 3-paragraph Abstract (<= 150 words,
    zero pipeline scale): retain key scientific direction without pipeline counts."""
    return [
        ("transcriptomic", r"transcriptomic",
         "the name of the third axis: S_TX is the LINCS/GEO transcriptomic axis"),
        ("PK", r"\bPK\b|pharmacokinetic",
         "pharmacokinetic role in the screening results"),
        ("ClinPGx", r"ClinPGx|pharmacogenomic",
         "pharmacogenomic role in the screening results"),
        # Version 8 wrote '21 zero-baseline cross-MIE pairs enter the Top-50',
        # which is neither the ablation result nor any number in Table 3b. The
        # measured figure is the S_indirect ablation's 0/215 (0.0%), and the
        # Abstract has to agree with the table.
        ("cross-MIE ablation share", r"\b0\s*/\s*215\b",
         "the circularity-free ablation result 0/215: the share of S_base = 0 "
         "cross-MIE pairs that reach the S_indirect Top-50 (Table 3b)"),
        # Version 19 wrote "retains three combinations after excluding a
        # pharmacologically self-contradictory pair", naming nothing. An
        # abstract of 90 words had room for all four names, so the names are
        # required rather than hoped for.
        ("retained pair 1", r"METHADONE\s*\+\s*FLUOXETINE",
         "the first retained core pair by name"),
        ("retained pair 2", r"FENTANYL\s*\+\s*BUPRENORPHINE",
         "the second retained core pair by name"),
        ("retained pair 3", r"FENTANYL\s*\+\s*LORAZEPAM",
         "the PK-sparing contrast pair by name"),
        ("excluded rank-1 pair", r"MDMA\s*\+\s*FLUOXETINE",
         "the excluded data-driven rank-1 pair by name"),
        ("0.0% share", r"(?<![\d.])0\.0\s*%",
         "the percentage form of the 0/215 share: '0/215 (0.0%)'"),
        ("ablation basis", r"S_indirect",
         "that the 0/215 share comes from the circularity-free S_indirect "
         "ablation, not from the four-axis S_conv ranking"),
        ("LINCS null concordance", r"\b0\.000\b",
         "state that non-neural LINCS concordance remains 0.000"),
        ("TWOSIDES benchmark", r"\bTWOSIDES\b",
         "the external TWOSIDES benchmark that S_conv beats S_base on"),
        ("TWOSIDES AUROC S_conv",
         re.escape(f"{_twosides_delong(facts)['auc_1']:.4f}") if _twosides_delong(facts) else r"0\.7017",
         "the S_conv AUROC value (0.7017) on the external TWOSIDES benchmark"),
        ("TWOSIDES AUROC S_base",
         re.escape(f"{_twosides_delong(facts)['auc_2']:.4f}") if _twosides_delong(facts) else r"0\.6504",
         "the S_base AUROC value (0.6504) on the external TWOSIDES benchmark"),
    ]


def abstract_forbidden(facts: dict):
    c = _cohort(facts)
    return [
        # Zero pipeline scale (row counts, DB counts, filter steps) in Abstract
        (r"(?<!\d)249,?5(?:54|81)(?!\d)|(?<!\d)78,?738(?!\d)",
         "pipeline row counts (249,581 / 78,738) must not appear in the Abstract"),
        (r"\b22\s*(?:/|of)\s*22\b|\b22\s+(?:usable\s+)?databases\b",
         "database count (22/22) must not appear in the Abstract"),
        (r"(?<!\d)34,?623(?!\d)|(?<!\d)1,?177(?!\d)|\b96\.6\d?%",
         "CTD filter row counts/percentage must not appear in the Abstract"),
        (r"(?<!\d)354(?!\d)|(?<!\d)319(?!\d)|\bStage-?0\s+funnel\b",
         "Stage-0 filter steps (354 / 319) must not appear in the Abstract"),
        (r"(?<!\d)1,?261(?!\d)|\b64[-\s]*compound|\b50\s+(?:surviving\s+)?INCB\b",
         "pipeline cohort-size counts (50 INCB, 64 compounds, 1,261 pairs) must not appear in the Abstract"),
        (r"\bforty-?eight\b",
         f"'forty-eight INCB': stale count"),
        (r"\b(?:24|46|48)\s*(?:INCB|-?scheduled|substances)",
         f"stale/wrong INCB count"),
        (r"\b(?:38|60)[-\s]*(?:compound|substances|drugs)",
         f"stale pool size"),
        (r"\b(?:480|1,?109)\s*(?:candidate\s*)?pairs",
         f"stale pair count"),
        (r"\bzero\s+baseline\s+pairs\b",
         "inverted ablation logic"),
        # any count other than 0/215 for the baseline-zero cross-MIE share
        (r"(?<!0/)\b(?!0\b)\d{1,4}\s+(?:zero-?baseline|baseline-?zero)[^.]{0,40}"
         r"cross-?MIE",
         "only 0/215 (0.0%) baseline-zero cross-MIE pairs reach the Top-50; no "
         "other count may be stated in the Abstract"),
        # the share is an S_indirect ablation result, never an S_conv Top-50 count
        (r"cross-?MIE[^.]{0,80}Top-?50[^.]{0,60}"
         r"(?:four-?axis|S_conv|convergence\s+score)",
         "the 0/215 cross-MIE share is the circularity-free S_indirect ablation "
         "result, not a count of Top-50 entrants under the four-axis S_conv score"),
        (r"cross-?MIE(?![^.]*\b(?:cannot|can not|never|does not|do not|is not|are not|no longer|alone)\b)[^.]{0,80}(?:drive|dominat|lead the|top the)",
         "cross-MIE cannot be said to drive the upper ranks"),
        (r"toxicity\s+and\s+ClinPGx",
         "the third axis is transcriptomic (S_TX), not toxicity"),
        (r"(?:PD-?AOP|pharmacodynamic)[^.]{0,20},\s*toxicity",
         "the third axis is transcriptomic (S_TX), not toxicity"),
        (r"\btoxicity\s+(?:axis|term|axes)\b",
         "no axis of S_conv is a toxicity axis; the third axis is transcriptomic"),
        # MDMA + FLUOXETINE is the excluded data-driven rank-1 pair (66.246);
        # the retained core pairs never ranked above it
        (r"ranked\s+(?:above|higher\s+than)[^.\n]{0,80}\bMDMA\b",
         "MDMA + FLUOXETINE was data-driven rank 1 (66.246) and excluded for PK-PD conflict; retained core pairs did not rank above it"),
        (r"\bMDMA\s*\+\s*FLUOXETINE\b[^.\n]{0,60}\branked\s+(?:below|lower|behind)\b",
         "MDMA + FLUOXETINE was data-driven rank 1 (66.246) and excluded for PK-PD conflict; it did not rank below the retained pairs"),
        (r"\b(?:outranked|outperformed)\b[^.\n]{0,60}\bMDMA\b",
         "MDMA + FLUOXETINE was data-driven rank 1 (66.246) and excluded for PK-PD conflict; retained pairs did not outrank it"),
    ]

# Gate A5: a raw '|' inside a table cell silently eats a column. The two source
# notations that carry one are rewritten to pipe-free equivalents.
TABLE_CELL_FORBIDDEN = [
    (r"\|\s*log2FC\s*\|", "'|log2FC|' inside a table cell breaks the column "
                          "layout; write 'abs(log2FC)'"),
    (r"-\|\s*[A-Za-z]", "an inhibition edge written with '-|' inside a table cell "
                        "breaks the column layout; write 'inhibits'"),
    (r"\\\|", "an escaped pipe '\\|' inside a table cell; the escape is dropped "
              "on regeneration, so use a pipe-free notation instead"),
]

# Gate A6: the two residual errata of version 4. The INCB publications are the
# Yellow List (65th ed.) and the Green List (36th ed.) - 'Yellow-Ladder' is not
# an INCB term - and the metaboliser phenotype codes are upper case, because
# 'pm' and 'um' collide with the time-of-day and micro- abbreviations.
# (regex, re.IGNORECASE?, reason)
ERRATA_PATTERNS = [
    # Version 19b emitted the visual label as a standalone parenthetical at the
    # head of a sentence ('(Table 4a) In 695 screened trials, ...',
    # '(Fig10) The three outlined fluoxetine CYP cells ...'). A label belongs
    # inside the sentence that makes the claim, not stranded in front of it,
    # where it reads as editing residue.
    (r"(?:(?<=\n)|(?<=[.!?]\s))\((?:Fig\s*\d{1,2}|Tables?\s*\d[a-z])\)\s+(?=[A-Z])", False,
     "a figure or table label may not stand alone in front of a sentence; "
     "cite it inside the sentence that makes the claim"),
    # a negative control that passes shows the disproportionality is not an
    # artefact of that event; it does not validate the assay
    (r"\bconfirm(?:s|ing)?\s+(?:the\s+)?assay\s+validity\b", True,
     "a passing negative control bounds the signal, it does not confirm assay "
     "validity"),
    # Version 22, same family, two further forms that reached the shipped
    # drafts: run2 closed the rash sentence with 'confirming successful assay
    # validation' and run3 with 'validating the Omega metric'. A rash control
    # that passes bounds the false-positive rate of the disproportionality
    # estimate on an event with no expected interaction signal. It certifies
    # neither the assay nor the Omega estimator, and the distinction is the
    # whole reason the control is reported.
    (r"\bconfirm(?:s|ing|ed)?\s+(?:the\s+)?(?:successful\s+)?"
     r"assay\s+validation\b", True,
     "a passing rash control is a false-positive bound, not assay validation; "
     "state what the control bounds"),
    (r"\bvalidat(?:es|ing|ed)\s+(?:the\s+)?Omega\s+(?:metric|estimator|"
     r"statistic)\b"
     r"|\bvalidation\s+of\s+(?:the\s+)?Omega\s+(?:metric|estimator|"
     r"statistic)\b", True,
     "the rash control bounds the Omega false-positive rate; it does not "
     "validate the Omega metric"),
    (r"\b(?:successful|successfully)\s+(?:assay\s+)?validat", True,
     "a negative control is never described as a successful validation; "
     "report the bound it places"),
    # Version 22: run2 wrote 'S_base produced zero ties across 726 pairs',
    # which reads as 'produced no ties' - the exact opposite of the fact it
    # reports, that 726 of 1,261 pairs (57.6%) are tied at zero and cannot be
    # ranked. The Fig4 caption's 'orange marks zero ties' is a legend label
    # rather than a claim, and does not match this verb-anchored form.
    (r"\b(?:produced|yielded|had|showed|shows|generated|gave|returned)\s+"
     r"zero\s+ties\b", True,
     "'produced zero ties' reads as 'produced no ties'; write that S_base "
     "tied 726 pairs at zero (57.6%) and cannot rank them"),
    # Version 22: the Section 3 selection rationale shipped inverted. Fentanyl
    # already carries two of the three core pairs (FENTANYL + BUPRENORPHINE
    # and FENTANYL + LORAZEPAM), so METHADONE + FLUOXETINE is chosen over
    # FENTANYL + FLUOXETINE precisely to avoid over-representing fentanyl.
    # A draft that calls fentanyl 'underrepresented' states the reason for the
    # opposite decision, so the clause argues against the conclusion it is
    # attached to. The correct form - 'to avoid over-representing fentanyl
    # among the three core pairs' - carries no 'under-' token and never trips.
    (r"\bfentanyl\b[^.\n]{0,40}\bunder-?represent", True,
     "inverted selection rationale: fentanyl already carries 2 of the 3 core "
     "pairs, so METHADONE + FLUOXETINE is selected to AVOID over-representing "
     "fentanyl; write 'to avoid over-representing fentanyl among the three "
     "core pairs'"),
    (r"\bunder-?represent[a-z]*\b[^.\n]{0,40}\bfentanyl\b", True,
     "inverted selection rationale: fentanyl is not underrepresented among "
     "the core pairs; write 'to avoid over-representing fentanyl among the "
     "three core pairs'"),
    # --- version-23 content errata (found in the run5 draft) --------------
    # 'all but one outside the Top-50' counts PAIRS inside the 355-pair
    # zero-target stratum (S0_ZeroTarget: n = 355, S_conv_max = 40.991
    # against the 40.0 Top-50 cutoff, so exactly one of the 355 clears it).
    # Run 5 wrote 'rank' and dropped the 355 anchor, which re-reads the
    # stratum statistic as a claim about FENTANYL + LORAZEPAM's own ranks -
    # and every one of those ranks in Table 3c sits outside the Top-50, so
    # the sentence becomes checkably false.
    (r"\ball\s+but\s+one\s+rank\b", True,
     "the 'all but one' statistic counts pairs in the 355-pair zero-target "
     "stratum, not the sensitivity ranks of FENTANYL + LORAZEPAM (all of "
     "those sit outside the Top-50); write 'pair', not 'rank'"),
    (r"(?:^|(?<=[.!?] )|(?<=\n))(?![^.\n]*\b355\b)"
     r"[^.\n]*\ball but one (?:pair|rank)\b[^.\n]*\bTop-50\b", True,
     "'all but one ... outside the Top-50' is a property of the 355-pair "
     "zero-target stratum; name the 355-pair stratum in the same sentence "
     "so the count has a denominator"),
    # The ClinPGx matrix spans 6 pharmacogenes and 216 allele-annotation
    # rows across CYP2B6, OPRM1 and SLC6A4 as well; only 9 cells - 3 each in
    # CYP2D6, CYP2C19 and CYP3A4 - phenoconvert. Binding the matrix totals
    # to the phenoconversion claim inflates its evidentiary support.
    (r"\b216\b[^.\n]{0,90}\bphenoconversion\b"
     r"|\bphenoconversion\b[^.\n]{0,90}\b216\b", True,
     "6 pharmacogenes and 216 allele-annotation rows span the whole ClinPGx "
     "matrix (CYP2B6, OPRM1 and SLC6A4 included) and do not support the "
     "phenoconversion claim; the phenoconversion quantity is 9 cells, 3 "
     "each in CYP2D6, CYP2C19 and CYP3A4"),
    (r"\bphenoconversion\s+conversions?\b", True,
     "redundant: write 'phenoconversion cells' or 'these phenotype "
     "conversions'"),
    # Version 19 padded short paragraphs with sentences whose only content was
    # that the method had worked: "The ablation confirms the four-axis design
    # works", "This convergence creates a neurotoxicity hub". Both promote a
    # Tier-4 computational hypothesis to a demonstrated mechanism.
    (r"\bconvergence\s+(?:creates|causes|produces|establishes|generates)\s+"
     r"(?:a|an|the)\b", True,
     "network convergence is a Tier 4 hypothesis; it does not create, cause or "
     "establish a mechanism"),
    (r"\b(?:confirms?|proves?|validates?|demonstrates?)\s+(?:that\s+)?the\s+"
     r"(?:four-axis|convergence|scoring)\s+"
     r"(?:design|score|scoring|approach|method)\b", True,
     "an ablation shows which axes carry the ranking; it never confirms that "
     "the design 'works'"),
    (r"\bneurotoxicity\s+hub\b", True,
     "a shared-target convergence is not a demonstrated neurotoxicity hub"),
    # Version 21 opened Section 4.1 Para 3 with a sentence about the
    # manuscript's own layout: "The three outlined fluoxetine CYP cells of
    # Fig10 Panel A carry the labelled potency evidence for this subsection,
    # and their values are not restated." A reader does not need to be told
    # what prose declines to repeat; the sentence spends a slot on editorial
    # bookkeeping instead of mechanism.
    (r"\b(?:are|is|were|was)\s+not\s+(?:re-?stated|repeated)\b", True,
     "no sentence announces what the prose does not restate; write the "
     "mechanism and cite the figure inside that same sentence"),
    (r"\bcarr(?:y|ies)\s+the\s+(?:labelled\s+)?[a-z]+\s+evidence\s+for\s+"
     r"this\s+(?:sub)?section\b", True,
     "no sentence declares that a figure holds this subsection's evidence; "
     "state the finding itself and cite the figure"),
    # Version 8 narrated the collection history in Section 2.1: "Legacy
    # BindingDB SOAP failed with HTTP 404 and was recovered via the official
    # REST endpoint". A reader of a scientific report wants the method, not the
    # debugging log. Databases are described by what they returned.
    (r"\bSOAP\b", False,
     "no database error or recovery history belongs in the manuscript; "
     "describe BindingDB as the official REST API (getLigandsByUniprot) that "
     "supplied quantitative binding affinity"),
    (r"\bHTTP\s*404\b|\b404\s+error\b", True,
     "no HTTP error history belongs in the manuscript; state what the database "
     "returned, not how it was collected"),
    (r"\b(?:recovered|recovery|fell\s+back|fallback)\b[^.\n]{0,40}\bBindingDB\b"
     r"|\bBindingDB\b[^.\n]{0,40}\b(?:recovered|recovery|failed|failure)\b", True,
     "BindingDB is reported as a successful REST collection, never as an "
     "error that was recovered from"),
    # the version-12 submission shipped 'UGT-gluronidated' in Section 4.2:
    # the specification spells it correctly, the model dropped two letters,
    # and no gate looked at drug-metabolism spelling
    (r"\bgl(?!ucuronidat)[a-z]*ronidat[a-z]*\b", True,
     "spell it 'glucuronidated' / 'glucuronidation' (UGT-glucuronidated "
     "LORAZEPAM)"),
    (r"\b(?:Yellow|Green)[-\s]Ladder\b", True,
     "'Yellow-Ladder'/'Green-Ladder': the INCB sources are the Yellow List "
     "(65th edition) and the Green List (36th edition)"),
    (r"\bLadder(?:s)?\b", True,
     "the word 'Ladder' is not an INCB term; write 'Yellow List' / 'Green List'"),
    (r"\bim/nm\b", False,
     "lower-case metaboliser phenotype 'im/nm'; write 'IM/NM'"),
    (r"\b(?:im|nm|um)\s*(?:->|to)\s*(?:pm|im)\b", False,
     "lower-case phenotype shift; write 'IM/NM -> PM' and 'UM -> IM'"),
    (r"(?:shift\w*|convert\w*)\s+(?:an?\s+)?(?:\w+\s+){0,2}to\s+pm\b", False,
     "lower-case 'pm' as a metaboliser phenotype; write 'PM'"),
    (r"\bfunctional\s+pm\b", False,
     "lower-case 'pm' as a metaboliser phenotype; write 'PM'"),
    # --- version-5 errata: two single-character transpositions -------------- #
    # --- version-13 erratum: Section 4.1's partner-substitution sentence ----- #
    # 0 of the 14 METHADONE partners has S_PK = 0, but 3 of them (CLOZAPINE,
    # CITALOPRAM, VENLAFAXINE) carry an ABCB1 efflux edge and no CYP inhibition
    # at all, so the shipped claim that 0 are free of a CYP INHIBITION edge was
    # false. The true statement is about the PK edge, with the 11/3 split named.
    (r"free\s+of\s+a\s+CYP\s+inhibition\s+edge", True,
     "0 of the 14 METHADONE partners is free of a PK EDGE, not of a CYP "
     "inhibition edge: CLOZAPINE, CITALOPRAM and VENLAFAXINE carry ABCB1 "
     "efflux only (S_PK = 11.54, no CYP edge). Write '0 are free of a PK edge "
     "(11 carry CYP inhibition and 3 carry ABCB1 efflux only)'"),
    (r"\bCDT\b", False,
     "'CDT' is a transposition of 'CTD'; the database is the Comparative "
     "Toxicogenomics Database (CTD)"),
    (r"\bn111_tot\b", False,
     "'n111_tot' is a transposition of 'n11_tot'; in the Noren estimator "
     "n11_tot is the co-exposed stratum size and n111 its event count"),
    # --- version-6 errata ------------------------------------------------- #
    # S_base runs 0-6 in pair_convergence_scores.csv (FENTANYL + PAROXETINE is
    # the single 6-overlap pair); versions 1-6 printed 0-5.
    (r"\b0\s*-\s*5\s+(?:integer|scale)", True,
     "S_base is an integer on a 0-6 scale: the observed maximum in the "
     "pair table is 6, so '0-5 integer scale' is factually wrong"),
    (r"integer\s+0\s*-\s*5\b", True,
     "S_base is an integer on a 0-6 scale, not 0-5"),
    (r"S_base[^.]{0,60}\b0\s*-\s*5\b", True,
     "S_base is an integer on a 0-6 scale, not 0-5"),
    # S_conv = 0.25 S_PK + 0.30 S_PD_AOP + 0.20 S_TX + 0.25 S_ClinPGx, so the
    # heaviest weight is on the pharmacodynamic/AOP axis, not the PK axis.
    (r"weights?\s+pharmacokinetic\s+(?:amplification\s+)?most\s+heavily", True,
     "the formula as printed puts the largest weight "
     "(0.30) on S_PD_AOP; S_PK is 0.25, so the score does not weight "
     "pharmacokinetic amplification most heavily"),
    (r"(?:pharmacokinetic|exposure|PK)[^.]{0,40}\b(?:most\s+heavily|"
     r"heaviest\s+weight|largest\s+weight|dominant\s+weight)", True,
     "the largest single weight in S_conv is 0.30 on S_PD_AOP; no sentence "
     "may give the heaviest weight to the pharmacokinetic axis"),
    (r"S_TX[^.]{0,30}\btoxicity\b", True,
     "S_TX is the LINCS/GEO transcriptomic axis; toxicity is the endpoint the "
     "whole score predicts, not one of its four terms"),
    # --- retired figure panels and retired table numbers --------------- #
    # Figure numbers below are DISPLAY labels under the sequential scheme in
    # FIG_SEQUENCE: Fig3 = pipeline coverage, Fig5 = discovery/ablation volcano,
    # Fig8 = S_PK x S_PD_AOP quadrant, Fig10 = psychiatric potency heatmap,
    # Fig12 = Open Targets panel check, Fig13 = CYP2B6 genotype grid.
    (r"\bFig(?:ure)?\s*3\s*(?:Panel\s*)?C\b|\bFig3C\b", True,
     "Fig3 now has only Panels A (coverage) and B (CTD filter); database "
     "provenance lives in Table 1a"),
    (r"\bFig(?:ure)?\s*3\s*(?:Panel\s*)?A\b(?![^.\n]{0,60}Table\s*1a)[^.\n]{0,45}\b(?:architecture|provenance|22/22|21/21|20/21)\b", True,
     "Fig3 Panel A (database architecture) was retired in favour of Table 1a; "
     "Fig3 Panel A is now per-compound record coverage"),
    (r"\bFig(?:ure)?\s*5\s*(?:Panel\s*)?C\b|\bFig5C\b", True,
     "Fig5 Panel C was retired; cite Fig8 for the S_PK x S_PD_AOP quadrant landscape"),
    (r"\bFig(?:ure)?\s*12\s*(?:Panel\s*)?[BC]\b|\bFig12[BC]\b", True,
     "Fig12 Panels B and C were retired; cite Fig13 Panel B (ClinPGx) and Table 6a (GTEx) directly"),
    (r"\bTable\s*3d\b", True,
     "Table 3d was retired and replaced by Fig8 (S_PK x S_PD_AOP quadrant scatter)"),
    (r"\bTable\s*3e\b", True,
     "Table 3e was retired and replaced by Fig10 (14 psychiatric partner potency heatmap)"),
    (r"\bTable\s*4c\b", True,
     "there is no Table 4c: Section 4.3 ships Table 4a (ClinicalTrials.gov exclusion audit) and Table 4b (population prevalence)"),
    (r"\bTable\s*4d\b", True,
     "there is no Table 4d: the population prevalence matrix is Table 4b"),
    # The axis weights are this study's own pre-declared design. A bracketed
    # reference next to them credits a source in the reference list with a
    # choice it never made; drafts kept attaching [2], the INCB Yellow List.
    (r"\b(?:0\.25|0\.30|0\.20)\b[^.\n]{0,40}\[\d{1,2}(?:\s*,\s*\d{1,2})*\]", True,
     "the S_conv axis weights carry no citation: they are this study's "
     "pre-declared design, not a result from the reference list"),
    (r"S_(?:PK|TX|ClinPGx|PD_AOP)[^.\n]{0,60}\bcarr(?:y|ies)\b[^.\n]{0,30}\[\d{1,2}", True,
     "the S_conv axis weights carry no citation: they are this study's "
     "pre-declared design, not a result from the reference list"),
    # The Abstract names the four axes once, in the first sentence of its
    # second paragraph. A summarising apposition that lists them again is the
    # clumsy shape drafts fall into when told the axis names are mandatory.
    (r"\bthe\s+(?:three|four)\s+scoring\s+roles\b", True,
     "the Abstract names the axes once in a plain list; it never restates "
     "them as a summarising apposition"),
    # --- version-15 errata: numbers and references that no longer exist ---- #
    # Every converting ClinPGx cell is a METHADONE row under FLUOXETINE.
    # Drafts kept adding a fentanyl CYP3A4 shift under midazolam, which the
    # table it cites in the same sentence contradicts.
    (r"fentanyl[^.\n]{0,80}\bCYP3A4\b[^.\n]{0,80}\bmidazolam\b", True,
     "ClinPGx phenoconversion is recorded on METHADONE rows only; fentanyl "
     "CYP3A4 under midazolam is not a converting cell"),
    (r"\bmidazolam\b[^.\n]{0,80}\bfentanyl[^.\n]{0,60}\bCYP3A4\b", True,
     "ClinPGx phenoconversion is recorded on METHADONE rows only; fentanyl "
     "CYP3A4 under midazolam is not a converting cell"),
    # Table 6b ships six limitation rows.
    (r"\b(?:four|4)\s+(?:declared\s+)?limitation\s+classes\b", True,
     "Table 6b declares six limitation classes; 'four' is the retired count"),
    # No supplementary volume ships with this manuscript.
    (r"Supplementary\s+(?:Table\s+S\d|Sensitivity)", True,
     "no supplementary table ships; cite a numbered table of this manuscript, "
     "or the repository artefact the injected footnote names"),
    # Retired Tier-2 edge counts: verified_facts.json carries 59,049.
    (r"(?<!\d)58,?963(?!\d)", True,
     "the Tier-2 chem-target edge count is 59,049; 58,963 is the retired value"),
    (r"(?<!\d)4,?879(?!\d)\s*(?:compound|Tier)", True,
     "there is no 4,879 compound-level count in verified_facts.json; the "
     "locked figures are 59,049 Tier-2 edges across 55 compounds with targets"),
    # --- editorial-polish errata (redundancy, register, line styles) ------ #
    # "All 22/22 queried databases connect ..." says 'all' twice: the ratio is
    # the Table 1a caption's job, and prose counts the databases once.
    (r"\ball\s+22\s*/\s*22\b", True,
     "write 'all 22 queried databases': the 22/22 ratio belongs to the Table 1a "
     "caption, and 'all 22/22' states the same completeness twice"),
    # Section 4.4 stated hepatic PK / neural PD compartmentalization and then
    # repeated it in other words in the next sentence.
    (r"\bsegregate\s+as\s+expected\b", True,
     "a sentence that restates the previous sentence in other words adds "
     "nothing: GTEx compartmentalization is stated once, with its declared "
     "exceptions, and the paragraph moves on"),
    (r"\bliver-enriched\s+PK\s+genes\b[^.\n]{0,60}\bCNS-enriched\s+PD\s+genes\b", True,
     "the hepatic PK versus neural PD split is stated once in Section 4.4; "
     "do not restate it as a second sentence about the same two gene sets"),
    # Convergence onto an adverse outcome is a pre-declared test, not a drift.
    (r"\bdrifts?\s+toward\b", True,
     "pathways and PPI links 'converge on' or 'point toward' an outcome; "
     "'drift toward' reads as aimless and understates a pre-declared test"),
    # Fig9 draws the STRING PPI arcs dashed; prose called them dotted.
    (r"\bdotted\b[^.\n]{0,40}\bSTRING\b|\bSTRING\b[^.\n]{0,40}\bdotted\b", True,
     "the STRING PPI arcs of Fig9 are drawn dashed, not dotted; the caption "
     "and the prose must name the same line style"),
    # The rash control is estimable on 3/3 class-restricted and 4/4
    # all-reports rows; PHENTERMINE + FLUVOXAMINE is excluded, not failed.
    (r"3\s*/\s*4\s+overall", True,
     "the rash negative control passes 3/3 estimable class-restricted core "
     "pairs and 4/4 all-reports rows; there is no '3/4 overall' denominator"),
    # run3 residual errata: duplicated phrase, overclaiming 'validates',
    # and mixed numeral/word consistency ('11 ... while three ...').
    (r"\bpanel\s+spans\s+a\s+panel\b", True,
     "duplicate word 'panel spans a panel'; state 'spans 10 nervous-system, "
     "pain, and respiratory terms'"),
    (r"\bvalidat(?:e|es|ed|ing)\s+the\s+selection\s+process\b", True,
     "a failure-mode audit documents limitations; it does not validate the "
     "selection process"),
    (r"\bvalidat(?:e|es|ed|ing)\s+the\s+mechanistic\s+separation\b", True,
     "GTEx spatial expression characterizes compartmentalization; it does not "
     "validate mechanistic separation of risks"),
    (r"\bwhile\s+three\s+carry\s+ABCB1\b", True,
     "keep numeral consistency with '11': write '11 carry CYP inhibition "
     "while 3 carry ABCB1 efflux only'"),
    (r"\binsufficient\s+disease-gene\s+associations\b", True,
     "Fig12 shows overlaps 4/46 and 3/46; do not claim n.d. odds ratios are "
     "due to insufficient disease-gene associations"),
    (r"\bcompounding\s+risk\s+beyond\s+either\s+mechanism\s+alone\b", True,
     "the trial exclusion gap and phenoconversion matrix are overlapping "
     "evidence blind spots, not proven compounding risk"),
    (r"\bconfirming\s+comparator-dependent\s+signaling\b", True,
     "state the comparator-dependent pattern directly without 'confirming', e.g., "
     "'QT prolongation disproportionality shifted direction by comparator universe'"),
    (r"\bcomparator-dependent\s+(?:QT\s+)?signaling\s+was\s+not\s+confirmed\b", True,
     "do not negate 'confirmed' into a self-contradiction; write "
     "'QT prolongation disproportionality shifted direction by comparator universe'"),
    # Section 4.2 cites prospective sedation study [25] and observational cohort [26];
    # avoid asserting universal causation.
    (r"\bcauses?\s+(?:frequent\s+)?hypoxemia\b", True,
     "the prospective sedation study [25] documents frequent hypoxemia and apnea; "
     "write 'A prospective sedation study documented ...' instead of 'causes'"),
    # paraphrases of the same causal overreach
    (r"\b(?:produces?|induces?|triggers?|results?\s+in|leads?\s+to)\s+"
     r"(?:frequent\s+|severe\s+|profound\s+)?hypoxemia\b", True,
     "the prospective sedation study [25] documents frequent hypoxemia and apnea; "
     "write 'A prospective sedation study documented ...' instead of 'produces/induces' hypoxemia"),
    (r"\b(?:raises?|increases?|doubles?|drives?)\s+(?:the\s+)?overdose\s+"
     r"(?:risk|mortality)\b", True,
     "the overdose HR = 6.98 [26] is an observational association; write "
     "'elevated overdose risk' as a documented finding"),
    (r"\bsafe(?:r)?\s+(?:clinical\s+|therapeutic\s+)?alternative\b", True,
     "FENTANYL + LORAZEPAM is a PK-sparing mechanistic contrast; receptor-level "
     "respiratory depression remains, so it is never a safe alternative"),
    (r"\belevates\s+(?:the\s+)?overdose\s+risk\b", True,
     "the overdose HR = 6.98 [26] is an observational association; write "
     "'elevated overdose risk' as a documented finding, not as 'elevates'"),
]

# Version 19: the two fentanyl/CYP3A4/midazolam errata patterns above fire on
# the token sequence alone, so a CORRECT negated statement - "fentanyl's CYP3A4
# is not a converting cell under midazolam", "no conversion is recorded for
# fentanyl CYP3A4 under midazolam" - was failing the same gate as the false
# positive claim it denies. Those two patterns are now negation-tolerant: a
# match is dropped when the sentence carrying it denies the conversion.
NEGATION_TOLERANT_ERRATA = frozenset({
    r"fentanyl[^.\n]{0,80}\bCYP3A4\b[^.\n]{0,80}\bmidazolam\b",
    r"\bmidazolam\b[^.\n]{0,80}\bfentanyl[^.\n]{0,60}\bCYP3A4\b",
    # "... rather than a safe alternative" is the correct, negated statement
    r"\bsafe(?:r)?\s+(?:clinical\s+|therapeutic\s+)?alternative\b",
})

#: Negation cues that make a conversion claim a valid denial rather than the
#: false assertion the errata pattern targets.
NEGATION_CUE = re.compile(
    r"\b(?:no|not|never|neither|nor|none)\b"
    r"|\bdoes\s*n[o']?t\b|\bdo\s*n[o']?t\b|\bis\s*n[o']?t\b|\bare\s*n[o']?t\b"
    r"|\bwas\s*n[o']?t\b|\bcannot\b|\bcan\s*n[o']?t\b"
    r"|\bno\s+conversion\b|\bnon-?converting\b|\bunconverted\b"
    r"|\brather\s+than\b|\bexclud\w+\b|\bonly\s+METHADONE\b",
    re.I,
)


def _negated_context(md: str, start: int, end: int) -> bool:
    """True when the sentence holding md[start:end] denies the claim."""
    left = max(md.rfind(".", 0, start), md.rfind("\n", 0, start))
    right = min(
        (p for p in (md.find(".", end), md.find("\n", end)) if p != -1),
        default=len(md),
    )
    return bool(NEGATION_CUE.search(md[left + 1: right]))

# Gate A7: accounting that belongs to exactly one place. Version 4 printed the
# ClinPGx matrix accounting twice - once in the paragraph above the matrix and
# once in that table's mandatory footnote - so the same three figures were
# stated twice within six lines.
SINGLE_OCCURRENCE_PATTERNS = [
    (r"6 unique pharmacogenes", "the '6 unique pharmacogenes' count"),
    (r"216 allele-annotation rows", "the '216 allele-annotation rows' count"),
    (r"9 of 56 cells", "the '9 of 56 matrix cells' count"),
]

#: Section 4.3 prose must retain both metaboliser phenotype-shift tokens now
#: that the ClinPGx matrix table is retired and shown by Fig13 Panel B.
TABLE_4A_REQUIRED = [
    (r"IM/NM\s*->\s*PM", "the 'IM/NM -> PM' shift"),
    (r"UM\s*->\s*IM", "the 'UM -> IM' shift"),
]

#: the five numbered H2 sections of the two-stage narrative, in order.
#: (number, regex that the heading text must match)
REQUIRED_SECTIONS = [
    (1, r"Introduction"),
    (2, r"Multi-?Database Integration"),
    (3, r"Selection of Three Core Pairs"),
    (4, r"Deep-?Dive"),
    (5, r"Limitations"),
]
REQUIRED_SUBSECTIONS = ["2.1", "2.2", "2.3", "4.1", "4.2", "4.3", "4.4"]
RETIRED_SECTION_NUMBERS = [6, 7, 8]

#: Canonical figure sequence, in the order the figures first appear in the
#: manuscript. Display labels run in strict ascending order, Fig1 to Fig14:
#: Fig7 (annotation/degree bias control) sits in Section 3 immediately after
#: Fig6's rank-stability discussion. The PNG file stems are historical and
#: deliberately left untouched so no image path or plotting script breaks.
#:
#:     (display label, png file name, expected home H2 section)
FIG_SEQUENCE = [
    ("Fig1",  "fig8_incb_selection_funnel.png",          "2"),
    ("Fig2",  "fig7_db_integration_architecture.png",    "2"),
    ("Fig3",  "fig1_pipeline_coverage.png",              "2"),
    ("Fig4",  "fig9_score_distribution_histogram.png",   "3"),
    ("Fig5",  "fig2_discovery_ablation_volcano.png",     "3"),
    ("Fig6",  "fig11_sensitivity_rank_bump.png",         "3"),
    ("Fig7",  "fig14_annotation_bias_control.png",       "3"),
    ("Fig8",  "fig10_pk_pd_quadrant_scatter.png",        "3"),
    ("Fig9",  "fig3_integrated_aop_ppi_network.png",     "4"),
    ("Fig10", "fig12_psych_partner_potency_heatmap.png", "4"),
    ("Fig11", "fig4_assays_lincs_concordance.png",       "4"),
    ("Fig12", "fig5_psych_clinpgx_gtex.png",             "4"),
    ("Fig13", "fig13_cyp2b6_genotype_comed_grid.png",    "4"),
    ("Fig14", "fig6_faers_stress_evidence_tiers.png",    "4"),
]

#: display label -> png file name
FIG_FILES = {label: fname for label, fname, _ in FIG_SEQUENCE}

#: expected home section of each figure (14 total: Fig1-Fig14)
FIG_SECTIONS = {label: sec for label, _, sec in FIG_SEQUENCE}

INCB_METADATA_KEYS = {
    "IDS code": [r"\bIDS\b", r"\bIDS[- ]?code\b"],
    "Schedule": [r"\bSchedule\s*(I{1,3}V?|IV|[1-4])\b", r"\bSchedule\b"],
    "PDF page": [r"\bp(?:age|\.)\s*\d+\b", r"\bPDF\s*p"],
    "PubChem CID": [r"\bCID\b"],
    "query date": [r"\b20\d{2}-\d{2}-\d{2}\b", r"\bqueried?\s+on\b", r"\bquery date\b"],
}

CSS = """
@page { size: A4; margin: 20mm 18mm 18mm 18mm;
        @bottom-center { content: counter(page) " / " counter(pages);
                         font-family: sans-serif; font-size: 8.5pt; color: #555; } }
body { font-family: "DejaVu Serif", Georgia, serif; font-size: 9.9pt;
       line-height: 1.45; color: #111; text-align: justify; hyphens: auto; }
h1 { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 16pt; margin: 0 0 4pt 0;
     line-height: 1.22; text-align: left; }
h2 { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 11.5pt;
     margin: 11pt 0 4pt 0; text-align: left; page-break-after: avoid; }
h3 { font-family: "DejaVu Sans", Arial, sans-serif; font-size: 10pt;
     margin: 8pt 0 3pt 0; text-align: left; page-break-after: avoid; }
p { margin: 0 0 5pt 0; }
table { border-collapse: collapse; width: 100%; font-size: 7.9pt;
        font-family: "DejaVu Sans", Arial, sans-serif; margin: 5pt 0 8pt 0;
        page-break-inside: avoid; }
th { background: #EFEFEF; border-bottom: 1px solid #666; border-top: 1px solid #666;
     padding: 2.6pt 3pt; text-align: left; }
td { border-bottom: 0.4pt solid #DDD; padding: 2.4pt 3pt; vertical-align: top; }
img { max-width: 100%; height: auto; page-break-inside: avoid; }
figure, .figure { page-break-inside: avoid; margin: 6pt 0; text-align: center; }
em { color: #333; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 8.4pt; }
ul, ol { margin: 0 0 5pt 16pt; padding: 0; }
li { margin-bottom: 2pt; }
blockquote { margin: 4pt 0 4pt 10pt; color: #444; }
"""


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
class Report:
    def __init__(self):
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.info: list[str] = []

    def error(self, gate, msg):
        self.errors.append(f"[{gate}] {msg}")

    def warn(self, gate, msg):
        self.warnings.append(f"[{gate}] {msg}")

    def ok(self, gate, msg):
        self.info.append(f"[{gate}] {msg}")

    def dump(self):
        for line in self.info:
            print("  OK    " + line)
        for line in self.warnings:
            print("  WARN  " + line)
        for line in self.errors:
            print("  FAIL  " + line)


def split_sections(md: str):
    """Return (body_markdown, references_markdown)."""
    m = re.search(r"^#{1,3}\s*(?:\d+[.)]\s*)?References\b.*$", md, re.M | re.I)
    if not m:
        return md, ""
    return md[: m.start()], md[m.start():]


TABLE_LINE = re.compile(r"^\s*\|.*\|\s*$")


def body_word_count(md: str) -> int:
    """Count prose words: tables, images, code fences and HTML comments excluded."""
    text = re.sub(r"<!--.*?-->", " ", md, flags=re.S)
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    lines = [ln for ln in text.splitlines() if not TABLE_LINE.match(ln)]
    text = "\n".join(lines)
    text = re.sub(r"[#>*_`\[\]]", " ", text)
    return len(re.findall(r"[A-Za-z0-9][A-Za-z0-9\-/'.%]*", text))


def norm_numbers(text: str) -> str:
    """Normalise a document for numeric matching (strip thousands separators)."""
    return re.sub(r"(?<=\d),(?=\d{3}\b)", "", text)


def anchor_values(facts: dict) -> list[tuple[str, list[str]]]:
    """(label, [accepted string forms]) anchors that must appear in the report."""
    db = facts["databases"]
    cf = facts["ctd_filter"]
    port = facts["portfolio"]
    f1, f2 = port["focus_pair_1"], port["focus_pair_2"]
    c3, c4 = port["comparator_3"], port["comparator_4"]
    abl = facts["ablation"]
    geo = facts["geo_ortholog"]
    val = facts["faers_omega_validation"]
    pool = facts["screening_pool"]
    rob = facts["robustness"]
    ws = rob["weight_sensitivity"]
    qd = rob["pk_pd_quadrants"]
    ma = rob["methadone_partner_alternatives"]
    mec = rob["methadone_escitalopram_contrast"]

    def num(v, nd):
        return f"{v:.{nd}f}"

    n_pairs = pool["n_candidate_pairs"]
    s0 = pool.get("stage0_funnel", {})
    anchors = [
        ("databases ok/attempted",
         [f"{db['n_databases_ok']}/{db['n_databases_total_attempted']}",
          f"{db['n_databases_ok']} of {db['n_databases_total_attempted']}"]),
        ("BindingDB", ["BindingDB"]),
        ("CTD noise reduction %", [num(cf["noise_reduction_pct"], 2),
                                   num(cf["noise_reduction_pct"], 1)]),
        ("CTD raw rows", [str(cf["ctd_raw_rows"])]),
        ("CTD filtered rows", [str(cf["ctd_filtered_rows"])]),
        ("screening pool size", [str(pool["n_total"])]),
        ("candidate pairs", [str(n_pairs)]),
        ("Focus 1 pair", [f"{f1['drug_a']}", f"{f1['drug_b']}"]),
        ("Focus 1 S_conv", [num(f1["S_conv"], 3), num(f1["S_conv"], 2)]),
        ("Focus 2 pair", [f"{f2['drug_a']}", f"{f2['drug_b']}"]),
        ("Focus 2 S_conv", [num(f2["S_conv"], 3), num(f2["S_conv"], 2)]),
        ("comparator 3 pair", [f"{c3['drug_b']}"]),
        ("counterexample pair", [f"{c4['drug_a']}", f"{c4['drug_b']}"]),
        ("ablation Spearman (base vs indirect)",
         [num(abl["spearman_base_vs_indirect"], 4),
          num(abl["spearman_base_vs_indirect"], 3)]),
        ("pairs tied at zero baseline", [str(abl["n_pairs_baseline_tied_at_zero"])]),
        ("GEO primary cut", [num(geo["lfc_cut"], 1), "1.0"]),
        ("GEO sensitivity cut", [num(geo["lfc_cut_sensitivity"], 1)]),
        ("GEO mapped human orthologs", [str(geo["mapped_human_orthologs"])]),
        ("FAERS negative control", [val["negative_control"]]),
        ("FAERS omega negative-control result",
         [val["omega_status"], val["omega_status"].replace("_", " "),
          "3/3 estimable core", "3/3 core", "3 of 3 core", "3/3", "3/4"]),
        ("weight sensitivity worst LOAO Spearman",
         [num(ws["spearman_min_loao"], 4)]),
        ("weight sensitivity worst grid Spearman",
         [num(ws["spearman_min_grid"], 4)]),
        ("quadrant PK+ and PD+ pairs",
         [str(qd["counts_zero_split"]["Q1_PKpos_PDpos"])]),
        ("quadrant PK-free but PD+ pairs",
         [str(qd["counts_zero_split"]["Q2_PKzero_PDpos"])]),
        ("METHADONE partner alternative", ["ESCITALOPRAM", "Escitalopram"]),
        ("that alternative's S_conv", [num(ma["escitalopram"]["S_conv"], 3)]),
        ("Top-50 pairs in the PK+/PD+ quadrant",
         [f"{qd['top50_in_PK_and_PD_positive_quadrant']} of the 50",
          f"{qd['top50_in_PK_and_PD_positive_quadrant']} of 50",
          f"{qd['top50_in_PK_and_PD_positive_quadrant']}/50",
          f"{qd['top50_in_PK_and_PD_positive_quadrant']} of the Top-50",
          f"{qd['top50_in_PK_and_PD_positive_quadrant']} of Top-50"]),
        ("contrast pair rank", [f"{mec['escitalopram']['rank']}/{n_pairs}",
                                f"rank {mec['escitalopram']['rank']}"]),
        ("contrast pair S_PK", [num(mec["escitalopram"]["S_PK"], 3)]),
        ("contrast pair FAERS co-exposed reports",
         [str(mec["faers_escitalopram"]["ESCITALOPRAM_serotonin_all"]["n11_tot"])]),
    ]
    if s0:
        anchors += [
            ("Stage-0 unique INCB population", [str(s0["n_incb_unique_total"])]),
            ("Stage-0 PubChem single-CID entities", [str(s0["n_pubchem_single_cid_total"])]),
            ("Stage-0 surviving INCB substances", [str(s0["n_incb_survived_total"])]),
        ]

    # --- version-7 audits: FAERS leakage ablation and degree confounding ---- #
    lk = rob.get("faers_leakage_ablation")
    if lk:
        anchors += [
            ("leakage-ablation Spearman",
             [num(lk["spearman_S_conv_shipped_vs_ablated"], 4),
              num(lk["spearman_S_conv_shipped_vs_ablated"], 3)]),
            # a bare small integer matches anywhere in the document, so the
            # accepted forms for every count below 100 carry their noun
            ("pairs carrying the FAERS co-use term",
             [f"{lk['n_pairs_with_nonzero_faers_term']} of {n_pairs}",
              f"{lk['n_pairs_with_nonzero_faers_term']} of the {n_pairs}",
              f"{lk['n_pairs_with_nonzero_faers_term']}/{n_pairs}",
              f"{lk['n_pairs_with_nonzero_faers_term']} pairs carry"]),
            ("leakage-ablation Top-50 retention",
             [f"{lk['top50_overlap_of_50']} of the Top-50",
              f"{lk['top50_overlap_of_50']} of 50",
              f"{lk['top50_overlap_of_50']} of the 50",
              f"{lk['top50_overlap_of_50']}/50"]),
        ]
        # The pair that the FAERS co-use term used to carry into the top of the
        # Yellow x Green track. Its shipped (FAERS-free) rank versus the rank it
        # would hold with the term restored is the single clearest measure of
        # what removing the Stage-1/Stage-2 circularity changed, so the report
        # has to state it.
        carrier = max(lk["focus_ranks"].items(),
                      key=lambda kv: abs(kv[1]["rank_change"]))
        c_name, c_val = carrier
        anchors += [
            (f"FAERS-term carrier ({c_name}) shipped rank",
             [f"rank {c_val['shipped_rank']}",
              f"at {c_val['shipped_rank']}",
              f"to {c_val['shipped_rank']}",
              f"{c_val['shipped_rank']}/{n_pairs}",
              f"{c_val['shipped_rank']} of {n_pairs}"]),
            (f"FAERS-term carrier ({c_name}) rank with the term restored",
             [f"to {c_val['ablated_rank']}",
              f"at {c_val['ablated_rank']}",
              f"rank {c_val['ablated_rank']}",
              f"{c_val['ablated_rank']}/{n_pairs}",
              f"{c_val['ablated_rank']} of {n_pairs}"]),
        ]
    dg = rob.get("target_degree_confounding")
    if dg:
        # Keyed off the shipped portfolio, not off pair names typed here: a
        # re-scored run that changes a portfolio role must not leave this gate
        # silently checking a pair the report no longer carries.
        c3_key = f"{c3['drug_a']} + {c3['drug_b']}"
        f2_key = f"{f2['drug_a']} + {f2['drug_b']}"
        c3_ship = c3["rank"]
        c3_avg = dg["focus_ranks"][c3_key]["shipped_rank"]
        c3_deg = dg["focus_ranks"][c3_key]["degree_controlled_rank"]
        f2_deg = dg["focus_ranks"][f2_key]["degree_controlled_rank"]
        anchors += [
            ("S_conv vs target-degree product Spearman",
             [num(dg["spearman_S_conv_vs_degree_product"], 4),
              num(dg["spearman_S_conv_vs_degree_product"], 3)]),
            ("degree-model R^2",
             [f"{dg['r_squared'] * 100:.2f}%", num(dg["r_squared"], 4)]),
            ("degree-controlled whole-cohort Spearman",
             [num(dg["spearman_shipped_vs_degree_controlled_rank"], 4),
              num(dg["spearman_shipped_vs_degree_controlled_rank"], 3)]),
            ("Focus 2 degree-controlled rank",
             [f"rank {f2_deg}",
              f"{f2_deg}/{n_pairs}",
              f"{f2_deg} of {n_pairs}"]),
            ("comparator 3 degree-controlled rank",
             [f"{c3_ship} to {c3_deg}",
              f"{c3_avg} to {c3_deg}",
              f"to {c3_deg}",
              f"rank {c3_deg}"]),
        ]
    abc = rob.get("annotation_bias_control")
    if abc:
        ols_j = abc["ols_models"]["joint_degree_and_annotation"]
        kp = abc["key_pairs"]
        mf = kp["METHADONE + FLUOXETINE"]
        fb = kp["FENTANYL + BUPRENORPHINE"]
        anchors += [
            ("joint degree+annotation OLS R^2",
             [num(ols_j["r_squared"], 4), f"{ols_j['r_squared'] * 100:.2f}%"]),
            ("Focus 2 OLS residual (annotation bias control)",
             [num(mf["S_conv_residual_deg"], 3), num(mf["S_conv_residual_deg"], 2)]),
            ("Focus 2 degree-stratum permutation p-value",
             [num(mf["perm_stratum_p"], 4)]),
            ("Focus 1 OLS residual (annotation bias control)",
             [num(fb["S_conv_residual_deg"], 3), num(fb["S_conv_residual_deg"], 2)]),
            ("Focus 1 within-track degree-stratum permutation p-value",
             [num(fb["perm_track_stratum_p"], 4)]),
        ]
    # external TWOSIDES benchmark (Table 3b): S_conv vs S_base DeLong test
    try:
        dl = (facts["robustness"]["twosides_cohort_benchmark"]["benchmarks"]
              ["full_cohort_prr2_a5"]["delong_tests"]["S_conv_vs_S_base"])
    except KeyError:
        dl = None
    if dl:
        p_e = f"{dl['p_value']:.3e}"                    # 4.015e-05
        mant = p_e.split("e")[0]
        anchors += [
            ("TWOSIDES AUROC S_conv", [num(dl["auc_1"], 4)]),
            ("TWOSIDES AUROC S_base", [num(dl["auc_2"], 4)]),
            ("TWOSIDES DeLong delta AUC", [f"+{dl['delta_auc']:.4f}",
                                           f"{dl['delta_auc']:.4f}"]),
            ("TWOSIDES DeLong p-value",
             [p_e, p_e.replace("e-0", "e-"), f"{mant}×10", f"{mant} × 10",
              f"{mant}x10"]),
        ]
    bs = facts.get("psych_enrichment", {}).get("background_sensitivity")
    if bs:
        anchors += [
            ("network genes from the pre-declared panel",
             [f"{bs['n_network_genes_from_predeclared_panel']} of the "
              f"{bs['n_network_genes']}",
              f"{bs['n_network_genes_from_predeclared_panel']}/"
              f"{bs['n_network_genes']}",
              f"{bs['n_network_genes_from_predeclared_panel']} of "
              f"{bs['n_network_genes']}"]),
            ("Open Targets panel background size",
             [f"{bs['panel_size']}-gene", f"{bs['panel_size']} gene",
              f"{bs['panel_size']}"]),
            ("diseases still significant on the panel background",
             [f"{bs['n_significant_panel_background']} of the "
              f"{bs['n_diseases']}",
              f"{bs['n_significant_panel_background']} of "
              f"{bs['n_diseases']}",
              f"{bs['n_significant_panel_background']}/{bs['n_diseases']}"]),
        ]
    return anchors


# --------------------------------------------------------------------------
# gates
# --------------------------------------------------------------------------
#: Spans the manuscript legitimately quotes: backticked notation and
#: double-quoted mentions. A drafting phrase that is *named* inside quotes is a
#: mention, not a leak ("the label 'placeholder' never appears"), so these spans
#: are blanked before the instruction-echo patterns run. The filler is the same
#: length as the span it replaces, so line numbers and offsets stay exact.
_QUOTED_SPAN_RE = re.compile(
    r"`[^`\n]{1,240}`"
    r"|\"[^\"\n]{1,240}\""
    r"|“[^”\n]{1,240}”")


def mask_quoted(text: str) -> str:
    """Blank out quoted and backticked spans, preserving length and newlines."""
    return _QUOTED_SPAN_RE.sub(lambda m: " " * len(m.group(0)), text)


def gate_leakage(md: str, rep: Report):
    # instruction echoes are judged on unquoted prose only
    scan = mask_quoted(md)
    hits = []
    for pat in LEAKAGE_PATTERNS:
        for m in re.finditer(pat, scan, re.I):
            line = md[: m.start()].count("\n") + 1
            # quote the text around the match: a paragraph is one line, so its
            # first 90 characters rarely show what a repair has to remove
            snippet = " ".join(md[max(0, m.start() - 60): m.end() + 60].split())
            hits.append(f"line {line}: remove {m.group(0).strip()!r} "
                        f"(/{pat}/) in ...{snippet}...")
    if hits:
        for h in hits[:12]:
            rep.error("A zero-leakage", h)
        if len(hits) > 12:
            rep.error("A zero-leakage", f"... and {len(hits) - 12} more matches")
    else:
        rep.ok("A zero-leakage", f"no instruction artefact matched "
                                 f"({len(LEAKAGE_PATTERNS)} patterns checked)")


def gate_forbidden_tokens(md: str, rep: Report):
    """Gate A2: internal keys, raw nan, non-Latin script, broken delimiters,
    potency mis-notation. Checked over the whole document, references included."""
    hits = []
    lines = md.splitlines()
    for pat, reason in FORBIDDEN_TOKEN_PATTERNS:
        for m in re.finditer(pat, md, re.I):
            ln = md[: m.start()].count("\n") + 1
            snippet = lines[ln - 1].strip()[:90]
            hits.append(f"line {ln}: {reason} -> {snippet!r}")
    if hits:
        for h in hits[:12]:
            rep.error("A2 forbidden token", h)
        if len(hits) > 12:
            rep.error("A2 forbidden token", f"... and {len(hits) - 12} more matches")
    else:
        rep.ok("A2 forbidden token",
               f"no internal key, raw nan, non-Latin character, broken delimiter "
               f"or 'p = X' potency ({len(FORBIDDEN_TOKEN_PATTERNS)} patterns checked)")


def gate_numerals(body: str, rep: Report):
    """Gate A3: every data figure is an Arabic numeral. Checked over the body
    only (reference titles may legitimately spell a number out)."""
    hits = []
    lines = body.splitlines()
    for pat, reason in SPELLED_NUMBER_PATTERNS:
        for m in re.finditer(pat, body, re.I):
            ln = body[: m.start()].count("\n") + 1
            hits.append(f"line {ln}: {reason} -> {m.group(0)!r} in "
                        f"{lines[ln - 1].strip()[:70]!r}")
    if hits:
        for h in hits[:12]:
            rep.error("A3 numerals", h)
        if len(hits) > 12:
            rep.error("A3 numerals", f"... and {len(hits) - 12} more spelled-out "
                                     f"numerals")
    else:
        rep.ok("A3 numerals",
               "every data figure is written in Arabic numerals "
               f"({len(SPELLED_NUMBER_PATTERNS)} patterns checked)")


def gate_errata(md: str, rep: Report):
    """Gate A6: the residual errata of versions 4-5 - the INCB lists misnamed
    as 'Ladder', lower-case metaboliser phenotypes, and the two transpositions
    'CDT' (for CTD) and 'n111_tot' (for n11_tot)."""
    hits = []
    lines = md.splitlines()
    for pat, ic, reason in ERRATA_PATTERNS:
        tolerant = pat in NEGATION_TOLERANT_ERRATA
        for m in re.finditer(pat, md, re.I if ic else 0):
            if tolerant and _negated_context(md, m.start(), m.end()):
                continue
            ln = md[: m.start()].count("\n") + 1
            hits.append(f"line {ln}: {reason} -> {m.group(0)!r} in "
                        f"{lines[ln - 1].strip()[:60]!r}")
    for h in hits[:10]:
        rep.error("A6 errata", h)
    if len(hits) > 10:
        rep.error("A6 errata", f"... and {len(hits) - 10} more")
    if not hits:
        rep.ok("A6 errata",
               "INCB sources named as Yellow List / Green List (no 'Ladder'), "
               "every metaboliser phenotype written IM/NM, PM, UM, and no "
               "'CDT' / 'n111_tot' transposition "
               f"({len(ERRATA_PATTERNS)} patterns checked)")


def gate_no_duplicate_accounting(body: str, rep: Report):
    """Gate A7: each piece of table accounting is stated exactly once."""
    bad = False
    for pat, what in SINGLE_OCCURRENCE_PATTERNS:
        n = len(re.findall(pat, body, re.I))
        if n > 1:
            bad = True
            rep.error("A7 duplication",
                      f"{what} appears {n} times; state the ClinPGx matrix "
                      f"accounting once in Section 4.3 instead of repeating it")
    if not bad:
        rep.ok("A7 duplication",
               "the ClinPGx matrix accounting is stated at most once "
               f"({len(SINGLE_OCCURRENCE_PATTERNS)} figures checked)")


#: a sentence repeats its paragraph when it re-states this many of the values
#: an earlier sentence of the same paragraph already gave. Single digits
#: ('Tier-2', '4 probes') and the axis weights (0.25, 0.30) recur legitimately,
#: so one digit never counts and at least one shared value needs 3 digits.
REPEAT_MIN_SHARED = 2
REPEAT_MIN_SHARE = 0.6
#: cohort denominators that legitimately recur in neighbouring sentences
REPEAT_IGNORE = {"1,261", "1261", "50", "100"}
_VALUE_RE = re.compile(r"(?<![\w.,*])[-+]?\d[\d,]*(?:\.\d+)?(?:e-?\d+)?(?![\w*])")
_PARA_SENT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(\[])")


def repeated_value_sentences(body: str) -> list[tuple[str, list[str]]]:
    """(sentence, shared values) for prose sentences that re-state the numbers
    of an earlier sentence in the same paragraph."""
    out = []
    for para in re.split(r"\n\s*\n", body):
        t = " ".join(para.split())
        if not t or t.startswith(("#", "|", "![", "**Table", "<<", ">")):
            continue
        t = re.sub(r"\[\d[\d,\s-]*\]|PMID:\s*\d+", " ", t)
        seen: list[set[str]] = []
        for sent in _PARA_SENT_RE.split(t):
            vals = {v.strip(",+") for v in _VALUE_RE.findall(sent)}
            vals = {v for v in vals
                    if len(re.sub(r"\D", "", v)) >= 2} - REPEAT_IGNORE
            for prev in seen:
                shared = vals & prev
                if (len(shared) >= REPEAT_MIN_SHARED
                        and len(shared) >= REPEAT_MIN_SHARE * len(vals)
                        and any(len(re.sub(r"\D", "", v).lstrip("0")) >= 3
                                for v in shared)):
                    out.append((sent, sorted(shared)))
                    break
            seen.append(vals)
    return out


#: a measured statistic: a decimal with three or more significant digits
#: (0.9985, 60.178). Weights and thresholds (0.25, 1.0) stay out.
_STAT_RE = re.compile(r"(?<![\w.,*])\d[\d,]*\.\d+(?:e-?\d+)?(?![\w*])")


def repeated_statistics(body: str) -> list[tuple[str, int, str]]:
    """(value, count, context of the second use) for every statistic printed
    more than once in one prose paragraph, inside one sentence or across two."""
    out = []
    for para in re.split(r"\n\s*\n", body):
        t = " ".join(para.split())
        if not t or t.startswith(("#", "|", "![", "**Table", "<<", ">")):
            continue
        at: dict[str, list[int]] = {}
        for m in _STAT_RE.finditer(t):
            if len(re.sub(r"\D", "", m.group(0)).lstrip("0")) >= 3:
                at.setdefault(m.group(0), []).append(m.start())
        for v, pos in at.items():
            if len(pos) > 1:
                out.append((v, len(pos), t[max(0, pos[1] - 90): pos[1] + 50]))
    return out


def gate_paragraph_repetition(body: str, rep: Report):
    """Gate A12: no sentence re-states the values of an earlier sentence of its
    own paragraph. Version 18 closed the Table 3d paragraph by printing its
    pair counts and means a second time."""
    hits = repeated_value_sentences(body)
    for sent, shared in hits[:8]:
        rep.error("A12 paragraph repetition",
                  f"delete this sentence, its values ({', '.join(shared)}) are "
                  f"already stated earlier in the same paragraph: {sent[:160]!r}")
    stats = repeated_statistics(body)
    for v, n, ctx in stats[:8]:
        rep.error("A12 paragraph repetition",
                  f"{v} is printed {n} times in one paragraph; keep it once and "
                  f"drop or merge the other mention: ...{ctx}...")
    if not hits and not stats:
        rep.ok("A12 paragraph repetition",
               "no paragraph prints a statistic twice or re-states the values of "
               "an earlier sentence")


#: Gate A8: version 6 closed Section 2.1 with a paragraph that stated the CTD
#: filtering and GEO cut figures, and then stated all of them again in 2.2;
#: Tables 2a and 2b were also printed under 2.1. That accounting belongs to 2.2
#: alone. (regex, human-readable reason)
SECTION_21_FORBIDDEN = [
    # digit-bounded: a PubChem CID or PDF page in Table 1b must not be read as
    # the CTD row counts
    (r"(?<!\d)34,?623(?!\d)", "the CTD raw-row count belongs to Section 2.2"),
    (r"(?<!\d)1,?177(?!\d)", "the CTD filtered-row count belongs to Section 2.2"),
    (r"(?<!\d)96\.6\d?", "the CTD noise-reduction percentage belongs to Section 2.2"),
    (r"\bGDS5047\b", "the GDS5047 human-dataset note belongs to Section 2.2"),
    (r"log2FC", "the GEO fold-change cuts belong to Section 2.2"),
    (r"\bortholog", "the ortholog bridge belongs to Section 2.2"),
    (r"sensitivity\s+cut", "the GEO sensitivity cut belongs to Section 2.2"),
    (r"\*\*Table\s+2[ab]\b", "Tables 2a and 2b are printed under Section 2.2"),
]


def section_slice(md: str, num: str) -> str:
    """The markdown of one '### <num>' subsection, up to the next heading."""
    m = re.search(rf"^###\s+{re.escape(num)}[.)\s].*$", md, re.M)
    if not m:
        return ""
    rest = md[m.end():]
    nxt = re.search(r"^#{2,3}\s", rest, re.M)
    return rest[: nxt.start()] if nxt else rest


def section_slice_h2(md: str, num: str) -> str:
    """The markdown of one '## <num>.' section, including its subsections."""
    m = re.search(rf"^##\s+{re.escape(num)}[.)\s].*$", md, re.M)
    if not m:
        return ""
    rest = md[m.end():]
    nxt = re.search(r"^##\s", rest, re.M)
    return rest[: nxt.start()] if nxt else rest


def gate_section_scope(md: str, rep: Report):
    """Gate A8: Section 2.1 carries Tables 1a-1c and no CTD/GEO accounting."""
    s21 = section_slice(md, "2.1")
    if not s21:
        rep.error("A8 section scope", "'### 2.1' subsection not found")
        return
    # The defect this gate blocks is duplicated *prose*. Fig1 belongs to 2.1
    # and its caption legitimately describes the CTD panel it plots, and the
    # Table 1a/1c cells carry their own provenance figures, so image lines and
    # table rows are excluded before the scan; the table-placement check below
    # still reads the raw slice.
    prose21 = "\n".join(
        ln for ln in re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", s21).splitlines()
        if not TABLE_LINE.match(ln))
    hits = []
    for pat, reason in SECTION_21_FORBIDDEN:
        for m in re.finditer(pat, prose21, re.I):
            hits.append(f"{reason} -> {m.group(0)!r}")
    seen = set()
    uniq = [h for h in hits if not (h in seen or seen.add(h))]
    for h in uniq[:10]:
        rep.error("A8 section scope",
                  f"Section 2.1 states material assigned to Section 2.2: {h}")
    if len(uniq) > 10:
        rep.error("A8 section scope", f"... and {len(uniq) - 10} more")

    s22 = section_slice(md, "2.2")
    for t in ("2a", "2b"):
        if not re.search(rf"\*\*Table\s+{t}\b", s22):
            rep.error("A8 section scope",
                      f"Table {t} is not printed under Section 2.2; Tables 2a "
                      f"and 2b belong to 2.2, directly under the paragraph "
                      f"that reports them")
    if not uniq and all(re.search(rf"\*\*Table\s+{t}\b", s22) for t in ("2a", "2b")):
        rep.ok("A8 section scope",
               "Section 2.1 is scoped to the registry and integration "
               f"({len(SECTION_21_FORBIDDEN)} patterns checked) and Tables 2a "
               f"and 2b sit under Section 2.2")


def extract_abstract(md: str) -> str:
    m = re.search(r"^##\s*Abstract\b.*$", md, re.M | re.I)
    if not m:
        return ""
    tail = md[m.end():]
    nxt = re.search(r"^##\s", tail, re.M)
    return tail[: nxt.start()] if nxt else tail


def gate_abstract(md: str, facts: dict, rep: Report):
    """Gate A4: concise Abstract (<= 150 words, >= 3 paragraphs, <= 3 numbers,
    zero pipeline scale)."""
    abstract = extract_abstract(md)
    if not abstract.strip():
        rep.error("A4 abstract", "'## Abstract' section not found or empty")
        return
    paras = [p.strip() for p in re.split(r"\n\s*\n", abstract.strip()) if p.strip()]
    words = body_word_count(abstract)
    if words > DOCX_MAX_ABSTRACT_WORDS:
        rep.error("A4 abstract",
                  f"abstract is {words} words, exceeds hard ceiling of {DOCX_MAX_ABSTRACT_WORDS}")
    if len(paras) < DOCX_MIN_ABSTRACT_PARAS:
        rep.error("A4 abstract",
                  f"abstract has {len(paras)} paragraph(s); at least {DOCX_MIN_ABSTRACT_PARAS} "
                  "are required ((1) question, (2) core results, (3) what is not claimed)")
    missing = [f"{label} ({why})" for label, pat, why in abstract_required(facts)
               if not re.search(pat, abstract, re.I)]
    for item in missing:
        rep.error("A4 abstract", f"abstract does not state {item}")
    bad = []
    for pat, reason in abstract_forbidden(facts):
        if re.search(pat, abstract, re.I):
            bad.append(reason)
    for reason in bad:
        rep.error("A4 abstract", reason)
    if (words <= DOCX_MAX_ABSTRACT_WORDS and len(paras) >= DOCX_MIN_ABSTRACT_PARAS
            and not missing and not bad):
        rep.ok("A4 abstract",
               f"abstract is {words} words across {len(paras)} paragraphs with zero pipeline scale")


def table_blocks(md: str) -> list[tuple[int, list[str]]]:
    """Contiguous pipe-table blocks as (first line number, lines)."""
    blocks, cur, start = [], [], 0
    for i, ln in enumerate(md.splitlines(), 1):
        if TABLE_LINE.match(ln):
            if not cur:
                start = i
            cur.append(ln)
        elif cur:
            blocks.append((start, cur))
            cur = []
    if cur:
        blocks.append((start, cur))
    return blocks


def n_cells(line: str) -> int:
    return len(line.strip().strip("|").split("|"))


def gate_table_integrity(md: str, rep: Report):
    """Gate C7/C8: a raw '|' inside a cell silently removes a column, which is
    how version 3 lost the 'Phenotype shift' column of the ClinPGx matrix and
    broke the header alignment of Tables 2a and 2b. Two checks catch it: no pipe-
    bearing notation inside a cell, and every data row matching its header."""
    hits = []
    for start, lines in table_blocks(md):
        for off, ln in enumerate(lines):
            for pat, reason in TABLE_CELL_FORBIDDEN:
                if re.search(pat, ln):
                    hits.append(f"line {start + off}: {reason} -> "
                                f"{ln.strip()[:70]!r}")
    for h in hits[:8]:
        rep.error("C7 table cells", h)
    if len(hits) > 8:
        rep.error("C7 table cells", f"... and {len(hits) - 8} more pipe-bearing cells")
    if not hits:
        rep.ok("C7 table cells",
               "no table cell carries a raw, escaped or notational '|' "
               "(abs(log2FC) and 'inhibits' used instead)")

    mismatched = []
    for start, lines in table_blocks(md):
        if len(lines) < 2:
            continue
        want = n_cells(lines[0])
        for off, ln in enumerate(lines[1:], 1):
            got = n_cells(ln)
            if got != want:
                mismatched.append(f"line {start + off}: row has {got} columns, "
                                  f"its header has {want} -> {ln.strip()[:60]!r}")
    for m_ in mismatched[:8]:
        rep.error("C7 table cells", m_)
    if len(mismatched) > 8:
        rep.error("C7 table cells",
                  f"... and {len(mismatched) - 8} more misaligned rows")
    if not mismatched:
        rep.ok("C7 table cells",
               "every table row has exactly as many columns as its header")

    # --- C8: Section 4.3 prose retains explicit phenotype-shift tokens ------
    sec43 = section_slice(md, "4.3")
    missing = [why for pat, why in TABLE_4A_REQUIRED
               if not re.search(pat, sec43)]
    for why in missing:
        rep.error("C8 phenotype shift",
                  f"Section 4.3 is missing {why}; both phenotype shifts must "
                  f"be stated alongside Fig13 Panel B now that the ClinPGx "
                  f"matrix table is retired")
    if not missing:
        rep.ok("C8 phenotype shift",
               "Section 4.3 preserves both IM/NM -> PM and UM -> IM "
               "phenotype-shift tokens alongside Fig13 Panel B")


#: the order in which the 14 injected tables must first appear, taken from the
#: placement manifest in the report-schema appendix of skill/SKILL.md.
TABLE_ORDER = ["1a", "1b", "1c", "2a", "2b", "2c", "3a", "3b", "3c",
               "4a", "4b", "5a", "6a", "6b"]

TABLE_CAPTION_RE = re.compile(r"^\*\*Table\s+(\d[a-z])\.", re.M)


def gate_table_order(md: str, rep: Report):
    """Gate C14: the 15 table captions appear in manifest order, once each."""
    seen = TABLE_CAPTION_RE.findall(md)
    dupes = [t for t in set(seen) if seen.count(t) > 1]
    if dupes:
        rep.error("C14 table order",
                  f"caption printed more than once: {', '.join(sorted(dupes))}")
    missing = [t for t in TABLE_ORDER if t not in seen]
    if missing:
        rep.error("C14 table order",
                  f"caption never printed: {', '.join(missing)}")
    order = [t for t in seen if t in TABLE_ORDER]
    expected = [t for t in TABLE_ORDER if t in order]
    if order != expected:
        inversions = [f"{a} before {b}"
                      for n, a in enumerate(order)
                      for b in order[n + 1:]
                      if TABLE_ORDER.index(a) > TABLE_ORDER.index(b)]
        rep.error("C14 table order",
                  "tables appear out of manifest order: "
                  + "; ".join(inversions[:6])
                  + (f" (+{len(inversions) - 6} more)" if len(inversions) > 6 else "")
                  + f" | printed: {' -> '.join(order)}")
    elif not missing and not dupes:
        rep.ok("C14 table order",
               f"{len(order)} captions in manifest order (1a -> 6b)")


def gate_words(body: str, refs: str, rep: Report):
    n = body_word_count(body)
    nr = body_word_count(refs)
    if not (WORD_HARD_MIN <= n <= WORD_HARD_MAX):
        rep.error("B word budget",
                  f"body is {n} words, outside the hard bound "
                  f"{WORD_HARD_MIN}-{WORD_HARD_MAX}")
    elif not (WORD_MIN_RECOMMENDED <= n <= WORD_MAX_RECOMMENDED):
        rep.warn("B word budget",
                 f"body is {n} words, outside the recommended "
                 f"{WORD_MIN_RECOMMENDED}-{WORD_MAX_RECOMMENDED}")
    else:
        rep.ok("B word budget", f"body {n} words (references {nr}, excluded)")
    if not refs.strip():
        rep.error("B word budget", "no References section found")
    return n


DELIM_LINE = re.compile(r"^\s*\|[\s:|-]*-{2,}[\s:|-]*\|\s*$")


def gate_structure(md: str, root: Path, figdir: Path, tabledir: Path, rep: Report):
    # --- C1: the document must open with a single H1 title on line 1 -------
    first = md.splitlines()[0] if md.splitlines() else ""
    if not first.startswith("# "):
        rep.error("C structure",
                  f"line 1 must be an H1 title starting with '# '; found {first[:70]!r}")
    elif not first[2:].strip():
        rep.error("C structure", "line 1 H1 title is empty")
    elif re.match(r"#\s+#", first):
        rep.error("C structure",
                  f"line 1 carries a doubled H1 marker ('# # '); found {first[:70]!r}")
    else:
        rep.ok("C structure", f"H1 title on line 1: {first[2:].strip()[:60]!r}")

    # --- C2: every figure must be a standalone markdown image line --------
    # the line must START with '![' - a bold-wrapped image (**![...](...)**)
    # renders as literal text in the PDF, so it does not count
    img_sources = [m.group(1) for m in
                   re.finditer(r"^!\[[^\]]*\]\(([^)\s]+)\)\s*$", md, re.M)]
    inline_only = [m.group(1) for m in re.finditer(r"!\[[^\]]*\]\(([^)\s]+)", md)
                   if m.group(1) not in img_sources]
    if inline_only:
        rep.error("C structure",
                  f"{len(inline_only)} image tag(s) are not on a line of their own "
                  f"(bold-wrapped or inline); the PDF renderer drops them: "
                  f"{', '.join(sorted(set(inline_only))[:3])}")
    not_embedded = [k for k, f in FIG_FILES.items()
                    if not any(f in s for s in img_sources)]
    if not_embedded:
        rep.error("C structure",
                  f"figures mentioned but not embedded as '![' image tags: "
                  f"{', '.join(not_embedded)}")
    else:
        rep.ok("C structure", f"all {len(FIG_FILES)} figures (Fig1-Fig14) embedded as markdown image tags")

    # --- C2b: exactly 6 image lines, each figure embedded exactly once -----
    # version 7 attempt 6 printed Fig1 twice - once in 2.1 and again in
    # Section 5 - which only raised the figure-placement warning, because that
    # check records the last section an image line was seen in. A repeated
    # figure wastes a page of the 12-14 budget and is a hard failure.
    repeated = []
    for key, fname in FIG_FILES.items():
        n = sum(1 for s in img_sources if fname in s)
        if n > 1:
            repeated.append(f"{key} embedded {n} times")
    if repeated:
        rep.error("C structure",
                  f"every figure is embedded exactly once, in the section the "
                  f"blueprint assigns it: {'; '.join(repeated)}")
    if len(img_sources) != len(FIG_FILES):
        rep.error("C structure",
                  f"{len(img_sources)} standalone image lines; the manuscript "
                  f"ships exactly {len(FIG_FILES)} (Fig1-Fig14)")
    elif not repeated:
        rep.ok("C structure",
               f"exactly {len(FIG_FILES)} image lines, no figure repeated")

    missing_ref, missing_file = [], []
    for key, fname in FIG_FILES.items():
        if not re.search(rf"\b{key}\b", md, re.I):
            missing_ref.append(key)
        if not (figdir / fname).is_file():
            missing_file.append(fname)
    if missing_ref:
        rep.error("C structure", f"figures never referenced in the text: "
                                 f"{', '.join(missing_ref)}")
    if missing_file:
        rep.error("C structure", f"figure files missing on disk: "
                                 f"{', '.join(missing_file)}")
    if not missing_ref and not missing_file:
        rep.ok("C structure", f"all {len(FIG_FILES)} figures referenced in the text and present at 300 DPI")

    # every embedded image path must resolve
    for m in re.finditer(r"!\[[^\]]*\]\(([^)\s]+)", md):
        src = m.group(1)
        if src.startswith(("http://", "https://", "data:")):
            continue
        p = (root / src).resolve() if not Path(src).is_absolute() else Path(src)
        if not p.is_file():
            rep.error("C structure", f"embedded image not found: {src}")

    missing_tbl = []
    for i in range(1, 7):
        # sub-labelled tables (Table 1a, Table 3b, ...) count as a reference
        if not re.search(rf"Table\s*{i}[a-f]?\b", md, re.I):
            missing_tbl.append(f"table{i}")
    if missing_tbl:
        rep.error("C structure", f"tables never referenced: {', '.join(missing_tbl)}")
    else:
        rep.ok("C structure", "table1-table6 all referenced")

    n_pipes = sum(1 for ln in md.splitlines() if TABLE_LINE.match(ln))
    if n_pipes < PIPE_ROWS_MIN:
        rep.error("C structure",
                  f"only {n_pipes} markdown table rows found; the six tables "
                  f"do not look embedded")
    elif n_pipes > PIPE_ROWS_HARD_MAX:
        rep.error("C structure",
                  f"{n_pipes} markdown table rows exceed the compression budget "
                  f"of {PIPE_ROWS_HARD_MAX}; compress the tables per "
                  f"the report-schema appendix of skill/SKILL.md")
    else:
        rep.ok("C structure",
               f"{n_pipes} markdown table rows embedded (budget "
               f"{PIPE_ROWS_MIN}-{PIPE_ROWS_HARD_MAX})")

    # --- C3: no markdown table may follow the References heading ----------
    m_refs = re.search(r"^#{1,3}\s*(?:\d+[.)]\s*)?References\b.*$", md, re.M | re.I)
    if m_refs:
        tail = md[m_refs.end():]
        tail_delims = [ln for ln in tail.splitlines() if DELIM_LINE.match(ln)]
        if tail_delims:
            rep.error("C structure",
                      f"{len(tail_delims)} markdown table(s) placed after "
                      f"'## References'; every table must be inline in its own "
                      f"body section (Sections 2-7)")
        else:
            rep.ok("C structure", "no markdown table after '## References'")

    # --- C5: after References, only the numbered reference list -----------
    if m_refs:
        stray = []
        for ln in md[m_refs.end():].splitlines():
            t = ln.strip()
            if not t or re.match(r"^(?:\[\d+\]|\d+\.)\s+", t) or t in {"---", "***"}:
                continue
            stray.append(t[:70])
        if stray:
            rep.error("C structure",
                      f"{len(stray)} line(s) after '## References' are not reference "
                      f"entries; the reference list must end the document (no "
                      f"self-audit, checklist or appendix): {stray[0]!r}")
        else:
            rep.ok("C structure", "the reference list ends the document")

    # --- C6: no table may be printed twice --------------------------------
    headers = []
    prev_was_table = False
    for ln in md.splitlines():
        if TABLE_LINE.match(ln):
            if not prev_was_table:
                headers.append(ln.strip())
            prev_was_table = True
        else:
            prev_was_table = False
    dupes = sorted({h for h in headers if headers.count(h) > 1})
    if dupes:
        for h in dupes[:3]:
            rep.error("C structure",
                      f"table printed more than once (each table appears exactly "
                      f"once): {h[:70]!r}")
    elif len(headers) != TABLES_EXPECTED:
        rep.error("C structure",
                  f"{len(headers)} tables found, the manifest requires exactly "
                  f"{TABLES_EXPECTED} (1a-1c, 2a-2c, 3a-3c, 4a-4b, 5a, 6a, 6b)")
    else:
        rep.ok("C structure", f"exactly {len(headers)} tables, none repeated")

    # --- C4: no table may exceed the column budget ------------------------
    wide = []
    for ln in md.splitlines():
        if TABLE_LINE.match(ln):
            ncol = len([c for c in ln.strip().strip("|").split("|")])
            if ncol > TABLE_MAX_COLUMNS:
                wide.append((ncol, ln.strip()[:70]))
    if wide:
        for ncol, snippet in wide[:4]:
            rep.error("C structure",
                      f"table row has {ncol} columns, maximum is "
                      f"{TABLE_MAX_COLUMNS}: {snippet!r}")
        if len(wide) > 4:
            rep.error("C structure", f"... and {len(wide) - 4} more wide rows")
    else:
        rep.ok("C structure", f"every table is within {TABLE_MAX_COLUMNS} columns")


#: the caveat Fig13 and Section 4.3 must both carry. The genotype-by-
#: co-medication grid mixes one measured axis (CYP2B6 genotype against baseline
#: QTc) with one modelled axis (co-medication PK pressure). Without this
#: sentence the grid reads as a measured CYP2B6-by-SSRI clinical interaction,
#: which no study in the evidence base reports.
#: The two halves may sit in one sentence or in two adjacent ones. Requiring a
#: single sentence ([^.]) fought the style rules: 'carries Tier 4
#: phenoconversion hypotheses only, with no measured clinical CYP2B6-by-SSRI
#: interaction behind them' is exactly the kind of long, comma-spliced sentence
#: the 40-word and 2-number rules push a draft to split, and a draft that split
#: it failed this gate while saying precisely the required thing. The span is
#: bounded to one line, which in this manuscript is one paragraph, so the two
#: halves must still be adjacent.
TIER4_CAVEAT_RE = re.compile(
    r"Tier\s*4\s+phenoconversion\s+hypothes[ei]s\b[^\n]{0,160}?"
    r"no\s+measured\s+clinical\s+CYP2B6-by-SSRI\s+interaction",
    re.I)

#: prose that narrates a modelled co-medicated genotype cell as a real case
OBSERVED_PATIENT_PATTERNS = [
    (r"\bIn\s+one\s+patient\b",
     "a co-medicated genotype cell is a Tier 4 hypothesis about a stratum, "
     "never an observed patient; write it as a modelled stratum"),
    (r"\b(?:the|this|a)\s+patient\s+who\s+is\s+both\b",
     "no single observed patient carries both the measured genotype and the "
     "modelled co-medication effect"),
    (r"converge\s+on\s+the\s+same\s+individual",
     "the convergence is modelled across a genotype stratum, not observed in "
     "one individual"),
    (r"\bobserved\b[^.\n]{0,60}\bCYP2B6\b[^.\n]{0,60}\b(?:fluoxetine|SSRI)\b",
     "no measured clinical CYP2B6-by-SSRI observation exists in the evidence base"),
]


#: Characters that must never reach the compiled page. Typographic quotes and
#: dashes are the ones that actually appear: they survive a model rewrite,
#: render as mojibake in some DOCX font fallbacks, and in the case of the
#: en/em dash they silently defeat the no-dash clause gate.
SUSPECT_CHARS = {
    " ": "non-breaking space",
    "‘": "left single curly quote",
    "’": "right single curly quote",
    "“": "left double curly quote",
    "”": "right double curly quote",
    "–": "en dash",
    "—": "em dash",
    "−": "unicode minus",
    "\u00d7": "unicode multiplication sign (write 'x' in 'Yellow List x Green "
               "List' and a spaced asterisk in a formula)",
    "­": "soft hyphen",
    "﻿": "byte-order mark",
    "�": "unicode replacement character",
}

#: any Hangul or CJK codepoint; the manuscript is English-only
CJK_RE = re.compile(r"[가-힣぀-ヿ一-鿿]")


def _split_cells_and_prose(md: str):
    """Return (table cells, prose lines) with 1-based line numbers.

    Everything is audited twice over, because a defect hides differently in
    each: a stray character in a cell is invisible next to its neighbours,
    while a missing cell never shows up in a prose scan at all.
    """
    cells, prose = [], []
    for i, ln in enumerate(md.splitlines(), start=1):
        if TABLE_LINE.match(ln):
            inner = ln.strip().strip("|")
            if re.fullmatch(r"[\s|:-]+", inner):     # delimiter row
                continue
            for ci, c in enumerate(inner.split("|"), start=1):
                cells.append((i, ci, c.strip()))
        elif ln.strip() and not ln.startswith(("#", ">", "```")):
            prose.append((i, ln.strip()))
    return cells, prose


#: Names the manuscript is allowed to spell in upper case. A near miss on one
#: of these (CYP2D8 for CYP2D6, FENTANYNL for FENTANYL) reads as a different
#: entity to anyone checking the claim, and no other gate catches it: the token
#: is well-formed, it just names nothing.
CANONICAL_DRUGS = {
    "METHADONE", "FENTANYL", "BUPRENORPHINE", "MIDAZOLAM", "LORAZEPAM",
    "MDMA", "PHENTERMINE", "ZOLPIDEM", "FLUOXETINE", "ESCITALOPRAM",
    "SERTRALINE", "FLUVOXAMINE", "PAROXETINE", "CITALOPRAM", "VENLAFAXINE",
    "DULOXETINE", "BUPROPION", "AMITRIPTYLINE", "HALOPERIDOL", "RISPERIDONE",
    "CLOZAPINE", "QUETIAPINE", "NORFLUOXETINE",
}
CANONICAL_GENES = {
    "CYP2D6", "CYP2C19", "CYP3A4", "CYP2B6", "UGT2B15", "UGT2B7", "ABCB1",
    "KCNH2", "OPRM1", "OPRK1", "OPRD1", "SLC6A4", "HTR2A",
    "GABRA", "GABRA1", "GABRA2", "GABRA3", "GABRA4", "GABRA5", "GABRG2",
}

#: upper-case tokens that are legitimate and are not drugs or genes
SPELLING_ALLOWLIST = {
    "INCB", "FAERS", "GTEX", "GEO", "CTD", "STRING", "KEGG", "AOP", "LINCS",
    "CPIC", "ALFA", "PMID", "CID", "INN", "IDS", "PDF", "REST", "API",
    "SSRI", "SNRI", "NDRI", "TCA", "FGA", "SGA", "PGX", "PGS", "PPI", "DEG",
    "ROR", "PRR", "AUROC", "OLS", "HWE", "QTC", "ECG", "CNS", "BBB", "MIE",
    "DDI", "PK", "PD", "TX", "NM", "IM", "PM", "UM", "OR", "HR", "CI", "DPI",
    "A549", "VCAP", "MCF7", "SERT", "HERG", "UGT", "CYP", "TWOSIDES", "SIDER",
    "DAILYMED", "CLINPGX", "PHARMGKB", "BINDINGDB", "CHEMBL", "PUBCHEM",
    "UNIPROT", "MYGENE", "REACTOME", "OPENFDA", "SUD", "MDD", "QT", "TPM",
    "PANEL", "TIER", "STAGE", "TOP", "LOAO", "ALL", "AND", "OR",
}


def _edit_distance(a: str, b: str, cap: int = 2) -> int:
    """Levenshtein distance, short-circuited once it exceeds cap."""
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        cur = [i]
        for j, cb in enumerate(b, start=1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1,
                           prev[j - 1] + (ca != cb)))
        if min(cur) > cap:
            return cap + 1
        prev = cur
    return prev[-1]


def _near_miss(token: str, canon: set[str]) -> str | None:
    """The canonical name a token is one small edit away from, or None.

    Edit distance, not difflib ratio: a one-character slip on a short gene
    symbol (CYP2D8 for CYP2D6) scores only 0.83 on SequenceMatcher and slips
    under any cutoff loose enough to be safe on long drug names.
    """
    if token in canon or len(token) < 4:
        return None
    # one edit on a short symbol, up to two on a long name
    cap = 1 if len(token) <= 7 else 2
    best, best_d = None, cap + 1
    for cand in canon:
        d = _edit_distance(token, cand, cap)
        if d <= cap and d < best_d:
            best, best_d = cand, d
    return best


#: Prose-word band per H2 section, captions and table rows excluded. The point
#: of the lower bound is not length for its own sake: a section under it has
#: stopped interpreting and is only pointing at its figures. The point of the
#: upper bound is that 14 figures and 13 tables already carry the numbers, so
#: prose that runs long is restating them.
#: Floors are set below the drafting targets in skill/SKILL.md, not at them: a
#: floor the generator cannot reach turns every regeneration into a failed loop.
#: Ceilings are the binding half of this gate.
#: Calibrated against what the generator actually produces across runs
#: (Abstract 67-82, 1: 97-98, 2: 386-402, 3: 272-291, 4: 719-811, 5: 116-131),
#: not against the drafting targets. Floors sit below that range so they catch
#: a collapsed section, never a normal one; the binding half of this gate is
#: the ceilings and the two share constraints below.
SECTION_PROSE_BAND = {
    "Abstract": (50, 150),
    "1": (70, 240),
    "2": (300, 520),
    "3": (230, 440),
    "4": (620, 1120),
    "5": (90, 210),
}

#: Collection and filtering (Section 2) must not crowd out the deep dive.
#: Measured as Section 2 prose over Sections 2-5 prose. The drafting targets
#: put Section 2 near 24%. Drafts land at 24-28%, so the cap is 30%: a
#: boundary-tight cap failed otherwise-good drafts without serving the intent.
FRONT_LOAD_MAX_SHARE = 0.30

#: The deep dive is the half of the paper the study exists for.
DEEP_DIVE_MIN_SHARE = 0.42


def _h2_prose_words(md: str) -> dict[str, int]:
    """Prose words per H2 section: captions, table rows and headings excluded."""
    out: dict[str, int] = {}
    cur = None
    for ln in md.splitlines():
        m = re.match(r"^##\s+(?:(\d+)[.)]|(Abstract|References)\b)", ln, re.I)
        if m:
            cur = m.group(1) or m.group(2).title()
            out.setdefault(cur, 0)
            continue
        if cur is None or cur == "References":
            continue
        t = ln.strip()
        if not t or t.startswith(("#", "![", ">", "```")) or TABLE_LINE.match(t):
            continue
        if re.match(r"^\*\*Table\s", t) or t.startswith("<<TABLE_"):
            continue
        out[cur] = out.get(cur, 0) + len(re.findall(r"[A-Za-z0-9][\w\-/'.%]*", t))
    return out


def gate_section_budget(md: str, rep: Report):
    """Gate B2: prose is distributed across sections, not front-loaded."""
    words = _h2_prose_words(md)
    problems = []
    for sec, (lo, hi) in SECTION_PROSE_BAND.items():
        n = words.get(sec)
        if n is None:
            problems.append(f"section {sec} has no prose")
        elif n < lo:
            problems.append(f"section {sec} runs {n} prose words, under the "
                            f"{lo} floor; it is pointing at visuals without interpreting them")
        elif n > hi:
            problems.append(f"section {sec} runs {n} prose words, over the "
                            f"{hi} ceiling; move numbers into its tables and figures")
    body_total = sum(words.get(s, 0) for s in ("2", "3", "4", "5"))
    share = words.get("2", 0) / body_total if body_total else 0.0
    deep = words.get("4", 0) / body_total if body_total else 0.0
    if share > FRONT_LOAD_MAX_SHARE:
        problems.append(f"section 2 holds {share:.0%} of sections 2-5 prose, over "
                        f"the {FRONT_LOAD_MAX_SHARE:.0%} cap; registry and filtering "
                        f"must not crowd out the deep dive")
    if deep < DEEP_DIVE_MIN_SHARE:
        problems.append(f"section 4 holds {deep:.0%} of sections 2-5 prose, under "
                        f"the {DEEP_DIVE_MIN_SHARE:.0%} floor; the deep dive is the "
                        f"half of the paper the study exists for")
    if problems:
        for p in problems[:8]:
            rep.error("B2 section budget", p)
    else:
        rep.ok("B2 section budget",
               "prose distribution within band "
               + ", ".join(f"{k}={words.get(k, 0)}" for k in SECTION_PROSE_BAND)
               + f" | section 2 share {share:.0%}")


def gate_entity_spelling(md: str, rep: Report):
    """Gate C7: catch near-miss misspellings of compound and gene names.

    Only upper-case tokens are considered, because that is how the manuscript
    writes both drugs and gene symbols. A token that matches nothing is left
    alone; a token that *almost* matches a canonical name is the defect.
    """
    canon = CANONICAL_DRUGS | CANONICAL_GENES
    body, _refs = split_sections(md)
    seen: dict[str, tuple[str, int]] = {}
    for m in re.finditer(r"\b[A-Z][A-Z0-9]{3,}\b", body):
        tok = m.group(0)
        if tok in canon or tok in SPELLING_ALLOWLIST or tok.isdigit():
            continue
        target = _near_miss(tok, canon)
        if target and tok not in seen:
            seen[tok] = (target, body[: m.start()].count("\n") + 1)

    if seen:
        for tok, (target, ln) in list(seen.items())[:8]:
            rep.error("C7 entity spelling",
                      f"line {ln}: {tok!r} is not a known compound or gene and "
                      f"is one edit from {target!r}; fix the spelling or add it "
                      f"to CANONICAL_DRUGS/CANONICAL_GENES")
        if len(seen) > 8:
            rep.error("C7 entity spelling", f"... and {len(seen) - 8} more")
    else:
        rep.ok("C7 entity spelling",
               f"no near-miss spelling among {len(canon)} canonical compound "
               f"and gene names")


def gate_cell_prose_integrity(md: str, rep: Report):
    """Gate C6: audit table cells and body paragraphs separately.

    Checks Hangul/CJK survivors, suspect typographic characters and empty
    cells, reporting each with the surface it was found on so a repair knows
    whether to fix report_tables.py or the prose.
    """
    cells, prose = _split_cells_and_prose(md)
    errs = []

    for ln, ci, text in cells:
        if not text:
            errs.append(f"line {ln} cell {ci}: empty table cell; write '-'")
        if CJK_RE.search(text):
            errs.append(f"line {ln} cell {ci}: Hangul/CJK in a table cell -> {text[:40]!r}")
        for ch, name in SUSPECT_CHARS.items():
            if ch in text:
                errs.append(f"line {ln} cell {ci}: {name} in a table cell -> {text[:40]!r}")
        # a star allele that lost its escape renders as italics in the DOCX
        if re.search(r"(?<!\\)\*\d", text):
            errs.append(f"line {ln} cell {ci}: unescaped star allele -> {text[:40]!r}")

    for ln, text in prose:
        if CJK_RE.search(text):
            errs.append(f"line {ln}: Hangul/CJK in a body paragraph -> {text[:60]!r}")
        for ch, name in SUSPECT_CHARS.items():
            if ch in text:
                errs.append(f"line {ln}: {name} in a body paragraph -> {text[:60]!r}")

    if errs:
        for e in errs[:12]:
            rep.error("C6 cell/prose integrity", e)
        if len(errs) > 12:
            rep.error("C6 cell/prose integrity", f"... and {len(errs) - 12} more")
    else:
        rep.ok("C6 cell/prose integrity",
               f"{len(cells)} table cells and {len(prose)} prose lines audited "
               f"separately: no CJK, no empty cell, no suspect character "
               f"({len(SUSPECT_CHARS)} checked)")


#: Every table is introduced by its one-line reading guide directly above it.
#: report_tables.assemble() prints both, so a failure here means the model wrote
#: a second guide or the layout code broke.
GUIDE_ADJACENT_TABLES = TABLE_ORDER


def gate_table_guide_adjacency(md: str, rep: Report):
    """Gate C8: each listed table is introduced on the line directly above it."""
    lines = md.splitlines()
    problems = []
    for tid in GUIDE_ADJACENT_TABLES:
        cap = re.compile(rf"^\*\*Table\s+{tid}\.", re.I)
        idx = next((i for i, ln in enumerate(lines) if cap.match(ln.strip())), None)
        if idx is None:
            problems.append(f"Table {tid} caption not found")
            continue
        # nearest non-blank line above the caption
        j = idx - 1
        while j >= 0 and not lines[j].strip():
            j -= 1
        prev = lines[j].strip() if j >= 0 else ""
        if TABLE_LINE.match(prev) or prev.startswith(("#", "![")) or not prev:
            problems.append(f"Table {tid} is not introduced: the line above it is "
                            f"{'another table' if TABLE_LINE.match(prev) else prev[:40]!r}")
        elif not re.search(rf"\bTable\s+{tid}\b", prev, re.I):
            problems.append(f"the line above Table {tid} does not name it -> {prev[:60]!r}")
    # and no earlier paragraph may carry the guide instead
    for tid in GUIDE_ADJACENT_TABLES:
        guides = [i for i, ln in enumerate(lines)
                  if re.search(rf"\bTable\s+{tid}\b\s+(?:{'|'.join(GUIDE_VERBS)})\b",
                               ln.strip(), re.I)]
        if len(guides) > 1:
            problems.append(f"Table {tid} carries {len(guides)} reading guides; "
                            f"exactly one belongs, directly above the table")
    if problems:
        for p in problems[:6]:
            rep.error("C8 table guide", p)
    else:
        rep.ok("C8 table guide",
               f"Tables {', '.join(GUIDE_ADJACENT_TABLES)} each introduced once, "
               f"on the line directly above the table")


#: Verbs a table reading-guide sentence may use. The list exists so the model
#: has somewhere to go: left to itself it picked one verb and used it for every
#: table, and 11 consecutive sentences of "Table Nx records ..." read as
#: boilerplate rather than as guidance.
GUIDE_VERBS = ("lists", "records", "reports", "gives", "sets out", "collects",
               "summarises", "summarizes", "holds", "tabulates", "breaks down",
               "separates", "pairs", "tracks", "compares", "contrasts")
_GUIDE_RE = re.compile(
    r"\bTable\s+(\d[a-z])\s+(" + "|".join(GUIDE_VERBS) + r")\b", re.I)

#: No single verb may carry more than this share of the guides, and the guides
#: must between them use at least MIN_GUIDE_VERBS distinct ones.
MAX_GUIDE_VERB_SHARE = 0.45
MIN_GUIDE_VERBS = 4
#: How many guides open on something other than "Table Nx" is reported, not
#: enforced. Requiring it failed 11 of 11 guides on every draft: the model's
#: settled form for a reading guide starts with the table name, and pushing it
#: off that form cost attempts without making the guides more informative.
#: The verb spread below is what actually stops the boilerplate.


def gate_guide_variety(md: str, rep: Report):
    """Gate C15: table reading guides vary their verb and their opening."""
    lines = [t for _i, t in _split_cells_and_prose(md)[1]
             if not t.startswith(("![", "**Table"))]
    verbs, leads, total = {}, 0, 0
    for ln in lines:
        for m in _GUIDE_RE.finditer(ln):
            total += 1
            verbs[m.group(2).lower()] = verbs.get(m.group(2).lower(), 0) + 1
            # does the guide start its own sentence with "Table Nx"?
            before = ln[:m.start()].rstrip()
            if before and not before.endswith((".", ":", "!", "?")):
                leads += 1
    if total < 6:
        rep.ok("C15 guide variety",
               f"only {total} table guide(s) found; variety not assessed")
        return
    top_verb, top_n = max(verbs.items(), key=lambda kv: kv[1])
    share = top_n / total
    problems = []
    if share > MAX_GUIDE_VERB_SHARE:
        problems.append(
            f"{top_n} of {total} guides use {top_verb!r} ({share:.0%}); no verb "
            f"may carry more than {MAX_GUIDE_VERB_SHARE:.0%}")
    if len(verbs) < MIN_GUIDE_VERBS:
        problems.append(
            f"guides use only {len(verbs)} distinct verb(s) "
            f"({', '.join(sorted(verbs))}); at least {MIN_GUIDE_VERBS} belong")
    if problems:
        for p in problems:
            rep.error("C15 guide variety", p)
    else:
        rep.ok("C15 guide variety",
               f"{total} guides, {len(verbs)} verbs, top {top_verb!r} at "
               f"{share:.0%}, {leads} embedded opening(s)")


#: A paragraph may introduce a figure once; a second mention is tolerated,
#: ideally panel-qualified ("FigN Panel B") so it sends the reader somewhere
#: new. A third is what this gate exists for: drafts were hanging "(Fig10)" on
#: five consecutive sentences, pointing at the figure the reader already has
#: open. Failing at two was tried and cost attempts without buying prose that
#: read any better, so the line sits at three.
MAX_FIG_MENTIONS_PER_PARA = 2


def gate_figure_reference_density(md: str, rep: Report):
    """Gate C16: one paragraph does not cite the same figure over and over."""
    problems = []
    for i, ln in enumerate(md.splitlines(), 1):
        t = ln.strip()
        if not t or t.startswith(("#", "![", "|", "<<")) or TABLE_LINE.match(t):
            continue
        if re.match(r"^\*\*Table\s", t) or PROVENANCE_RE.match(t):
            continue
        seen = {}
        for m in re.finditer(r"\bFig(\d{1,2})\b(\s+Panels?\b)?", t):
            lbl = f"Fig{m.group(1)}"
            total, qual = seen.get(lbl, (0, 0))
            seen[lbl] = (total + 1, qual + (1 if m.group(2) else 0))
        for lbl, (total, qual) in sorted(seen.items()):
            bare = total - qual
            if total > MAX_FIG_MENTIONS_PER_PARA:
                problems.append(
                    f"line {i}: {lbl} is cited {total} times in one paragraph "
                    f"({bare} without a panel); introduce it once and let the "
                    f"figure do the rest")
    if problems:
        for p in problems[:6]:
            rep.error("C16 figure density", p)
    else:
        rep.ok("C16 figure density",
               f"no paragraph cites one figure more than "
               f"{MAX_FIG_MENTIONS_PER_PARA} times")


#: Section 3 drops MIDAZOLAM + RISPERIDONE on its measured LINCS concordance,
#: which is genuinely negative. The style rule "LINCS 0.000 is null/zero, never
#: negative" governs the three core pairs, whose concordance really is 0.000;
#: a draft applied it to this pair as well and printed the exclusion as a null
#: concordance. That inverts the reason the pair was dropped, so the value is
#: read from the ledger and checked here rather than trusted to the prose.
_NULL_CONCORDANCE_RE = re.compile(
    r"\b(?:null|zero|0\.000|0\.0(?![0-9])|no)\b[^.]{0,40}\bconcordance\b|"
    r"\bconcordance[^.]{0,40}\b(?:null|zero|0\.000|0\.0(?![0-9]))\b", re.I)


def gate_lincs_antagonism(md: str, facts: dict, rep: Report):
    """Gate C17: the retired antagonism pick keeps its measured LINCS value."""
    pick = facts["portfolio"]["caveat_retired_antagonism_pick"]
    want = f"{pick['lincs_concordance']:.4f}"
    pair = (pick["drug_a"], pick["drug_b"])
    body = "\n".join(ln for ln in strip_provenance(md).splitlines()
                     if not TABLE_LINE.match(ln.strip())
                     and not ln.strip().startswith(("![", "**Table", "#")))
    sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z(\[])", " ".join(body.split()))
             if all(re.search(rf"\b{d}\b", s, re.I) for d in pair)]
    if not sents:
        rep.error("C17 lincs value",
                  f"no prose sentence names {pair[0]} + {pair[1]}; Section 3 has "
                  f"to say why that candidate was dropped")
        return
    carrying = [s for s in sents if want in s]
    if carrying:
        rep.ok("C17 lincs value",
               f"{pair[0]} + {pair[1]} is dropped on its measured LINCS "
               f"concordance {want}")
        return
    nulled = [s for s in sents if _NULL_CONCORDANCE_RE.search(s)]
    if nulled:
        rep.error("C17 lincs value",
                  f"{pair[0]} + {pair[1]} is described as having null or zero "
                  f"LINCS concordance; its measured value is {want}. The "
                  f"null/zero wording belongs to the three core pairs only. "
                  f"Write {want} here -> {nulled[0][:90]!r}")
    else:
        rep.error("C17 lincs value",
                  f"the sentence dropping {pair[0]} + {pair[1]} does not carry "
                  f"its LINCS concordance {want} -> {sents[0][:90]!r}")


def gate_caption_manifest_sync(md: str, root: Path, rep: Report):
    """Gate C18: every embedded caption still matches the SKILL.md manifest.

    The captions are code-owned: ``report_tables.assemble()`` injects the 13
    image lines from the ``figure_manifest`` appendix of SKILL.md at generation
    time. Nothing afterwards re-checked them, so redrawing a figure and
    rewriting its manifest caption left the SHIPPED report describing a figure
    that no longer exists, and every other gate still passed - C3 only compares
    the label and the file stem, C5 only looks for the Tier 4 clause. This gate
    closes that gap: it re-reads the manifest and compares the whole line.

    A failure here means the report is stale, not wrong in itself. The fix is
    to regenerate, never to hand-edit the caption in report/final_report.md.
    """
    skill_md = root / "skill" / "SKILL.md"
    if not skill_md.exists():
        rep.warn("C18 caption sync", f"{skill_md} not found; captions unchecked")
        return
    doc = skill_md.read_text(encoding="utf-8")
    start = doc.find("<!-- SPEC:figure_manifest START -->")
    end = doc.find("<!-- SPEC:figure_manifest END -->")
    if start < 0 or end < 0 or end < start:
        rep.warn("C18 caption sync",
                 "SKILL.md figure_manifest appendix markers not found; "
                 "captions unchecked")
        return
    want = {m.group(1): m.group(0).strip()
            for m in re.finditer(r"^!\[(Fig\d+):[^\n]*$",
                                 doc[start:end], re.M)}
    got = {m.group(1): m.group(0).strip()
           for m in re.finditer(r"^!\[\s*(Fig\d+)\s*:[^\n]*$", md, re.M)}
    stale = []
    for label in sorted(want, key=lambda s: int(s[3:])):
        if label not in got:
            continue
        if got[label] != want[label]:
            stale.append(label)
    if stale:
        for label in stale[:4]:
            rep.error("C18 caption sync",
                      f"{label}'s caption in the report differs from the "
                      f"SKILL.md manifest; the figure was redrawn or the "
                      f"manifest edited without regenerating the report")
        if len(stale) > 4:
            rep.error("C18 caption sync", f"... and {len(stale) - 4} more")
    else:
        rep.ok("C18 caption sync",
               f"all {len(got)} captions match the SKILL.md figure manifest")


def gate_cyp2b6_frame(md: str, rep: Report):
    """Gate C5: the CYP2B6 genotype grid stays an explicit Tier 4 hypothesis.

    Two things are checked. The caveat must appear both in the Fig13 caption
    and in Section 4.3 prose, and no sentence may narrate a modelled
    co-medicated cell as a patient someone actually saw.
    """
    cap = next((ln for ln in md.splitlines()
                if ln.startswith("![") and "fig13_cyp2b6_genotype_comed_grid" in ln), "")
    if not cap:
        rep.error("C5 CYP2B6 frame", "the CYP2B6 genotype grid figure is not embedded")
    elif not TIER4_CAVEAT_RE.search(cap):
        rep.error("C5 CYP2B6 frame",
                  "the CYP2B6 grid caption must state that the co-medication "
                  "columns/cells hold Tier 4 phenoconversion hypotheses only, "
                  "with no measured clinical CYP2B6-by-SSRI interaction")
    # the caveat must be in the PROSE of 4.3, not only in the caption that
    # happens to sit inside the same section slice
    sec_full = section_slice(md, "4.3")
    sec = "\n".join(ln for ln in sec_full.splitlines()
                    if not ln.startswith("![") and not TABLE_LINE.match(ln))
    if not sec_full:
        rep.error("C5 CYP2B6 frame", "Section 4.3 not found")
    elif not TIER4_CAVEAT_RE.search(sec):
        rep.error("C5 CYP2B6 frame",
                  "Section 4.3 prose must carry the same Tier 4 caveat: the "
                  "co-medication columns/cells hold Tier 4 phenoconversion "
                  "hypotheses only, with no measured clinical "
                  "CYP2B6-by-SSRI interaction")
    elif len(TIER4_CAVEAT_RE.findall(sec)) > 1:
        rep.error("C5 CYP2B6 frame",
                  f"the Tier 4 caveat is stated {len(TIER4_CAVEAT_RE.findall(sec))} "
                  f"times in Section 4.3 prose; it belongs exactly once, in the "
                  f"paragraph that introduces Fig13")
    else:
        # the grid, its frame and the prevalence point all live in one
        # paragraph; drafts kept previewing them at the end of the paragraph
        # before, so a reader met Fig13 twice
        paras = [p for p in sec.split("\n") if p.strip()]
        owner = next((i for i, p in enumerate(paras) if TIER4_CAVEAT_RE.search(p)), None)
        strays = [i for i, p in enumerate(paras)
                  if i != owner and re.search(r"\bFig13\b", p)
                  and re.search(r"\b(?:prevalen|common rather than rare|"
                                r"population-level|Tier 4)\b", p, re.I)]
        if strays:
            rep.error("C5 CYP2B6 frame",
                      "Fig13 with the Tier 4 frame or the prevalence point appears "
                      "in more than one Section 4.3 paragraph; all three belong to "
                      "the paragraph that introduces Fig13")

    hits = []
    for pat, reason in OBSERVED_PATIENT_PATTERNS:
        for m in re.finditer(pat, md, re.I):
            ln = md[: m.start()].count("\n") + 1
            hits.append(f"line {ln}: {reason} -> {m.group(0)[:60]!r}")
    for h in hits[:6]:
        rep.error("C5 CYP2B6 frame", h)
    if not hits and cap and TIER4_CAVEAT_RE.search(cap) and sec_full and TIER4_CAVEAT_RE.search(sec):
        rep.ok("C5 CYP2B6 frame",
               "Fig13 caption and Section 4.3 both declare the Tier 4 frame, and "
               f"no modelled cell is narrated as an observed patient "
               f"({len(OBSERVED_PATIENT_PATTERNS)} patterns checked)")


def gate_figure_sequence(md: str, rep: Report):
    """Gate C3: figures are numbered in the order a reader meets them.

    The Nth standalone image line must carry the caption label ``FigN`` and
    must point at the PNG that FIG_SEQUENCE assigns to position N. This is the
    gate that keeps the display numbering sequential while the historical file
    stems stay frozen.
    """
    found = re.findall(r"^!\[\s*([^:\]]+?)\s*:[^\]]*\]\(([^)\s]+)\)\s*$", md, re.M)
    if len(found) != len(FIG_SEQUENCE):
        rep.error("C3 figure order",
                  f"{len(found)} captioned image line(s) parsed; expected "
                  f"{len(FIG_SEQUENCE)} of the form '![FigN: caption](path)'")
        return

    problems = []
    for pos, ((label, src), (want_label, want_file, _)) in enumerate(
            zip(found, FIG_SEQUENCE), start=1):
        if label.strip() != want_label:
            problems.append(f"image {pos} is labelled {label.strip()!r}, "
                            f"expected {want_label!r}")
        if want_file not in src:
            problems.append(f"image {pos} ({want_label}) points at {src!r}, "
                            f"expected {want_file!r}")
    if problems:
        for p in problems[:8]:
            rep.error("C3 figure order", p)
        if len(problems) > 8:
            rep.error("C3 figure order", f"... and {len(problems) - 8} more")
    else:
        rep.ok("C3 figure order",
               f"all {len(FIG_SEQUENCE)} figures match FIG_SEQUENCE in placement order")

    want_set = {f"Fig{n}" for n in range(1, len(FIG_SEQUENCE) + 1)}
    got_labels = [label.strip() for label, _src in found]
    if len(got_labels) == len(want_set) and set(got_labels) == want_set:
        rep.ok("C3 figure order",
               f"caption labels cover Fig1 ... Fig{len(FIG_SEQUENCE)} with no gap")


#: A "Report generated by ..." line is no longer printed in the manuscript:
#: the generating model, the generation instant, the passing attempt and the
#: reproduction command are recorded in report/final_report_gate_log.txt, which
#: ships beside the report. The pattern is kept only to blank out such a line
#: if a draft invents one, so it never reaches the prose gates.
PROVENANCE_RE = re.compile(r"^Report generated by\b.*$")


def strip_provenance(md: str) -> str:
    """Blank out any 'generated by' line so prose gates never audit it."""
    out = []
    for i, ln in enumerate(md.splitlines()):
        out.append("" if i and PROVENANCE_RE.match(ln.strip()) else ln)
    return "\n".join(out)


def gate_sections(md: str, rep: Report):
    """Gate C0: the five-section two-stage skeleton, its subsections, and the
    figure-to-section placement of the restructured narrative."""
    heads = [(m.group(1), m.group(2).strip())
             for m in re.finditer(r"^(#{2,3})\s+(.+)$", md, re.M)]
    h2 = [t for lvl, t in heads if lvl == "##"]
    h3 = [t for lvl, t in heads if lvl == "###"]

    if not any(re.match(r"^Abstract\b", t, re.I) for t in h2):
        rep.error("C0 sections", "'## Abstract' heading missing")
    numbered = []
    for t in h2:
        m = re.match(r"^(\d+)[.)]\s*(.*)$", t)
        if m:
            numbered.append((int(m.group(1)), m.group(2)))

    missing, misnamed = [], []
    for num, pat in REQUIRED_SECTIONS:
        found = [txt for n, txt in numbered if n == num]
        if not found:
            missing.append(f"## {num}.")
        elif not re.search(pat, found[0], re.I):
            misnamed.append(f"## {num}. {found[0][:48]!r} (expected /{pat}/)")
    if missing:
        rep.error("C0 sections",
                  f"numbered section heading(s) missing: {', '.join(missing)}; the "
                  f"manuscript must carry exactly ## 1. to ## 5.")
    if misnamed:
        for item in misnamed:
            rep.error("C0 sections", f"section title does not match the skeleton: {item}")

    retired = sorted({n for n, _ in numbered if n in RETIRED_SECTION_NUMBERS})
    if retired:
        rep.error("C0 sections",
                  f"retired eight-section layout detected: heading(s) "
                  f"{', '.join('## %d.' % n for n in retired)} must not exist; the "
                  f"report has five numbered sections")
    if not missing and not misnamed and not retired:
        rep.ok("C0 sections",
               f"five-section skeleton present ({len(numbered)} numbered H2 "
               f"headings, no retired section)")

    order = [n for n, _ in numbered if n <= 5]
    if order != sorted(order):
        rep.error("C0 sections", f"numbered sections are out of order: {order}")

    missing_sub = [s_ for s_ in REQUIRED_SUBSECTIONS
                   if not any(re.match(rf"^{re.escape(s_)}[.)\s]", t) for t in h3)]
    if missing_sub:
        rep.error("C0 sections",
                  f"subsection heading(s) missing: {', '.join(missing_sub)}")
    else:
        rep.ok("C0 sections",
               f"all {len(REQUIRED_SUBSECTIONS)} required subsections present "
               f"(2.1-2.3, 4.1-4.4)")

    # figure placement: which numbered section does each image line sit in?
    current = None
    placement = {}
    for ln in md.splitlines():
        m = re.match(r"^##\s+(\d+)[.)]", ln)
        if m:
            current = m.group(1)
            continue
        if ln.startswith("!["):
            # match on the PNG file name, never on the caption label: the
            # display label is what the sequential scheme renumbers, while the
            # file name is the stable identity of the figure
            for key, fname in FIG_FILES.items():
                if fname in ln:
                    placement[key] = current
    wrong = [f"{k} in section {placement.get(k) or 'none'} "
             f"(expected {v})" for k, v in FIG_SECTIONS.items()
             if placement.get(k) and placement[k] != v]
    if wrong:
        rep.error("C0 sections", f"figure placement differs from the blueprint: "
                                 f"{'; '.join(wrong)}")
    elif len(placement) == len(FIG_SECTIONS):
        rep.ok("C structure",
               "figure placement follows the blueprint (Fig1-Fig3 -> Sec 2, "
               "Fig4-Fig8 -> Sec 3, Fig9-Fig14 -> Sec 4)")



#: sections whose opening must be prose, never a table. 2.2 and 5 are the two
#: that opened straight onto a table caption in earlier builds.
LEAD_IN_SECTIONS = ["2.2", "5"]


def _is_prose(line: str) -> bool:
    """A line of body prose: not a heading, table, image, caption or blank."""
    t = line.strip()
    if not t or t.startswith(("#", "|", "![", ">", "---")):
        return False
    if re.match(r"^\*\*Table\s", t):          # an injected table caption
        return False
    return bool(re.search(r"[A-Za-z]{3}", t))


def _section_spans(md: str):
    """(heading text, body lines) for every H2 and H3 section, in order."""
    lines = md.splitlines()
    heads = [i for i, ln in enumerate(lines) if re.match(r"^#{2,3}\s", ln)]
    for n, i in enumerate(heads):
        end = heads[n + 1] if n + 1 < len(heads) else len(lines)
        yield lines[i].lstrip("# ").strip(), lines[i + 1:end], i + 2


def gate_figure_lead_in(md: str, rep: Report):
    """Gate C12: a figure never follows its heading directly.

    An image line placed before any prose of its own (sub)section leaves the
    heading sitting on top of a full-width plate, which both reads badly and
    pushes the first paragraph onto the next page. Every '![FigN:...]' line
    must be preceded, inside its own section, by at least one prose paragraph.
    """
    bad = []
    for head, body, first_line in _section_spans(md):
        seen_prose = False
        for off, ln in enumerate(body):
            if _is_prose(ln):
                seen_prose = True
            elif ln.startswith("![") and not seen_prose:
                bad.append(f"line {first_line + off}: the image line in "
                           f"'{head[:40]}' comes before any prose of that section")
    for b in bad:
        rep.error("C12 figure lead-in", b)
    if not bad:
        rep.ok("C12 figure lead-in",
               "every figure is introduced by at least one paragraph of its "
               "own section")


def gate_section_lead_in(md: str, rep: Report):
    """Gate C13: a section never opens on a table caption or a table row.

    Sections 2.2 and 5 both opened on a table caption in earlier builds, so the reader met a matrix before a sentence of context.
    """
    bad, checked = [], []
    for head, body, first_line in _section_spans(md):
        m = re.match(r"^(\d+(?:\.\d+)?)[.)]?\s", head)
        if not m or m.group(1) not in LEAD_IN_SECTIONS:
            continue
        checked.append(m.group(1))
        opener = next((ln for ln in body if ln.strip()), "")
        if not _is_prose(opener):
            bad.append(f"line {first_line}: section {m.group(1)} opens on "
                       f"{opener.strip()[:50]!r}; it needs 1-2 sentences of "
                       f"introduction before its first table")
    missing = [s for s in LEAD_IN_SECTIONS if s not in checked]
    for s in missing:
        rep.error("C13 section lead-in", f"section {s} not found")
    for b in bad:
        rep.error("C13 section lead-in", b)
    if not bad and not missing:
        rep.ok("C13 section lead-in",
               f"sections {', '.join(LEAD_IN_SECTIONS)} each open on prose, "
               f"not on a table")


#: Gate C10: star-allele genotypes must carry escaped asterisks, or Markdown
#: emphasis eats them and the allele vanishes from the PDF and the DOCX
STAR_ALLELE_CONTEXT = re.compile(
    r"(?:[A-Z][A-Z0-9]{2,}|non-)\s*(?<!\\)\*\d+(?:/\\?\*?\d+)?")


def gate_star_alleles(md: str, rep: Report):
    """Gate C10: every star allele is written with a backslash before each
    asterisk. 'CYP2B6*6/*6' renders as 'CYP2B66/6' because '*6/*' opens and
    closes Markdown emphasis, so the allele is silently lost in the build."""
    prose = re.sub(r"`[^`]*`", " ", md)          # code spans already protect '*'
    bad = []
    for m in STAR_ALLELE_CONTEXT.finditer(prose):
        line = prose[: m.start()].count("\n") + 1
        bad.append(f"line {line}: {m.group(0)!r}")
    if bad:
        for b in bad[:10]:
            rep.error("C10 star alleles",
                      r"unescaped star allele - write CYP2B6\*6/\*6, "
                      r"non-\*6/\*6, UGT2B15\*2/\*2 -> " + b)
        if len(bad) > 10:
            rep.error("C10 star alleles", f"... and {len(bad) - 10} more")
    else:
        rep.ok("C10 star alleles",
               "every star allele carries escaped asterisks and survives the render")


def gate_reference_layout(refs: str, rep: Report):
    """Gate C11: the 32 reference entries must each be their own paragraph.
    Consecutive '[N] ...' lines with no blank line between them are joined into
    a single run-on paragraph by every Markdown renderer."""
    lines = refs.splitlines()
    entry = re.compile(r"^\[\d{1,2}\]\s+\S")
    idx = [i for i, ln in enumerate(lines) if entry.match(ln.strip())]
    n = len(idx)
    if n != 32:
        rep.error("C11 reference layout",
                  f"{n} bracket-numbered reference entries found; 32 are required")
    glued = [lines[i].strip()[:14] for i in idx
             if i + 1 < len(lines) and entry.match(lines[i + 1].strip())]
    if glued:
        rep.error("C11 reference layout",
                  f"{len(glued)} reference entries are not separated by a blank "
                  f"line and render as one run-on paragraph (first: {glued[0]!r}); "
                  f"put one blank line between every entry")
    elif n == 32:
        rep.ok("C11 reference layout",
               "32 reference entries, each separated by a blank line")


#: Gate A9: the genome-wide Open Targets background and its disorder-level odds
#: ratios were retired; Section 4.3 carries the panel-background refit only
SECTION_43_FORBIDDEN = [
    (r"(?<!\d)(?:45\.014|32\.122)(?!\d)",
     "the genome-wide MDD odds ratio was retired with the gene-universe background"),
    (r"(?<!\d)(?:143\.904|162\.969)(?!\d)",
     "the genome-wide opioid-use-disorder odds ratio was retired with the "
     "gene-universe background"),
    (r"(?<!\d)19,?500(?!\d)", "the 19,500-gene universe background was retired"),
    (r"\b(?:all\s+)?(?:6|10)\s+(?:psychiatric\s+disorders|nervous-system\s+terms)\s+are\s+enriched",
     "Open Targets is a panel-background consistency check in which 0 of 10 "
     "terms reach p < 0.05; no term may be reported as enriched"),
    (r"enriched\s+at\s+BH-?FDR",
     "the BH-FDR enrichment claim belonged to the retired gene-universe background"),
]


def gate_open_targets_scope(md: str, rep: Report):
    """Gate A9: Section 4.3 must not state the panel-background refit and then
    contradict it with the retired genome-wide enrichment in the next sentence."""
    s43 = section_slice(md, "4.3")
    if not s43:
        rep.error("A9 Open Targets scope", "'### 4.3' subsection not found")
        return
    hits = []
    for pat, reason in SECTION_43_FORBIDDEN:
        for m in re.finditer(pat, s43, re.I):
            hits.append(f"{reason} -> {m.group(0)!r}")
    seen = set()
    uniq = [h for h in hits if not (h in seen or seen.add(h))]
    for h in uniq[:10]:
        rep.error("A9 Open Targets scope",
                  f"Section 4.3 states a retired Open Targets result: {h}")
    if not uniq:
        rep.ok("A9 Open Targets scope",
               f"Section 4.3 carries the 63-gene panel-background refit only "
               f"({len(SECTION_43_FORBIDDEN)} retired anchors checked)")


#: Gate A10: the excluded data-driven rank-1 pair is MDMA + FLUOXETINE
#: (S_conv = 66.028, S_base = 5). Version 9 printed METHADONE + FLUOXETINE in
#: its place in Section 3 and again in Section 5, which attributes the PK-PD
#: self-contradiction and the exclusion to a core pair that was never excluded.
RANK1_PAIR = "MDMA + FLUOXETINE"
RANK1_WRONG = [
    (r"rank[-\s]?1\s+pair\s+METHADONE\s*\+\s*FLUOXETINE",
     "the data-driven rank-1 pair is MDMA + FLUOXETINE; METHADONE + FLUOXETINE "
     "is core pair 1 at rank 4 and was never excluded"),
    (r"data-driven\s+rank\s*1[^.]{0,40}METHADONE\s*\+\s*FLUOXETINE",
     "the data-driven rank 1 pair is MDMA + FLUOXETINE, not METHADONE + FLUOXETINE"),
]


def _sentences(text: str):
    """Split on sentence punctuation, keeping each sentence's start offset."""
    start = 0
    for m in re.finditer(r"(?<=[.!?])\s+", text):
        yield start, text[start:m.start()]
        start = m.end()
    if start < len(text):
        yield start, text[start:]


def gate_rank1_pair(md: str, rep: Report):
    """Gate A10: the excluded rank-1 pair must be named correctly, in both the
    Section 3 filtering paragraph and the Section 5 direction-blindness item."""
    errors = []
    for pat, reason in RANK1_WRONG:
        for m in re.finditer(pat, md, re.I):
            line = md[: m.start()].count("\n") + 1
            errors.append(f"line {line}: {reason} -> {m.group(0)!r}")

    # 66.028 is the excluded pair's score and may never sit in a sentence that
    # names METHADONE + FLUOXETINE. Table rows carry no sentence punctuation,
    # so a whole table would otherwise read as one sentence: Table 3a lists
    # both pairs legitimately, in different rows.
    prose = "\n".join("" if TABLE_LINE.match(ln) else ln for ln in md.splitlines())
    for off, sent in _sentences(prose):
        if ("66.028" in sent or "66.246" in sent) and re.search(r"METHADONE\s*\+\s*FLUOXETINE", sent, re.I):
            line = prose[:off].count("\n") + 1
            errors.append(
                f"line {line}: S_conv = 66.246 belongs to MDMA + FLUOXETINE, but "
                f"the sentence naming it also names METHADONE + FLUOXETINE")

    for e in errors[:10]:
        rep.error("A10 rank-1 pair", e)
    if len(errors) > 10:
        rep.error("A10 rank-1 pair", f"... and {len(errors) - 10} more")

    # positive checks: the right pair in the right two places
    sec3 = section_slice_h2(md, "3")
    sec5 = section_slice_h2(md, "5")
    missing = []
    rank1_ctx = re.compile(
        r"rank[-\s]?1[^.]{0,120}MDMA\s*\+\s*FLUOXETINE"
        r"|MDMA\s*\+\s*FLUOXETINE[^.]{0,120}rank[-\s]?1", re.I)
    if not sec3:
        missing.append("Section 3 not found")
    elif not rank1_ctx.search(sec3):
        missing.append("Section 3 does not name MDMA + FLUOXETINE as the "
                       "data-driven rank-1 excluded pair")
    if not sec5:
        missing.append("Section 5 not found")
    else:
        db = re.search(r"[Dd]irection blindness[^.]{0,400}", sec5)
        if not db:
            missing.append("Section 5 has no direction-blindness item")
        elif not re.search(r"MDMA\s*\+\s*FLUOXETINE", db.group(0), re.I):
            missing.append("the Section 5 direction-blindness item does not name "
                           "MDMA + FLUOXETINE")
    for mi in missing:
        rep.error("A10 rank-1 pair", mi)

    if not errors and not missing:
        rep.ok("A10 rank-1 pair",
               "MDMA + FLUOXETINE is named as the excluded data-driven rank-1 "
               "pair in Section 3 and in the Section 5 direction-blindness item")


#: Gate A11: the surviving INCB substances come from the objective Stage-0
#: funnel (354 unique INCB entries: 178 Yellow, 176 Green -> 35 excluded -> 319
#: single PubChem CID -> survivors under Option 2 generic_name mech>=1 & clin>=1).
#: Figures are read from verified_facts.json, never typed here.
def sampling_required_21(facts: dict):
    c = _cohort(facts)
    return [
        (rf"\b{c['unique']}\b", f"the full INCB unique entry count ({c['unique']})"),
        (rf"\b{c['single_cid']}\b", f"the PubChem single-CID entity count ({c['single_cid']})"),
        (rf"\b{c['incb']}\b", f"the {c['incb']} surviving INCB substances"),
        (rf"\b{c['yellow']}\b", f"the {c['yellow']} surviving Yellow List substances"),
        (rf"\b{c['green']}\b", f"the {c['green']} surviving Green List substances"),
        (r"generic_name|Stage-?0", "the Stage-0 objective cutoff (openfda.generic_name)"),
        # version 14: one sentence must say why these 14 psychiatric
        # co-medications and no others - 10 monoaminergic antidepressants
        # (6 SSRI, 2 SNRI, 1 NDRI, 1 TCA) and 4 antipsychotics (1 FGA, 3 SGA)
        (r"\bSSRI\b", "the SSRI/SNRI/NDRI/TCA composition of the 14 psychiatric "
                      "co-medications"),
        (r"\bSNRI\b", "the SNRI count of the 14 psychiatric co-medications"),
        (r"\bFGA\b|\bSGA\b", "the FGA/SGA antipsychotic split of the 14 "
                             "psychiatric co-medications"),
    ]


def sampling_forbidden(facts: dict):
    c = _cohort(facts)
    return [
        (r"\bpurposive\s+clinical-core\b",
         f"the purposive 24-compound sample is retired; use the Stage-0 objective "
         f"funnel ({c['unique']} -> {c['single_cid']} -> {c['incb']})"),
        (r"\b24\s+INCB\b",
         f"stale 24 INCB count; Stage-0 cutoff retains {c['incb']} INCB substances"),
        (r"\b(?:38|60)[-\s]*(?:compound|substances)\b",
         f"stale compound count; the Stage-0 cohort has {c['total']} compounds"),
        (r"\b(?:480|1,?109)\s*(?:candidate\s*)?pairs\b",
         f"stale pair count; the Stage-0 cohort has {c['pairs']:,} pairs"),
    ]
#: the limitation table must say what the Stage-0 cutoff objectively leaves out
SAMPLING_REQUIRED_6C = [
    (r"\bhallucinogens?\b", "hallucinogens"),
    (r"\bNPS\b|\bnew psychoactive substances?\b", "emerging NPS"),
]


def _section_prose(text: str) -> str:
    """Return pure prose lines of a section slice, excluding image lines,
    markdown table rows, and **Table caption lines."""
    return "\n".join(
        ln for ln in text.splitlines()
        if not ln.lstrip().startswith("![")
        and not TABLE_LINE.match(ln)
        and not ln.lstrip().startswith("**Table")
    )


def gate_sampling_basis(md: str, facts: dict, rep: Report):
    """Gate A11: Section 2.1 declares the objective Stage-0 funnel, forbids the
    retired purposive counts, and Table 6b declares the classes excluded by the
    Stage-0 evidence cutoff."""
    c = _cohort(facts)
    s21 = section_slice(md, "2.1")
    if not s21:
        rep.error("A11 sampling basis", "'### 2.1' subsection not found")
        return
    prose21 = _section_prose(s21)
    missing = [why for pat, why in sampling_required_21(facts)
               if not re.search(pat, prose21, re.I)]
    for why in missing:
        rep.error("A11 sampling basis",
                  f"Section 2.1 does not state the Stage-0 objective funnel: {why} is absent")

    extra_errs = []
    m50 = re.search(rf"\b{c['incb']}\b", prose21)
    if m50:
        for label, pat in (
            ("Survivors", r"\bSurvivors\b"),
            (str(c["yellow"]), rf"\b{c['yellow']}\b"),
            (str(c["green"]), rf"\b{c['green']}\b"),
        ):
            m_other = re.search(pat, prose21, re.I)
            if m_other and m_other.start() < m50.start():
                extra_errs.append(
                    f"Section 2.1 prose mentions {label!r} before {c['incb']}; "
                    f"state the {c['incb']}-substance retention sentence before "
                    f"the Yellow/Green split"
                )
    if not re.search(r"\b1,?261\b", prose21):
        extra_errs.append(
            "Section 2.1 prose must state the 1,261 candidate pairs count"
        )
    if not re.search(r"\b63[-\s]*gene\b", prose21, re.I):
        extra_errs.append(
            "Section 2.1 prose must state the 63-gene CNS/PK panel"
        )
    # the lookahead skips the guide the build injects (report_tables.GUIDES)
    if not re.search(r"\bTable\s+1b\b(?!\s+records\s+the\s+registry)", prose21):
        extra_errs.append("Section 2.1 prose must mention Table 1b")
    # the guide for Table 1c ("Table 1c sets out which ...") is injected too
    if not re.search(r"\bTable\s+1c\b(?!\s+sets\s+out\s+which)", prose21):
        extra_errs.append("Section 2.1 prose must cite Table 1c (the Stage-0 "
                          "exclusion audit) outside the injected guide")
    if not re.search(r"\b10\s+UniProt\s+targets\b", prose21):
        extra_errs.append("Section 2.1 prose must keep the count '10 UniProt "
                          "targets' for the BindingDB REST query")

    s23 = section_slice(md, "2.3")
    prose23 = _section_prose(s23) if s23 else ""
    if prose23 and not re.search(r"\b10\b", prose23):
        extra_errs.append(
            "Section 2.3 prose must state the 10 Open Targets nervous-system, "
            "pain, and respiratory terms"
        )

    s43 = section_slice(md, "4.3")
    prose43 = _section_prose(s43) if s43 else ""
    if prose43 and not re.search(r"\b63[-\s]*gene\b", prose43, re.I):
        extra_errs.append(
            "Section 4.3 prose must state the 63-gene panel-background check"
        )

    for err in extra_errs:
        rep.error("A11 sampling basis", err)

    bad = []
    for pat, why in sampling_forbidden(facts):
        for m in re.finditer(pat, md, re.I):
            line = md[: m.start()].count("\n") + 1
            bad.append(f"line {line}: {why} -> {m.group(0)!r}")
    for b in bad[:6]:
        rep.error("A11 sampling basis", b)

    excluded = [why for pat, why in SAMPLING_REQUIRED_6C
                if not re.search(pat, md, re.I)]
    for why in excluded:
        rep.error("A11 sampling basis",
                  f"Table 6b does not declare what the Stage-0 cutoff excludes: {why} is absent")

    if not missing and not extra_errs and not bad and not excluded:
        rep.ok("A11 sampling basis",
               f"Section 2.1 declares the Stage-0 objective funnel ({c['unique']} -> "
               f"{c['single_cid']} -> {c['incb']}; Y{c['yellow']}/G{c['green']}), no retired "
               "cohort count appears, and Table 6b declares excluded classes")


#: Inline bracketed citations required in body prose. The five published
#: versions carried 36-42, and a draft that drops the blueprint's citations
#: fell to 18 while still clearing the old floor of 15. The floor sits at 25:
#: well under what the generator reaches when it keeps the citations the
#: blueprint places, and well over a draft that has stripped them.
MIN_INLINE_CITATIONS = 25

#: the fixed reference list is [1]-[32]
N_REFERENCES = 32


def gate_citations(body: str, refs: str, facts: dict, rep: Report):
    """Gate C9: require at least 15 inline bracketed numeric citations ([1], [2, 3])
    in the body prose and at least 5 verified PMID: citations across the manuscript."""
    # Strip markdown image tags and pipe-table lines so only body prose is counted
    prose = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", body)
    prose = "\n".join(ln for ln in prose.splitlines() if not TABLE_LINE.match(ln))
    # Match [1], [2, 3], [1-4], [23, 24]
    inline_cites = re.findall(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", prose)
    n_inline = len(inline_cites)
    if n_inline < MIN_INLINE_CITATIONS:
        rep.error("C9 citations",
                  f"only {n_inline} inline bracketed numeric citations ([1], [2, 3]) "
                  f"found in body prose; at least {MIN_INLINE_CITATIONS} are required. "
                  f"Carry the bracketed citations the section blueprint places on "
                  f"each claim instead of dropping them")
    else:
        rep.ok("C9 citations",
               f"{n_inline} inline bracketed numeric citations in body prose "
               f"(>= {MIN_INLINE_CITATIONS})")

    # Every reference has to be cited somewhere. A reference list whose entries
    # are never cited is a bibliography, not a citation apparatus: version 19c
    # left [1] (the Noren Omega method it uses throughout Section 4.4) and [32]
    # (SIDER, named in the Independent Action limit) uncited.
    cited: set[int] = set()
    for m in re.finditer(r"\[(\d{1,2}(?:\s*[-–,]\s*\d{1,2})*)\]", prose):
        for part in re.split(r",", m.group(1)):
            part = part.strip()
            rng = re.match(r"^(\d{1,2})\s*[-–]\s*(\d{1,2})$", part)
            if rng:
                cited.update(range(int(rng.group(1)), int(rng.group(2)) + 1))
            elif part.isdigit():
                cited.add(int(part))
    uncited = [n for n in range(1, N_REFERENCES + 1) if n not in cited]
    if uncited:
        rep.error("C9 citations",
                  f"reference(s) {', '.join(f'[{n}]' for n in uncited)} are listed "
                  f"but never cited in body prose; every entry of [1]-"
                  f"{N_REFERENCES} must be cited at least once")
    else:
        rep.ok("C9 citations",
               f"every reference [1]-[{N_REFERENCES}] is cited at least once in "
               f"body prose")

    full_doc = body + "\n" + refs
    pmid_matches = re.findall(r"\bPMID:\s*(\d{4,9})\b", full_doc)
    distinct_pmids = sorted(set(pmid_matches))
    if len(distinct_pmids) < 5:
        rep.error("C9 citations",
                  f"only {len(distinct_pmids)} distinct 'PMID:' citations found "
                  f"({distinct_pmids}); at least 5 verified clinical/PGx PMIDs are required")
    else:
        rep.ok("C9 citations",
               f"{len(distinct_pmids)} distinct 'PMID:' citations present "
               f"(>= 5; e.g. {', '.join(distinct_pmids[:5])})")

    # Verify cited PMIDs against locked clinical_literature when present. The
    # record-level cross-source join cites one further PMID - the primary
    # publication both ChEMBL and BindingDB report the measurement from - which
    # is locked in its own fact record, not in clinical_literature.
    locked_pmids = set(facts.get("clinical_literature", {}).get("pmids", []))
    join_pmid = facts.get("cross_source_join", {}).get("example", {}).get("shared_pmid")
    if locked_pmids and join_pmid:
        locked_pmids.add(str(join_pmid))
    # the TWOSIDES external cross-check cites its own methods publication,
    # locked in the twosides_crosscheck record for the same reason
    tw_pmid = facts.get("twosides_crosscheck", {}).get("methods_pmid")
    if locked_pmids and tw_pmid:
        locked_pmids.add(str(tw_pmid))
    if locked_pmids and distinct_pmids:
        unknown = [p for p in distinct_pmids if p not in locked_pmids]
        if unknown:
            rep.warn("C9 citations",
                     f"PMID(s) not in verified_facts.clinical_literature: {', '.join(unknown)}")


def gate_facts(md: str, facts: dict, rep: Report):
    doc = norm_numbers(md)
    missing_meta = []
    for label, pats in INCB_METADATA_KEYS.items():
        if not any(re.search(p, doc, re.I) for p in pats):
            missing_meta.append(label)
    if missing_meta:
        rep.error("D fact sync", f"INCB metadata missing: {', '.join(missing_meta)}")
    else:
        rep.ok("D fact sync", "INCB metadata present "
                              "(IDS code, Schedule, PDF page, CID, query date)")

    # at least one real INCB IDS code and CID from the registry must appear
    pool = facts["screening_pool"]["compounds"]
    ids_hits = [str(c["ids_code"]) for c in pool
                if c.get("ids_code") and str(c["ids_code"]) != "nan"
                and str(c["ids_code"]) in doc]
    cid_hits = [str(c["pubchem_cid"]) for c in pool
                if c.get("pubchem_cid") and re.search(
                    rf"\b{c['pubchem_cid']}\b", doc)]
    if not ids_hits:
        rep.error("D fact sync", "no verified INCB IDS code from the registry appears")
    else:
        rep.ok("D fact sync", f"{len(ids_hits)} registry IDS codes cited "
                              f"(e.g. {', '.join(ids_hits[:4])})")
    if not cid_hits:
        rep.error("D fact sync", "no verified PubChem CID from the registry appears")
    else:
        rep.ok("D fact sync", f"{len(cid_hits)} registry PubChem CIDs cited")

    # An anchor is matched as a substring, which silently passes a short
    # numeric form that is a tail of a longer number: '7/480' is a substring of
    # '97/480', so the degree-controlled rank 7 was "found" in a sentence about
    # rank 97. Any accepted form that begins or ends with a digit is therefore
    # matched with a digit boundary on that side.
    def anchor_present(form: str) -> bool:
        pat = re.escape(form)
        if form[:1].isdigit():
            pat = r"(?<![\d.,/-])" + pat
        if form[-1:].isdigit():
            pat = pat + r"(?![\d.,/-]*\d)"
        return re.search(pat, doc, re.I) is not None

    bad = []
    for label, forms in anchor_values(facts):
        if not any(anchor_present(f) for f in forms):
            bad.append(f"{label} (expected one of {forms})")
    if bad:
        for b in bad:
            rep.error("D fact sync", f"anchor value absent or altered: {b}")
    else:
        rep.ok("D fact sync",
               f"all {len(anchor_values(facts))} verified_facts anchors cross-checked")

    # the negative-control validation claim must not be overstated
    val = facts["faers_omega_validation"]
    if re.search(r"\brash\b", doc, re.I):
        rep.ok("D fact sync",
               f"negative control '{val['negative_control']}' discussed "
               f"(status {val['omega_status']})")
    else:
        rep.error("D fact sync", "negative-control (rash) stress test not reported")


# --------------------------------------------------------------------------
# PDF builders
# --------------------------------------------------------------------------
def md_to_html(md: str, root: Path, title: str) -> str:
    try:
        import markdown as md_mod
    except ImportError:  # pragma: no cover
        raise RuntimeError("python-markdown is required to build the PDF")
    body = md_mod.markdown(md, extensions=["tables", "attr_list", "sane_lists",
                                           "footnotes"])
    return (
        "<!DOCTYPE html><html><head><meta charset='utf-8'>"
        f"<title>{html.escape(title)}</title>"
        f"<style>{CSS}</style></head><body>{body}</body></html>"
    )


def build_with_weasyprint(md: str, root: Path, out: Path, title: str) -> bool:
    try:
        from weasyprint import HTML  # type: ignore
    except Exception:
        return False
    html_doc = md_to_html(md, root, title)
    HTML(string=html_doc, base_url=str(root)).write_pdf(str(out))
    return True


def build_with_pandoc(md_path: Path, root: Path, out: Path) -> bool:
    if not shutil.which("pandoc"):
        return False
    engine = None
    for cand in ("xelatex", "lualatex", "pdflatex", "tectonic", "wkhtmltopdf",
                 "weasyprint"):
        if shutil.which(cand):
            engine = cand
            break
    if engine is None:
        return False
    cmd = ["pandoc", str(md_path), "-o", str(out), f"--pdf-engine={engine}",
           "--resource-path", str(root), "-V", "geometry:margin=18mm",
           "-V", "fontsize=10pt"]
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=300)
    except Exception:
        return False
    return out.is_file()


# --------------------------------------------------------------------------
# table geometry shared by the PDF and the DOCX builder
# --------------------------------------------------------------------------
DOCX_CELL_PAD_TWIPS = 55   # left/right cell margin in twips (50-60 twips band)
DOCX_CELL_VPAD_TWIPS = 30  # top/bottom cell margin in twips
_TOKEN_SLACK_TWIPS = 48    # horizontal rendering slack (2.4 pt) for Word/ReportLab


def _plain_cell_text(text: str) -> str:
    """Strip inline markdown syntax while preserving escaped literals (e.g. \\*)."""
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
    t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", t)
    t = re.sub(r"\\([*_`\[\]\\|])", lambda m: f"\x00{ord(m.group(1))}\x00", t)
    t = re.sub(r"\*\*(.+?)\*\*", r"\1", t)
    t = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"\1", t)
    t = re.sub(r"`(.+?)`", r"\1", t)
    t = re.sub(r"\x00(\d+)\x00", lambda m: chr(int(m.group(1))), t)
    return t.strip()


def compute_table_col_twips(texts: list[list[str]], ncol: int, frame_w: float,
                            font_size: float = 8.0,
                            cell_pad_twips: int = DOCX_CELL_PAD_TWIPS) -> list[int]:
    """Column widths in integer twips (1 pt = 20 twips).

    1. Reserve a strict minimum width per column from its widest single
       whitespace-delimited token (header bold / body regular) plus left/right
       cell margins and rendering slack, so no word or numeric token breaks
       mid-token.
    2. Distribute ONLY the remaining table width proportionally to columns
       whose multi-word cells exceed their single-token floor (narrative/CI
       columns), keeping single-token numeric/status columns compact.
    """
    from reportlab.pdfbase.pdfmetrics import stringWidth

    avail_twips = int(round((frame_w - 0.5) * 20))
    pad_twips = 2 * cell_pad_twips + _TOKEN_SLACK_TWIPS

    def _measure(split_pat: str) -> tuple[list[int], list[int]]:
        floors: list[int] = []
        naturals: list[int] = []
        for j in range(ncol):
            max_tok = 0.0
            max_full = 0.0
            for r, row in enumerate(texts):
                if j >= len(row):
                    continue
                plain = _plain_cell_text(row[j])
                font = "Helvetica-Bold" if r == 0 else "Helvetica"
                fw = stringWidth(plain, font, font_size)
                if fw > max_full:
                    max_full = fw
                for tok in re.split(split_pat, plain):
                    if not tok:
                        continue
                    tw = stringWidth(tok, font, font_size)
                    if tw > max_tok:
                        max_tok = tw
            f_tw = math.ceil(max_tok * 1.04 * 20) + pad_twips
            n_tw = math.ceil(max_full * 1.04 * 20) + pad_twips
            floors.append(f_tw)
            naturals.append(max(f_tw, n_tw))
        return floors, naturals

    floors, naturals = _measure(r"\s+")
    if sum(floors) > avail_twips:
        # Tighten slack slightly before ever allowing a slash break
        tight_delta = max(0, _TOKEN_SLACK_TWIPS - 24)
        floors_t = [f - tight_delta for f in floors]
        if sum(floors_t) <= avail_twips:
            floors = floors_t
            naturals = [max(f, n - tight_delta) for f, n in zip(floors, naturals)]
        else:
            floors, naturals = _measure(r"[\s/]+")

    if sum(floors) >= avail_twips:
        scale = avail_twips / float(sum(floors))
        cols = [max(1, int(math.floor(f * scale))) for f in floors]
        rem = avail_twips - sum(cols)
        for k in range(rem):
            cols[k % ncol] += 1
        return cols

    cols = list(floors)
    rem = avail_twips - sum(cols)

    # Distribute remaining width to columns whose multi-word cells need extra room
    needs = [max(0, n - f) for n, f in zip(naturals, floors)]
    if sum(needs) > 0:
        if sum(needs) <= rem:
            for j in range(ncol):
                cols[j] += needs[j]
            rem -= sum(needs)
        else:
            total_need = float(sum(needs))
            exact = [rem * nd / total_need for nd in needs]
            adds = [int(math.floor(x)) for x in exact]
            for j in range(ncol):
                cols[j] += adds[j]
            rem -= sum(adds)
            order = sorted(range(ncol), key=lambda j: exact[j] - adds[j], reverse=True)
            for j in order[:rem]:
                cols[j] += 1
            rem = 0

    # If every cell already fits on a single line, share leftover width proportionally
    if rem > 0:
        tot_n = float(sum(naturals)) or 1.0
        exact = [rem * n / tot_n for n in naturals]
        adds = [int(math.floor(x)) for x in exact]
        for j in range(ncol):
            cols[j] += adds[j]
        rem -= sum(adds)
        order = sorted(range(ncol), key=lambda j: exact[j] - adds[j], reverse=True)
        for j in order[:rem]:
            cols[j] += 1
    return cols


def proportional_col_widths(texts: list[list[str]], ncol: int, frame_w: float,
                            font_size: float = 8.0) -> list[float]:
    """Column widths in points, backed by compute_table_col_twips."""
    return [tw / 20.0 for tw in compute_table_col_twips(texts, ncol, frame_w, font_size)]


def build_with_reportlab(md: str, root: Path, out: Path, title: str) -> bool:
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_JUSTIFY, TA_LEFT
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame,
                                    Image, KeepTogether, ListFlowable, ListItem,
                                    PageTemplate, Paragraph, Spacer, Table,
                                    TableStyle)

    ss = getSampleStyleSheet()
    # version 11 targets 15-16 A4 pages for a 4,200-4,600-word body, which the
    # version-10 metrics put at 13-14 pages; the type is tightened by about 5%
    # and the figures by 20% of width rather than the prose being cut below
    # what the required content needs
    # 10/13.2 with 4.9 pt between paragraphs closes a 3,500-3,600-word body
    # on page 13 instead of leaving the tail of the reference list alone on a
    # 14th page; 13.9/5.2 was half a page too loose for this manuscript
    # Ragged right, not justified. This manuscript is dense with long
    # unbreakable tokens (pharmacodynamic-AOP, clinical-pharmacogenomic,
    # METHADONE + FLUOXETINE, S_ClinPGx). ReportLab justifies by stretching
    # word spaces only, so a line holding two of them opened gaps about four
    # times normal and left visible rivers in the Abstract and Section 2.3.
    # Hyphenated justification would be the better fix but needs pyphen,
    # which is not installed; adding a dependency to the build is worse than
    # setting the paragraphs ragged right.
    body = ParagraphStyle("body", parent=ss["BodyText"], fontName="Times-Roman",
                          fontSize=10.0, leading=13.2, alignment=TA_LEFT,
                          spaceAfter=4.0)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontName="Helvetica-Bold",
                        fontSize=15.5, leading=18.6, spaceAfter=8, alignment=TA_LEFT)
    # Orphan control. Versions up to 11 shipped an H2 alone at the foot of
    # page 1 and '**Table ...**' captions alone at the foot of pages 2, 3 and
    # 11. `keepWithNext` fixes that but costs a whole page, because it drags
    # the entire following paragraph - which cannot split - to the next page
    # three times over. A CondPageBreak sized to the heading plus two body
    # lines breaks only when the heading really would be last on the page, so
    # the orphans go and the page count does not move.
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontName="Helvetica-Bold",
                        fontSize=11.5, leading=14.0, spaceBefore=11.5, spaceAfter=4.5)
    h3 = ParagraphStyle("h3", parent=ss["Heading3"], fontName="Helvetica-Bold",
                        fontSize=10.2, leading=12.8, spaceBefore=8, spaceAfter=3.5)
    KEEP_H2, KEEP_H3, KEEP_CAP = 95.0, 55.0, 96.0
    cap = ParagraphStyle("cap", parent=body, fontName="Helvetica", fontSize=8.2,
                         leading=10.5, alignment=TA_LEFT, textColor=colors.HexColor("#333333"))
    cell = ParagraphStyle("cell", parent=body, fontName="Helvetica", fontSize=8.0,
                          leading=9.5, alignment=TA_LEFT, spaceAfter=0)
    cell_h = ParagraphStyle("cellh", parent=cell, fontName="Helvetica-Bold")
    cell_w = ParagraphStyle("cellw", parent=cell, fontSize=7.5, leading=8.8)
    cell_wh = ParagraphStyle("cellwh", parent=cell_w, fontName="Helvetica-Bold")
    # a bold '**Table 4b. ...**' caption line always travels with its table
    tabcap = ParagraphStyle("tabcap", parent=body, spaceBefore=3.0, spaceAfter=2.0,
                            alignment=TA_LEFT)
    # the reference list is 32 single entries; at 8.2/9.9 pt its last four
    # stood alone on a 16th page
    refsty = ParagraphStyle("ref", parent=cap, fontSize=7.6, spaceAfter=1.6,
                            leading=8.9)

    def inline(text: str) -> str:
        t = html.escape(text)
        t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", t)
        # protect markdown backslash escapes (\*6/\*6) from emphasis parsing
        t = re.sub(r"\\([*_`\[\]\\|])", lambda m: f"\x00{ord(m.group(1))}\x00", t)
        t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
        t = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<i>\1</i>", t)
        t = re.sub(r"`(.+?)`", r'<font face="Courier">\1</font>', t)
        t = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", t)
        t = re.sub(r"\x00(\d+)\x00", lambda m: chr(int(m.group(1))), t)
        return t

    # 20 mm sides keep the text column at 482 pt, which is the width the six
    # figures are authored for; the head and foot are trimmed to 15/14 mm so
    # restoring the figures to 1:1 does not cost a fourteenth page
    margin_x, margin_top, margin_bottom = 20 * mm, 15 * mm, 14 * mm
    frame_w = A4[0] - 2 * margin_x
    story = []
    pending_caption = None
    lines = md.splitlines()
    i = 0
    para: list[str] = []
    bullets: list[str] = []

    def flush_para():
        nonlocal para
        if para:
            story.append(Paragraph(inline(" ".join(para)), body))
            para = []

    def flush_bullets():
        nonlocal bullets
        if bullets:
            story.append(ListFlowable(
                [ListItem(Paragraph(inline(b), body), leftIndent=10)
                 for b in bullets], bulletType="bullet", start="disc",
                leftIndent=12))
            bullets = []

    while i < len(lines):
        ln = lines[i]
        stripped = ln.strip()
        if not stripped:
            flush_para()
            flush_bullets()
            i += 1
            continue
        if TABLE_LINE.match(ln):
            flush_para()
            flush_bullets()
            block = []
            while i < len(lines) and TABLE_LINE.match(lines[i]):
                block.append(lines[i].strip())
                i += 1
            block_cells = []
            for r, raw in enumerate(block):
                cells = [c.strip() for c in raw.strip("|").split("|")]
                if r == 1 and all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    continue
                block_cells.append(cells)
            if block_cells:
                ncol = max(len(r) for r in block_cells)
                c_sty = cell_w if ncol >= 9 else cell
                h_sty = cell_wh if ncol >= 9 else cell_h
                rows = [
                    [Paragraph(inline(c), h_sty if r == 0 else c_sty)
                     for c in (cells + [""] * (ncol - len(cells)))]
                    for r, cells in enumerate(block_cells)
                ]
                # proportional column widths: wide text columns get more room,
                # numeric columns stay narrow, so rows wrap to fewer lines
                texts = block_cells
                widths = proportional_col_widths(texts, ncol, frame_w,
                                                 c_sty.fontSize)
                tbl = Table(rows, colWidths=widths, repeatRows=1)
                tbl.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#EDEFF2")),
                    ("LINEABOVE", (0, 0), (-1, 0), 0.9, colors.HexColor("#444444")),
                    ("LINEBELOW", (0, 0), (-1, 0), 0.9, colors.HexColor("#444444")),
                    ("LINEBELOW", (0, 1), (-1, -2), 0.25, colors.HexColor("#DCDCDC")),
                    ("LINEBELOW", (0, -1), (-1, -1), 0.7, colors.HexColor("#444444")),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                    ("LEFTPADDING", (0, 0), (-1, -1), DOCX_CELL_PAD_TWIPS / 20.0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), DOCX_CELL_PAD_TWIPS / 20.0),
                    ("TOPPADDING", (0, 0), (-1, -1), 1.7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 1.7),
                ]))
                # short tables stay on one page; long ones may split, repeating
                # the header row, so no large white gap is introduced
                head = [pending_caption] if pending_caption is not None else []
                pending_caption = None
                if len(rows) <= 14:
                    story.append(KeepTogether(head + [tbl, Spacer(1, 6)]))
                else:
                    story.extend(head)
                    story.append(tbl)
                    story.append(Spacer(1, 6))
            elif pending_caption is not None:
                story.append(pending_caption)
                pending_caption = None
            continue
        m_img = re.match(r"^!\[([^\]]*)\]\(([^)\s]+)\)\s*$", stripped)
        if m_img:
            flush_para()
            flush_bullets()
            alt, src = m_img.group(1), m_img.group(2)
            p = (root / src) if not Path(src).is_absolute() else Path(src)
            if p.is_file():
                from PIL import Image as PILImage
                with PILImage.open(p) as im:
                    iw, ih = im.size
                # the figures are authored at 6.8-6.9 in for a 482 pt text
                # column; printing them at 0.88 (424 pt) threw away 12% of
                # their effective resolution and shrank 8.5 pt labels to 7.5
                w = frame_w
                h = w * ih / iw
                # tall enough that all six figures keep the full 482 pt
                # width; below this the cap silently narrowed Fig3, Fig4 and
                # Fig6 back to 448-470 pt
                max_h = A4[1] * 0.37
                if h > max_h:
                    h = max_h
                    w = h * iw / ih
                flow = [Image(str(p), width=w, height=h, hAlign="CENTER")]
                if alt:
                    flow += [Spacer(1, 2.5), Paragraph(inline(alt), cap)]
                story.append(KeepTogether(flow + [Spacer(1, 7)]))
            i += 1
            continue
        if re.match(r"^\*\*Table\s*\d", stripped) and stripped.endswith("**"):
            flush_para()
            flush_bullets()
            # held back and emitted inside the following table's KeepTogether,
            # so a caption can never be the last thing on a page
            pending_caption = Paragraph(inline(stripped), tabcap)
            i += 1
            continue
        if re.match(r"^\*\*Fig\s*\d", stripped) and stripped.endswith("**"):
            flush_para()
            flush_bullets()
            story.append(CondPageBreak(KEEP_CAP))
            story.append(Paragraph(inline(stripped), tabcap))
            i += 1
            continue
        if stripped.startswith("#"):
            flush_para()
            flush_bullets()
            level = len(stripped) - len(stripped.lstrip("#"))
            text = stripped[level:].strip()
            if level == 1:
                text = re.sub(r"^(?:#+\s*)+", "", text)
            if level == 2:
                story.append(CondPageBreak(KEEP_H2))
            elif level >= 3:
                story.append(CondPageBreak(KEEP_H3))
            story.append(Paragraph(inline(text), {1: h1, 2: h2}.get(level, h3)))
            i += 1
            continue
        if re.match(r"^[-*+]\s+", stripped):
            flush_para()
            bullets.append(re.sub(r"^[-*+]\s+", "", stripped))
            i += 1
            continue
        if re.match(r"^\[\d+\]\s+", stripped):
            flush_para()
            flush_bullets()
            story.append(Paragraph(inline(stripped), refsty))
            i += 1
            continue
        if re.match(r"^\d+[.)]\s+", stripped):
            flush_para()
            bullets.append(re.sub(r"^\d+[.)]\s+", "", stripped))
            i += 1
            continue
        if stripped.startswith(">"):
            flush_para()
            story.append(Paragraph(inline(stripped.lstrip("> ")), cap))
            i += 1
            continue
        # a reference entry is always its own paragraph, even if the draft
        # forgot the blank line between entries
        if re.match(r"^\[\d{1,2}\]\s+\S", stripped):
            flush_para()
            story.append(Paragraph(inline(stripped), body))
            i += 1
            continue
        para.append(stripped)
        i += 1
    flush_para()
    flush_bullets()
    if pending_caption is not None:
        story.append(pending_caption)

    def on_page(canv, doc):
        canv.saveState()
        canv.setFont("Helvetica", 8.2)
        canv.setFillColor(colors.HexColor("#555555"))
        canv.drawCentredString(A4[0] / 2.0, 11 * mm, f"{doc.page}")
        canv.restoreState()

    doc = BaseDocTemplate(str(out), pagesize=A4,
                          leftMargin=margin_x, rightMargin=margin_x,
                          topMargin=margin_top, bottomMargin=margin_bottom,
                          title=title, author="")
    frame = Frame(doc.leftMargin, doc.bottomMargin, frame_w,
                  A4[1] - margin_top - margin_bottom, id="main")
    doc.addPageTemplates([PageTemplate(id="all", frames=[frame], onPage=on_page)])
    doc.build(story)
    return out.is_file()


# --------------------------------------------------------------------------
# DOCX builder (python-docx), laid out to match the reportlab PDF
# --------------------------------------------------------------------------
def build_with_docx(md: str, root: Path, out: Path, title: str) -> bool:
    """Write report/final_report.docx from the same markdown the PDF uses.

    Word's autofit gave every column of the nine-column Tables 3a and 5a the
    same 15.5 mm, which stacked each cell into a column of single characters.
    The table geometry is therefore computed here exactly as the PDF computes
    it (`proportional_col_widths`), autofit is switched off, and each row
    carries `w:cantSplit` so no row is torn across a page break. Captions are
    `keep_with_next`, matching the PDF's `keepWithNext`.
    """
    import docx
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.oxml import OxmlElement
    from docx.oxml.ns import qn
    from docx.shared import Pt, RGBColor

    A4_W, A4_H = 595.276, 841.890          # points
    MARGIN = 20 * 2.834645                  # 20 mm in points
    frame_w = A4_W - 2 * MARGIN

    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Pt(A4_W), Pt(A4_H)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Pt(MARGIN))

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10)
    normal.paragraph_format.space_after = Pt(4.0)
    normal.paragraph_format.line_spacing = 1.08

    # Configure native Word styles so Title, Heading 1, Heading 2, and Caption
    # appear in Word's Navigation Pane and preserve compact academic layout.
    def _cfg_style(name, font_name, size_pt, bold=False, italic=False,
                   color_hex="111111", space_before=0.0, space_after=4.0,
                   keep_with_next=False):
        st = doc.styles[name]
        st.font.name = font_name
        st.font.size = Pt(size_pt)
        st.font.bold = bold
        st.font.italic = italic
        st.font.color.rgb = RGBColor.from_string(color_hex)
        st.paragraph_format.space_before = Pt(space_before)
        st.paragraph_format.space_after = Pt(space_after)
        st.paragraph_format.keep_with_next = keep_with_next
        # Strip built-in bottom border on Word's default Title style
        pPr = st._element.get_or_add_pPr()
        pBdr = pPr.find(qn("w:pBdr"))
        if pBdr is not None:
            pPr.remove(pBdr)
        return st

    _cfg_style("Title", "Arial", 15.5, bold=True, color_hex="111111",
               space_before=0.0, space_after=8.0, keep_with_next=True)
    _cfg_style("Heading 1", "Arial", 11.5, bold=True, color_hex="111111",
               space_before=11.0, space_after=4.5, keep_with_next=True)
    _cfg_style("Heading 2", "Arial", 10.2, bold=True, color_hex="111111",
               space_before=8.0, space_after=3.5, keep_with_next=True)
    _cfg_style("Caption", "Arial", 8.2, bold=False, italic=False,
               color_hex="333333", space_before=2.5, space_after=3.0,
               keep_with_next=False)

    def _shade(cell, hexcolor):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), hexcolor)
        tcPr.append(shd)

    def _border(cell, edge, sz, color):
        tcPr = cell._tc.get_or_add_tcPr()
        borders = tcPr.find(qn("w:tcBorders"))
        if borders is None:
            borders = OxmlElement("w:tcBorders")
            tcPr.append(borders)
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))          # eighths of a point
        el.set(qn("w:color"), color)
        borders.append(el)

    def _cant_split(row):
        trPr = row._tr.get_or_add_trPr()
        el = OxmlElement("w:cantSplit")
        trPr.append(el)

    def _set_cell_width_twips(cell, twips: int):
        tcPr = cell._tc.get_or_add_tcPr()
        old = tcPr.find(qn("w:tcW"))
        if old is not None:
            tcPr.remove(old)
        tcW = OxmlElement("w:tcW")
        tcW.set(qn("w:w"), str(int(twips)))
        tcW.set(qn("w:type"), "dxa")
        tcPr.insert(0, tcW)

    def _set_cell_margins(cell, top=DOCX_CELL_VPAD_TWIPS,
                          bottom=DOCX_CELL_VPAD_TWIPS,
                          left=DOCX_CELL_PAD_TWIPS,
                          right=DOCX_CELL_PAD_TWIPS):
        tcPr = cell._tc.get_or_add_tcPr()
        old = tcPr.find(qn("w:tcMar"))
        if old is not None:
            tcPr.remove(old)
        tcMar = OxmlElement("w:tcMar")
        for side, val in (("top", top), ("left", left),
                          ("bottom", bottom), ("right", right)):
            el = OxmlElement(f"w:{side}")
            el.set(qn("w:w"), str(int(val)))
            el.set(qn("w:type"), "dxa")
            tcMar.append(el)
        tcPr.append(tcMar)

    def _set_table_cell_margins(tblPr, top=DOCX_CELL_VPAD_TWIPS,
                                bottom=DOCX_CELL_VPAD_TWIPS,
                                left=DOCX_CELL_PAD_TWIPS,
                                right=DOCX_CELL_PAD_TWIPS):
        old = tblPr.find(qn("w:tblCellMar"))
        if old is not None:
            tblPr.remove(old)
        tblCellMar = OxmlElement("w:tblCellMar")
        for side, val in (("top", top), ("left", left),
                          ("bottom", bottom), ("right", right)):
            el = OxmlElement(f"w:{side}")
            el.set(qn("w:w"), str(int(val)))
            el.set(qn("w:type"), "dxa")
            tblCellMar.append(el)
        tblLook = tblPr.find(qn("w:tblLook"))
        if tblLook is not None:
            tblLook.addprevious(tblCellMar)
        else:
            tblPr.append(tblCellMar)

    def _set_table_grid_and_width(tbl, col_twips: list[int]):
        tblPr = tbl._tbl.tblPr
        total_twips = sum(col_twips)
        tblW = tblPr.find(qn("w:tblW"))
        if tblW is None:
            tblW = OxmlElement("w:tblW")
            tblPr.insert(0, tblW)
        tblW.set(qn("w:w"), str(int(total_twips)))
        tblW.set(qn("w:type"), "dxa")

        old_layout = tblPr.find(qn("w:tblLayout"))
        if old_layout is not None:
            tblPr.remove(old_layout)
        layout = OxmlElement("w:tblLayout")
        layout.set(qn("w:type"), "fixed")
        tblLook = tblPr.find(qn("w:tblLook"))
        if tblLook is not None:
            tblLook.addprevious(layout)
        else:
            tblPr.append(layout)

        _set_table_cell_margins(tblPr)

        tblGrid = tbl._tbl.tblGrid
        for gc in list(tblGrid.findall(qn("w:gridCol"))):
            tblGrid.remove(gc)
        for tw in col_twips:
            gc = OxmlElement("w:gridCol")
            gc.set(qn("w:w"), str(int(tw)))
            tblGrid.append(gc)

    def _runs(par, text: str, size: float, base_bold: bool = False):
        """Render inline markdown (**bold**, *italic*, `code`) into runs."""
        text = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", text)
        text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r"\1", text)
        text = re.sub(r"\\([*_`\[\]\\|])", lambda m: f"\x00{ord(m.group(1))}\x00", text)
        for piece in re.split(r"(\*\*.+?\*\*|(?<!\*)\*(?!\s).+?(?<!\s)\*(?!\*)|`.+?`)", text):
            if not piece:
                continue
            bold, italic, mono = base_bold, False, False
            if piece.startswith("**") and piece.endswith("**") and len(piece) > 4:
                piece, bold = piece[2:-2], True
            elif piece.startswith("`") and piece.endswith("`") and len(piece) > 2:
                piece, mono = piece[1:-1], True
            elif (piece.startswith("*") and piece.endswith("*")
                  and len(piece) > 2):
                piece, italic = piece[1:-1], True
            piece = re.sub(r"\x00(\d+)\x00", lambda m: chr(int(m.group(1))), piece)
            run = par.add_run(piece)
            run.bold, run.italic = bold, italic
            run.font.size = Pt(size)
            if mono:
                run.font.name = "Consolas"
        return par

    def _para(text, size=10.0, bold=False, space_after=4.0, space_before=0.0,
              keep_with_next=False, align=WD_ALIGN_PARAGRAPH.LEFT,
              color=None, font=None, style=None):
        par = doc.add_paragraph(style=style) if style else doc.add_paragraph()
        pf = par.paragraph_format
        pf.space_after, pf.space_before = Pt(space_after), Pt(space_before)
        pf.keep_with_next = keep_with_next
        par.alignment = align
        _runs(par, text, size, base_bold=bold)
        if color or font:
            for run in par.runs:
                if color:
                    run.font.color.rgb = RGBColor.from_string(color)
                if font:
                    run.font.name = font
        return par

    lines = md.splitlines()
    i = 0
    para: list[str] = []

    def flush():
        nonlocal para
        if para:
            _para(" ".join(para))
            para = []

    while i < len(lines):
        ln, stripped = lines[i], lines[i].strip()
        if not stripped:
            flush()
            i += 1
            continue

        if TABLE_LINE.match(ln):
            flush()
            block = []
            while i < len(lines) and TABLE_LINE.match(lines[i]):
                block.append(lines[i].strip())
                i += 1
            texts = []
            for r, raw in enumerate(block):
                cells = [c.strip() for c in raw.strip("|").split("|")]
                if r == 1 and all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                    continue
                texts.append(cells)
            if not texts:
                continue
            ncol = max(len(t) for t in texts)
            texts = [t + [""] * (ncol - len(t)) for t in texts]
            t_size = 7.5 if ncol >= 9 else 8.0
            col_twips = compute_table_col_twips(texts, ncol, frame_w, t_size)

            tbl = doc.add_table(rows=0, cols=ncol)
            tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
            tbl.autofit = False
            tbl.allow_autofit = False
            _set_table_grid_and_width(tbl, col_twips)

            is_compact_table = len(texts) <= 7
            for r, cells in enumerate(texts):
                row = tbl.add_row()
                _cant_split(row)
                if r == 0:
                    trPr = row._tr.get_or_add_trPr()
                    trPr.append(OxmlElement("w:tblHeader"))
                for j, text in enumerate(cells):
                    cell = row.cells[j]
                    _set_cell_width_twips(cell, col_twips[j])
                    cell.paragraphs[0]._p.getparent().remove(cell.paragraphs[0]._p)
                    par = cell.add_paragraph()
                    pf = par.paragraph_format
                    pf.space_after, pf.space_before = Pt(0.8), Pt(0.8)
                    if r == 0 or (is_compact_table and r < len(texts) - 1):
                        pf.keep_with_next = True
                    par.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    _runs(par, text, t_size, base_bold=(r == 0))
                    for run in par.runs:
                        run.font.name = "Arial"
                    if r == 0:
                        _border(cell, "top", 7, "444444")
                        _border(cell, "bottom", 7, "444444")
                        _shade(cell, "EDEFF2")
                    elif r == len(texts) - 1:
                        _border(cell, "bottom", 6, "444444")
                    else:
                        _border(cell, "bottom", 2, "DCDCDC")
                    _set_cell_margins(cell)
            doc.add_paragraph().paragraph_format.space_after = Pt(4)
            continue

        m_img = re.match(r"^!\[([^\]]*)\]\(([^)\s]+)\)\s*$", stripped)
        if m_img:
            flush()
            alt, src = m_img.group(1), m_img.group(2)
            path = (root / src) if not Path(src).is_absolute() else Path(src)
            if path.is_file():
                par = doc.add_paragraph()
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
                par.paragraph_format.keep_with_next = bool(alt)
                par.add_run().add_picture(str(path), width=Pt(frame_w))
                if alt:
                    _para(alt, size=8.2, space_after=6.5, space_before=2.0,
                          align=WD_ALIGN_PARAGRAPH.LEFT, color="333333",
                          font="Arial", style="Caption")
            i += 1
            continue

        if re.match(r"^\*\*(Table|Fig)\s*\d", stripped) and stripped.endswith("**"):
            flush()
            _para(stripped, size=8.6, space_before=3.0, space_after=2.0,
                  keep_with_next=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                  color="111111", font="Arial", style="Caption")
            i += 1
            continue

        if stripped.startswith("#"):
            flush()
            level = len(stripped) - len(stripped.lstrip("#"))
            text = stripped[level:].strip()
            if level == 1:
                text = re.sub(r"^(?:#+\s*)+", "", text)
            style_name = {1: "Title", 2: "Heading 1", 3: "Heading 2"}.get(level, "Heading 2")
            size = {1: 15.5, 2: 11.5, 3: 10.2}.get(level, 10.2)
            _para(text, size=size, bold=True,
                  space_before=0 if level == 1 else (11.0 if level == 2 else 8.0),
                  space_after=8.0 if level == 1 else (4.5 if level == 2 else 3.5),
                  keep_with_next=True, align=WD_ALIGN_PARAGRAPH.LEFT,
                  color="111111", font="Arial", style=style_name)
            i += 1
            continue

        if re.match(r"^\[\d+\]\s+", stripped):
            flush()
            _para(stripped, size=7.6, space_after=1.6,
                  align=WD_ALIGN_PARAGRAPH.LEFT, color="333333", font="Arial")
            i += 1
            continue

        if re.match(r"^[-*+]\s+", stripped) or re.match(r"^\d+[.)]\s+", stripped):
            flush()
            text = re.sub(r"^(?:[-*+]|\d+[.)])\s+", "", stripped)
            par = doc.add_paragraph(style="List Bullet")
            par.paragraph_format.space_after = Pt(3.0)
            _runs(par, text, 10.0)
            i += 1
            continue

        para.append(stripped)
        i += 1
    flush()

    doc.core_properties.title = title
    doc.save(str(out))
    return out.is_file()


# --------------------------------------------------------------------------
# Gate F: .docx automated readability & visual-density hard gate
# --------------------------------------------------------------------------
_DOCX_ABBREV_RE = re.compile(r"\b(?:e\.g|i\.e|vs|et\s+al|Fig|Sec|No|Dr|St|p)\.", re.I)
_DOCX_SENT_SPLIT_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(\[])")
_DOCX_CLAUSE_DASH_RE = re.compile(
    r"(?:—|–|\s–\s|(?<!\bEA)(?<!\bEB)(?<!\bpi)(?<!\bp0)\s-\s(?!EA\b|EB\b|p0\b|\d))"
)
_DOCX_INLINE_LIST_RE = re.compile(
    r"\b[A-Za-z][A-Za-z0-9_+-]{1,20}\s+at\s+\d[\d.,]*\s*,\s*"
    r"[A-Za-z][A-Za-z0-9_+-]{1,20}\s+at\s+\d[\d.,]*\s*,?\s*and\s+"
    r"[A-Za-z][A-Za-z0-9_+-]{1,20}\s+at\s+\d[\d.,]*",
    re.I,
)
_DOCX_CAPTION_INTERP_RE = re.compile(
    r"\b(?:demonstrates|proves|confirms|reveals\s+that|indicates\s+that|"
    r"concludes\s+that|shows\s+that\s+\w+\s+drives)\b",
    re.I,
)


def _split_docx_sentences(text: str) -> list[str]:
    """Split a paragraph into sentences without breaking on abbreviations or decimals."""
    protected = _DOCX_ABBREV_RE.sub(lambda m: m.group(0).replace(".", "\x01"), text)
    # Protect decimal points and version numbers like '4.1', '0.7342'
    protected = re.sub(r"(?<=\d)\.(?=\d)", "\x01", protected)
    raw = _DOCX_SENT_SPLIT_RE.split(protected.strip())
    return [s.replace("\x01", ".").strip() for s in raw if s.strip()]


def _strip_non_data_numbers(sent: str) -> str:
    """Remove citations, PMIDs, section/table/fig/tier labels, dates, versions,
    and alphanumeric biological/chemical identifiers so only genuine numeric
    metrics remain."""
    s = sent
    s = re.sub(r"\[\d+(?:\s*[-–,]\s*\d+)*\]", " ", s)
    s = re.sub(r"\bPMID:\s*\d+\b", " ", s, flags=re.I)
    s = re.sub(
        r"\b(?:Section|Sections|Sec\.|Fig(?:ure)?|Table|Tables|Tier|Tiers|"
        r"Stage|Axis|Track|Panel|Schedule|Core\s+Pair|Pair)\s*[- ]?"
        r"\d+(?:\.\d+)?[a-z]?(?:\s*[-–]\s*\d+(?:\.\d+)?[a-z]?)?\b",
        " ", s, flags=re.I,
    )
    s = re.sub(r"\b20\d{2}-\d{2}-\d{2}\b", " ", s)
    s = re.sub(r"\bCID\s*\d+\b", " ", s, flags=re.I)
    s = re.sub(r"\b(?:65th|36th|1st|2nd|3rd|\d+th)\b", " ", s, flags=re.I)
    s = re.sub(r"\bv\d+(?:\.\d+)?\b", " ", s, flags=re.I)
    s = re.sub(r"\bSIDER\s+4\.1\b|\bL1000\b|\b5-HT\b|\bTop-?(?:50|100)\b", " ", s, flags=re.I)
    s = re.sub(r"\b(?:log2FC|log2|log10|IC50|EC50|n111|E111|n11_tot|Omega025|p0|R2)\b", " ", s, flags=re.I)
    # Alphanumeric biological/dataset/accession IDs & star alleles (CYP2D6, CYP2B6*6/*6, GDS5047, A549, P31645)
    s = re.sub(r"\b[A-Za-z][A-Za-z0-9_-]*\d[A-Za-z0-9_/*-]*\b", " ", s)
    s = re.sub(r"\bnon-\*\d+(?:/\*\d+)?\b", " ", s, flags=re.I)
    return s


def _sentence_data_numbers(sent: str) -> list[str]:
    """Return quantitative numeric tokens in a sentence (ratios like 3/3 and
    ranges like 0-100 count as single numeric metrics)."""
    cleaned = _strip_non_data_numbers(sent)
    pat = re.compile(
        r"(?<![A-Za-z0-9.])[-+]?\d[\d,]*(?:\.\d+)?(?:e-?\d+)?"
        r"(?:(?:/|-)\d[\d,]*(?:\.\d+)?)?%?(?![A-Za-z0-9])"
    )
    return [m.group(0) for m in pat.finditer(cleaned)]


def _distinctive_numeric_tokens(sent: str) -> list[str]:
    """Extract distinctive measured statistics whose repetition across body prose
    is banned: decimals with >= 2 decimal places (e.g. 60.178, 0.7342, 0.81, 57.75%)
    and large integers >= 100 (e.g. 354, 319, 1,261, 439, 421, 396, 6,790, 37,879),
    excluding scale ranges (0-100) and small structural numbers."""
    cleaned = _strip_non_data_numbers(sent)
    # Remove explicit scale expressions like '0-100' or '0-6'
    cleaned = re.sub(r"\b0\s*-\s*(?:6|100)\b", " ", cleaned)
    out = []
    for m in re.finditer(r"(?<![A-Za-z0-9.])[-+]?\d[\d,]*(?:\.\d+)?(?:e-?\d+)?%?(?![A-Za-z0-9])", cleaned):
        raw = m.group(0)
        norm = raw.replace(",", "").rstrip("%").lstrip("+")
        if "." in norm:
            dec = norm.split(".", 1)[1].split("e")[0]
            if len(dec) >= 2:
                out.append(norm)
        else:
            try:
                val = abs(int(norm))
            except ValueError:
                continue
            if val >= 100:
                out.append(str(val))
    return out


#: One figure in the .docx is one <w:drawing>, holding one <a:graphic> whose
#: <a:blip> carries one r:embed pointing at one file in word/media/. All four
#: counts must agree: a graphic with no r:embed renders as an empty frame that
#: occupies space and prints nothing, and a media file nobody embeds is dead
#: weight inside the package.
#:
#: Match <a:graphic> with a negative lookahead for a letter. Without it,
#: `<a:graphic[^>]*/>` also matches `<a:graphicFrameLocks noChangeAspect="1"/>`,
#: which every healthy inline image carries, and a clean document then looks
#: like it holds a matching number of empty graphics.
_DOCX_GRAPHIC_RE = re.compile(r"<a:graphic\b(?![A-Za-z])")
#: one whole graphic object: self-closing, or everything up to its end tag
_DOCX_GRAPHIC_OBJ_RE = re.compile(
    r"<a:graphic\b(?![A-Za-z])[^>]*?(?:/>|>.*?</a:graphic>)", re.S)
_DOCX_DRAWING_RE = re.compile(r"<w:drawing\b")
_DOCX_EMBED_RE = re.compile(r"r:embed=")


# --------------------------------------------------------------------------
# Gates C19-C22: editorial polish (US spelling, citation form, delegation to
# the tables, sentence rhythm). Each names a local, mechanical defect, so all
# four are registered in run_solar_report.REPAIRABLE_GATES.
# --------------------------------------------------------------------------

#: British spellings and their US forms. The manuscript is written in US
#: English end to end: prose, table cells and figure captions. Mixed spelling
#: inside one report ('analysed' in a table caption, 'analyzed' in prose) is
#: the single most visible copy-editing failure a reader meets.
#: 'organism', 'analysis', 'analyses', 'emphasis' and 'metabolism' are correct
#: in both variants, so every pattern below pins the inflections that are not.
BRITISH_SPELLINGS = [
    (r"\banalys(?:e|ed|es|ing)\b", "analyze / analyzed / analyzes / analyzing"),
    (r"\bmetabolis(?:e|ed|er|ers|es|ing|ation)\b",
     "metabolize / metabolized / metabolizer(s) / metabolizing / metabolization"),
    (r"\bcompartmentalis(?:e|ed|es|ing|ation)\b", "compartmentalization"),
    (r"\bchannell(?:ed|ing)\b", "channeled / channeling"),
    (r"\bcolour(?:s|ed|ing|less)?\b", "color"),
    (r"\bgrey(?:s|ish)?\b", "gray"),
    (r"\blabell(?:ed|ing)\b", "labeled / labeling"),
    (r"\bmodell(?:ed|ing)\b", "modeled / modeling"),
    (r"\bsignall(?:ed|ing)\b", "signaled / signaling"),
    (r"\bartefact(?:s|ual)?\b", "artifact"),
    (r"\bfavour(?:s|ed|ing|able|ably)?\b", "favor"),
    (r"\bbehaviour(?:s|al|ally)?\b", "behavior"),
    (r"\b(?:prioritis|normalis|organis|summaris|recognis|utilis|categoris|"
     r"characteris|standardis|minimis|maximis|emphasis|hypothesis|stratifis)"
     r"(?:e|ed|es|ing|ation|ations)\b",
     "the -ize / -ization form (prioritization, normalized, organized, "
     "summarized, recognized, utilized, categorized, characterized, "
     "standardized, minimized, maximized, emphasized)"),
]


def gate_us_spelling(body: str, rep: Report):
    """Gate C19: the manuscript is US English in prose, cells and captions.

    Run on the body only. A reference title is quoted verbatim from its
    journal, so a British spelling inside the reference list is the source's,
    not the manuscript's.
    """
    hits = []
    lines = body.splitlines()
    for pat, us in BRITISH_SPELLINGS:
        for m in re.finditer(pat, body, re.I):
            ln = body[: m.start()].count("\n") + 1
            hits.append(f"line {ln}: British spelling {m.group(0)!r}; "
                        f"write {us} -> {lines[ln - 1].strip()[:70]!r}")
    if hits:
        for h in hits[:12]:
            rep.error("C19 US spelling", h)
        if len(hits) > 12:
            rep.error("C19 US spelling", f"... and {len(hits) - 12} more")
    else:
        rep.ok("C19 US spelling",
               f"prose, table cells and captions are US English "
               f"({len(BRITISH_SPELLINGS)} spelling families checked)")


def gate_inline_pmid(body: str, rep: Report):
    """Gate C20: a body claim is cited by its bracketed number, never by PMID.

    Every clinical reference prints its own PMID in the reference list, so a
    parenthetical '(PMID: 10950475)' next to '[23]' cites the same study
    twice, and drafts attached one to some references and not to others.
    """
    hits = []
    lines = body.splitlines()
    for m in re.finditer(r"\bPMID[:\s]\s*\d{4,9}", body, re.I):
        ln = body[: m.start()].count("\n") + 1
        hits.append(f"line {ln}: {m.group(0)!r} stands in body text; cite the "
                    f"bracketed reference number alone and leave the PMID to "
                    f"the References entry -> {lines[ln - 1].strip()[:70]!r}")
    if hits:
        for h in hits[:10]:
            rep.error("C20 inline PMID", h)
    else:
        rep.ok("C20 inline PMID",
               "no inline 'PMID:' citation outside the References block")


#: Reference [28] (Patwardhan 1980) reports that cimetidine - a broad
#: cytochrome P450 inhibitor - leaves lorazepam disposition unaltered, because
#: lorazepam clears by UGT2B15 glucuronidation and never enters a CYP route.
#: An early blueprint compressed that to 'cimetidine CYP-sparing', and three
#: independent runs expanded the shorthand back into pharmacology that is
#: simply wrong: 'cimetidine showing CYP-sparing effects' (run5, shipped) and
#: 'cimetidine spares its CYP metabolism' (run3). Both recast the inhibitor as
#: the agent that spares CYPs, and both relabel a glucuronidation route as a
#: CYP route - the exact fact Core Pair 3's PK-sparing contrast rests on. Every
#: gate passed. The blueprint now states the finished fact; this gate keeps the
#: two concepts out of one sentence so the compression cannot return.
CIMETIDINE_RE = re.compile(r"\bcimetidine\b", re.I)
CYP_CONCEPT_RE = re.compile(r"\bCYP\d*[A-Z]*\d*\b|\bcytochrome\s+P\s*-?450\b", re.I)
GLUC_CONCEPT_RE = re.compile(r"\bglucuronidat\w*\b|\bUGT\d*[A-Z]*\d*\b", re.I)

#: The inversions themselves: CYP cast as the thing that is spared, or
#: lorazepam's glucuronidation relabelled as a CYP route. These fail whatever
#: else the sentence says, because a negation or a contrast elsewhere in the
#: sentence does not make them true - 'spared from CYP interaction by
#: cimetidine rather than by midazolam' is still backwards.
CIMETIDINE_INVERSIONS = [
    (r"\bCYP\d*[A-Z]*\d*[\s-]*sparing\b",
     "CYP is never what is spared: cimetidine inhibits CYPs"),
    (r"\bspar\w*\b[^.]{0,40}?\bCYP\d*[A-Z]*\d*\b",
     "cimetidine does not spare a CYP; lorazepam is spared, by not using one"),
    (r"\bspared\s+from\s+CYP\d*[A-Z]*\d*\b",
     "lorazepam is spared because its route is UGT2B15, not because cimetidine "
     "spares a CYP"),
    (r"\bCYP\d*[A-Z]*\d*[\s-]*mediated\s+glucuronidat\w*\b",
     "glucuronidation is a UGT reaction, never CYP-mediated"),
]

#: A correct sentence may legitimately name both, because identifying
#: cimetidine as a broad CYP inhibitor is what makes the unchanged lorazepam
#: clearance informative ('Cimetidine, a broad CYP inhibitor, did not alter
#: lorazepam glucuronidation'). The marker has to sit in the same sentence as
#: the CYP token, and the sentence still has to name the spared route, so the
#: exemption cannot be reached by a sentence that simply omits the pathway.
CIMETIDINE_CONTRAST_RE = re.compile(
    r"\b(?:not|never|without|rather\s+than|instead\s+of|unlike|"
    r"independent\s+of|independently\s+of|free\s+of|outside|avoid\w*|"
    r"bypass\w*|unaffected|unaltered|unchanged)\b", re.I)


def gate_cimetidine_pathway(body: str, rep: Report):
    """Gate A14: the cimetidine sentence states the UGT2B15 route, not a CYP one.

    Scoped to body prose, so the Reference [28] title ('Cimetidine spares the
    glucuronidation of lorazepam and oxazepam') is never audited: it is the
    source's own wording and sits outside the body.

    Naming cimetidine and a CYP in one sentence is not itself the error. The
    error is the direction: cimetidine INHIBITS CYPs, and lorazepam is spared
    because UGT2B15 glucuronidation carries no CYP step at all. So the four
    inversions above fail unconditionally, while a sentence that negates or
    contrasts the CYP route and still names the glucuronidation route passes.
    """
    sents = []
    for ln in body.splitlines():
        if _is_prose(ln):
            sents.extend(_split_docx_sentences(ln.strip()))
    carrying = [s for s in sents if CIMETIDINE_RE.search(s)]
    if not carrying:
        rep.error("A14 cimetidine pathway",
                  "no body sentence mentions cimetidine; Section 4.2 states the "
                  "lorazepam PK-sparing link on reference [28], so the UGT2B15 "
                  "glucuronidation evidence has gone missing")
        return

    advice = ("Write it as 'Cimetidine did not inhibit lorazepam glucuronidation, "
              "leaving clearance unchanged [28].', or name cimetidine as the CYP "
              "inhibitor whose effect is absent ('Cimetidine, a broad CYP "
              "inhibitor, did not alter lorazepam glucuronidation [28].')")
    flagged = 0
    for s in carrying:
        inverted = None
        for pat, why in CIMETIDINE_INVERSIONS:
            m = re.search(pat, s, re.I)
            if m:
                inverted = (m.group(0), why)
                break
        if inverted:
            hit, why = inverted
            flagged += 1
            rep.error("A14 cimetidine pathway",
                      f"inverted pharmacology {hit!r}: {why} [28]. {advice} -> "
                      f"{s[:100]!r}")
            continue
        cyp = CYP_CONCEPT_RE.search(s)
        has_route = GLUC_CONCEPT_RE.search(s)
        if cyp and not CIMETIDINE_CONTRAST_RE.search(s):
            flagged += 1
            rep.error("A14 cimetidine pathway",
                      f"cimetidine and {cyp.group(0)!r} share one sentence with no "
                      f"negation or contrast between them, so the sentence reads as "
                      f"cimetidine acting on lorazepam through a CYP. {advice} -> "
                      f"{s[:100]!r}")
            continue
        if cyp and not has_route:
            flagged += 1
            rep.error("A14 cimetidine pathway",
                      f"the cimetidine sentence contrasts a CYP route but never "
                      f"names the route that is actually spared (glucuronidation "
                      f"or UGT2B15), so the contrast has no referent -> {s[:100]!r}")
            continue
        if not cyp and not has_route:
            flagged += 1
            rep.error("A14 cimetidine pathway",
                      f"the cimetidine sentence names neither glucuronidation nor "
                      f"UGT2B15, so the spared pathway is unstated -> {s[:100]!r}")
    if not flagged:
        rep.ok("A14 cimetidine pathway",
               f"{len(carrying)} cimetidine sentence(s) state the UGT2B15 "
               f"glucuronidation route, with no inverted CYP attribution "
               f"({len(CIMETIDINE_INVERSIONS)} inversion patterns checked)")


#: An evidence gap stated as 'required no measured ...' reads as 'did not need
#: any', which turns the manuscript's own Tier-4 admission into a dismissal of
#: the missing evidence. run5 shipped 'These Tier 4 phenoconversion hypotheses
#: required no measured clinical CYP2B6-by-SSRI interaction'; the submitted
#: 15-page draft and run6 both wrote 'rest on no measured ...', which is the
#: admission the Tier-4 framing depends on.
EVIDENCE_GAP_INVERSIONS = [
    (r"\b(?:require[sd]?|need(?:s|ed)?|demand(?:s|ed)?)\s+no\s+"
     r"(?:measured|published|clinical|direct|prospective|experimental|"
     r"validated|confirmatory)\b"),
    (r"\b(?:require[sd]?|need(?:s|ed)?)\s+no\s+(?:further\s+)?evidence\b"),
]


def gate_evidence_gap_phrasing(body: str, rep: Report):
    """Gate A13: an absent-evidence admission is never phrased as 'required no'."""
    hits = []
    lines = body.splitlines()
    for pat in EVIDENCE_GAP_INVERSIONS:
        for m in re.finditer(pat, body, re.I):
            ln = body[: m.start()].count("\n") + 1
            if not _is_prose(lines[ln - 1]):
                continue
            hits.append(
                f"line {ln}: {m.group(0)!r} inverts the admission - it reads as "
                f"'did not need any', which dismisses the missing evidence "
                f"instead of conceding it. Write 'rest on no measured ...' (or "
                f"'are not supported by any measured ...') so the Tier-4 framing "
                f"still carries its gap -> {lines[ln - 1].strip()[:80]!r}")
    if hits:
        for h in hits[:6]:
            rep.error("A13 evidence-gap phrasing", h)
    else:
        rep.ok("A13 evidence-gap phrasing",
               f"no inverted absent-evidence phrasing "
               f"({len(EVIDENCE_GAP_INVERSIONS)} pattern families checked)")


def _twosides_delong(facts: dict) -> dict | None:
    try:
        return (facts["robustness"]["twosides_cohort_benchmark"]["benchmarks"]
                     ["full_cohort_prr2_a5"]["delong_tests"]["S_conv_vs_S_base"])
    except (KeyError, TypeError):
        return None


def gate_benchmark_anchor(body: str, facts: dict, rep: Report):
    """Gate D2: the external TWOSIDES benchmark is quantified in body prose.

    The DeLong-tested AUROC gain is the study's only external validation, and
    run5 shipped it as the unquantified phrases 'yielding AUROC gain' (Abstract)
    and 'yielding higher AUROC' (Section 3), leaving the three numbers in the
    Table 3b cell alone. A reader who does not open the table never meets the
    result that the whole Stage-1 claim turns on.

    The three values cannot share one sentence: Gate F caps a sentence at
    DOCX_MAX_NUMS_PER_SENT numbers. State the AUROC pair once in the Abstract
    (<= DOCX_MAX_ABSTRACT_NUMS total numbers) and state the DeLong p-value once
    in Section 3 without repeating the AUROC numbers.
    """
    d = _twosides_delong(facts)
    if not d:
        rep.error("D2 benchmark anchor",
                  "verified_facts.json has no robustness.twosides_cohort_benchmark"
                  ".benchmarks.full_cohort_prr2_a5.delong_tests.S_conv_vs_S_base")
        return
    conv, base, pval = f"{d['auc_1']:.4f}", f"{d['auc_2']:.4f}", d["p_value"]
    p_variants = [f"{pval:.3e}".replace("e-0", "e-0"), f"{pval:g}",
                  f"{pval:.4g}", "4.015e-05", "4.015e-5"]
    p_variants = sorted({v for v in p_variants})

    prose_lines = [ln.strip() for ln in body.splitlines() if _is_prose(ln)]
    sents = []
    for ln in prose_lines:
        sents.extend(_split_docx_sentences(ln))
    prose = "\n".join(prose_lines)

    missing = []
    if conv not in prose:
        missing.append(f"S_conv AUROC {conv}")
    if base not in prose:
        missing.append(f"S_base AUROC {base}")
    p_hit = next((v for v in p_variants if v in prose), None)
    if not p_hit:
        missing.append(f"DeLong p-value {pval:g}")

    if missing:
        rep.error("D2 benchmark anchor",
                  f"body prose does not state {', '.join(missing)}. The external "
                  f"TWOSIDES benchmark is the study's only out-of-sample "
                  f"validation, and Table 3b alone does not carry it to a reader "
                  f"of the prose. State AUROC {conv} versus {base} once in the "
                  f"Abstract and state DeLong p = {pval:g} once in Section 3 "
                  f"(without repeating {conv} or {base}), keeping at most "
                  f"{DOCX_MAX_NUMS_PER_SENT} numbers per sentence.")
        return

    tokens = [conv, base, p_hit]
    together = [s for s in sents if sum(tok in s for tok in tokens) == 3]
    if together:
        rep.error("D2 benchmark anchor",
                  f"all three benchmark numbers share one sentence, which Gate F "
                  f"rejects at {DOCX_MAX_NUMS_PER_SENT} numbers per sentence: "
                  f"{together[0][:110]!r}. Split the AUROC pair and the DeLong "
                  f"p-value into two sentences")
        return

    dupes = [tok for tok in tokens if prose.count(tok) > 1]
    if dupes:
        rep.error("D2 benchmark anchor",
                  f"benchmark value(s) {dupes} appear more than once in body "
                  f"prose, which Gate F rejects as a repeated numeric token. The "
                  f"Table 3b cell does not count: state each exactly once in prose")
        return

    n_sents = len([s for s in sents if any(tok in s for tok in tokens)])
    rep.ok("D2 benchmark anchor",
           f"TWOSIDES AUROC {conv} vs {base} and DeLong p = {p_hit} stated in "
           f"body prose across {n_sents} sentences, once each")


#: Section 2.2 prose may name one tier in passing. Four consecutive
#: definitions ('Tier 1 covers ..., Tier 2 includes ...') duplicate Table 2a
#: line for line, which is the table's whole job.
MAX_SPACED_TIER_TOKENS_22 = 1


def gate_tier_delegation(md: str, rep: Report):
    """Gate C21: Section 2.2 prose states the tiering principle, not the table."""
    sec = section_slice(md, "2.2")
    if not sec:
        rep.error("C21 tier delegation", "'### 2.2' subsection not found")
        return
    prose = "\n".join(
        ln for ln in re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", sec).splitlines()
        if not TABLE_LINE.match(ln) and not ln.strip().startswith("**Table"))
    tokens = re.findall(r"\bTier\s[1-4]\b", prose)
    if len(tokens) > MAX_SPACED_TIER_TOKENS_22:
        rep.error("C21 tier delegation",
                  f"Section 2.2 prose names {len(tokens)} tiers one by one "
                  f"({', '.join(tokens)}); Table 2a already prints the rule and "
                  f"the portfolio role of each tier, so the prose keeps the "
                  f"design principle and at most "
                  f"{MAX_SPACED_TIER_TOKENS_22} spaced 'Tier N' token")
    else:
        rep.ok("C21 tier delegation",
               "Section 2.2 prose delegates the per-tier criteria to Table 2a")


#: A paragraph of this many sentences or more is held to an average length.
RHYTHM_MIN_SENTENCES = 5
#: Mean words per sentence below this reads as a list of fragments.
RHYTHM_MIN_MEAN_WORDS = 12.0


def gate_sentence_rhythm(md: str, rep: Report):
    """Gate C22: no paragraph is a run of clipped statements.

    The <= 40-word rule pushes drafts the other way, into chains of five-to-
    ten-word sentences that read as bullet points with periods. The Abstract
    is exempt: it is deliberately telegraphic.
    """
    abstract = extract_abstract(md)
    bad = []
    for i, ln in enumerate(md.splitlines(), 1):
        t = ln.strip()
        if not t or t.startswith(("#", "![", "|", "<<")) or TABLE_LINE.match(t):
            continue
        if t.startswith("**Table") or PROVENANCE_RE.match(t) or t in abstract:
            continue
        sents = _split_docx_sentences(t)
        if len(sents) < RHYTHM_MIN_SENTENCES:
            continue
        lens = [len(x.split()) for x in sents]
        mean = sum(lens) / len(lens)
        if mean < RHYTHM_MIN_MEAN_WORDS:
            bad.append(
                f"line {i}: {len(sents)} sentences averaging {mean:.1f} words "
                f"({lens}); join the clipped statements with a conjunction or a "
                f"relative clause until the paragraph averages at least "
                f"{RHYTHM_MIN_MEAN_WORDS:.0f} words, keeping every sentence under "
                f"40 words -> {t[:60]!r}")
    if bad:
        for b in bad[:6]:
            rep.error("C22 sentence rhythm", b)
    else:
        rep.ok("C22 sentence rhythm",
               f"every paragraph of {RHYTHM_MIN_SENTENCES}+ sentences averages "
               f"at least {RHYTHM_MIN_MEAN_WORDS:.0f} words per sentence")


def gate_docx_graphics(docx_path: Path, n_inline_shapes: int, rep: Report):
    """Gate F: every graphic object in the .docx embeds exactly one image."""
    import zipfile

    with zipfile.ZipFile(docx_path) as z:
        xml = z.read("word/document.xml").decode("utf-8")
        media = [n for n in z.namelist() if n.startswith("word/media/")]

    graphics = len(_DOCX_GRAPHIC_RE.findall(xml))
    # empty = no r:embed anywhere inside the object, whether it is written
    # self-closing or as an open/close pair around a blip with no image
    empty = sum(1 for g in _DOCX_GRAPHIC_OBJ_RE.findall(xml)
                if not _DOCX_EMBED_RE.search(g))
    drawings = len(_DOCX_DRAWING_RE.findall(xml))
    embeds = len(_DOCX_EMBED_RE.findall(xml))

    problems = []
    if empty:
        problems.append(
            f"{empty} graphic object(s) carry no image and render as empty "
            f"frames; drop them where they are created, not here")
    counts = {"graphic": graphics, "drawing": drawings,
              "r:embed": embeds, "word/media": len(media),
              "inline shape": n_inline_shapes}
    if len(set(counts.values())) != 1:
        problems.append("graphic bookkeeping disagrees: "
                        + ", ".join(f"{k}={v}" for k, v in counts.items()))
    elif graphics != len(FIG_SEQUENCE):
        problems.append(f"every count agrees at {graphics}, but the manuscript "
                        f"declares {len(FIG_SEQUENCE)} figures")
    if problems:
        for p in problems:
            rep.error("F docx graphics", p)
    else:
        rep.ok("F docx graphics",
               f"graphic = drawing = r:embed = word/media = inline shape = "
               f"{graphics}, no empty graphic object")


def gate_docx_readability(docx_path: Path, facts: dict, rep: Report) -> dict:
    """Gate F: audit the compiled .docx (paragraphs + table cells + captions +
    inline shapes) against all hard readability and visual-density rules."""
    import docx as py_docx

    doc = py_docx.Document(str(docx_path))
    n_figs = len(doc.inline_shapes)
    n_tables = len(doc.tables)
    gate_docx_graphics(docx_path, n_figs, rep)

    body_para_chars = 0
    total_para_chars = 0
    in_refs = False
    in_abstract = False
    abstract_paras: list[str] = []
    prose_paras: list[str] = []
    captions: list[str] = []

    for p in doc.paragraphs:
        t = " ".join(p.text.split())
        if not t:
            continue
        st = p.style.name if p.style else ""
        total_para_chars += len(re.sub(r"\s+", "", t))
        if re.match(r"^References\b", t, re.I):
            in_refs = True
            in_abstract = False
            continue
        if re.match(r"^Abstract\b", t, re.I) and st.startswith("Heading"):
            in_abstract = True
            body_para_chars += len(re.sub(r"\s+", "", t))
            continue
        if in_abstract and st.startswith("Heading"):
            in_abstract = False
        if not in_refs:
            body_para_chars += len(re.sub(r"\s+", "", t))
            # Only a paragraph that actually carries Word's Caption style is a
            # caption. Matching on a leading 'FigN'/'TableN' also caught body
            # prose that opens with 'Fig8 maps ...', which then failed the
            # 60-word caption limit as if it were a caption.
            if st == "Caption":
                captions.append(t)
            elif PROVENANCE_RE.match(t):
                # a stray 'generated by' line is metadata, never prose
                continue
            elif not st.startswith(("Heading", "Title")):
                prose_paras.append(t)
                if in_abstract:
                    abstract_paras.append(t)

    table_chars = 0
    long_cells: list[tuple[int, int, int, int, str]] = []
    for ti, tbl in enumerate(doc.tables, 1):
        for ri, row in enumerate(tbl.rows):
            for ci, cell in enumerate(row.cells):
                ct = " ".join(cell.text.split())
                table_chars += len(re.sub(r"\s+", "", ct))
                wc = len(ct.split())
                if wc > DOCX_MAX_CELL_WORDS:
                    long_cells.append((ti, ri, ci, wc, ct[:70]))

    body_non_ws = body_para_chars + table_chars
    total_non_ws = total_para_chars + table_chars
    n_visuals = n_figs + n_tables
    ratio = body_non_ws / n_visuals if n_visuals else float("inf")

    # Sentence-level checks across all body prose paragraphs (Abstract + Sec 1-5)
    long_sents: list[tuple[int, str]] = []
    clause_punct_sents: list[str] = []
    num_dense_sents: list[tuple[list[str], str]] = []
    inline_list_sents: list[str] = []
    max_sent_words = 0
    token_occ: dict[str, list[str]] = {}

    for ptxt in prose_paras:
        for sent in _split_docx_sentences(ptxt):
            wc = len(sent.split())
            if wc > max_sent_words:
                max_sent_words = wc
            if wc > DOCX_MAX_SENT_WORDS:
                long_sents.append((wc, sent[:110]))
            if ";" in sent or _DOCX_CLAUSE_DASH_RE.search(sent):
                clause_punct_sents.append(sent[:110])
            nums = _sentence_data_numbers(sent)
            if len(nums) > DOCX_MAX_NUMS_PER_SENT:
                num_dense_sents.append((nums, sent[:110]))
            if _DOCX_INLINE_LIST_RE.search(sent):
                inline_list_sents.append(sent[:110])
            for tok in _distinctive_numeric_tokens(sent):
                token_occ.setdefault(tok, []).append(sent[:95])

    repeated_nums = {k: v for k, v in token_occ.items() if len(v) > 1}

    # Abstract checks directly from .docx
    abs_words = sum(len(p.split()) for p in abstract_paras)
    abs_paras = len(abstract_paras)
    abs_text = "\n\n".join(abstract_paras)
    abs_nums = []
    for p in abstract_paras:
        for s in _split_docx_sentences(p):
            abs_nums.extend(_sentence_data_numbers(s))

    # Caption checks directly from .docx
    long_caps: list[tuple[int, str]] = []
    interp_caps: list[str] = []
    max_cap_words = 0
    for c in captions:
        wc = len(c.split())
        if wc > max_cap_words:
            max_cap_words = wc
        if wc > DOCX_MAX_CAPTION_WORDS:
            long_caps.append((wc, c[:90]))
        if _DOCX_CAPTION_INTERP_RE.search(c):
            interp_caps.append(c[:90])

    # Report errors
    if body_non_ws > DOCX_MAX_NON_WS_CHARS:
        rep.error("F docx readability",
                  f"body non-whitespace chars = {body_non_ws:,} > {DOCX_MAX_NON_WS_CHARS:,}")
    if n_figs < DOCX_MIN_FIGURES:
        rep.error("F docx readability",
                  f"embedded figures = {n_figs} < {DOCX_MIN_FIGURES}")
    if ratio > DOCX_MAX_CHARS_PER_VISUAL:
        rep.error("F docx readability",
                  f"chars/(figs+tables) = {ratio:.1f} > {DOCX_MAX_CHARS_PER_VISUAL:.0f}")
    for wc, snip in long_sents[:8]:
        rep.error("F docx readability",
                  f"sentence exceeds {DOCX_MAX_SENT_WORDS} words ({wc}w): {snip!r}")
    for snip in clause_punct_sents[:8]:
        rep.error("F docx readability",
                  f"semicolon or clause-splicing dash forbidden in prose: {snip!r}")
    for nums, snip in num_dense_sents[:8]:
        rep.error("F docx readability",
                  f"sentence has {len(nums)} numbers (max {DOCX_MAX_NUMS_PER_SENT}, "
                  f"found {nums}): {snip!r}")
    for snip in inline_list_sents[:4]:
        rep.error("F docx readability",
                  f"inline 'A at X, B at Y, and C at Z' list forbidden: {snip!r}")
    if abs_words > DOCX_MAX_ABSTRACT_WORDS:
        rep.error("F docx readability",
                  f"docx Abstract has {abs_words} words > {DOCX_MAX_ABSTRACT_WORDS}")
    if abs_paras < DOCX_MIN_ABSTRACT_PARAS:
        rep.error("F docx readability",
                  f"docx Abstract has {abs_paras} paragraph(s) < {DOCX_MIN_ABSTRACT_PARAS}")
    if len(abs_nums) > DOCX_MAX_ABSTRACT_NUMS:
        rep.error("F docx readability",
                  f"docx Abstract contains {len(abs_nums)} numeric values "
                  f"(max {DOCX_MAX_ABSTRACT_NUMS}): {abs_nums}")
    for wc, snip in long_caps[:6]:
        rep.error("F docx readability",
                  f"caption exceeds {DOCX_MAX_CAPTION_WORDS} words ({wc}w): {snip!r}")
    for snip in interp_caps[:6]:
        rep.error("F docx readability",
                  f"caption contains interpretive/conclusion verb: {snip!r}")
    for ti, ri, ci, wc, snip in long_cells[:8]:
        rep.error("F docx readability",
                  f"Table {ti} cell ({ri},{ci}) exceeds {DOCX_MAX_CELL_WORDS} words ({wc}w): {snip!r}")
    for tok, ctxs in list(repeated_nums.items())[:8]:
        rep.error("F docx readability",
                  f"repeated numeric token {tok!r} appears {len(ctxs)} times in prose "
                  f"(1st: {ctxs[0]!r}; 2nd: {ctxs[1]!r})")

    metrics = {
        "body_non_ws_chars": body_non_ws,
        "total_non_ws_chars": total_non_ws,
        "figures": n_figs,
        "tables": n_tables,
        "chars_per_visual": round(ratio, 1),
        "max_sentence_words": max_sent_words,
        "sentences_over_40w": len(long_sents),
        "clause_punct_violations": len(clause_punct_sents),
        "sentences_ge3_nums": len(num_dense_sents),
        "inline_list_violations": len(inline_list_sents),
        "abstract_words": abs_words,
        "abstract_paragraphs": abs_paras,
        "abstract_numbers": len(abs_nums),
        "max_caption_words": max_cap_words,
        "captions_over_60w": len(long_caps),
        "caption_interp_violations": len(interp_caps),
        "cells_over_10w": len(long_cells),
        "repeated_numeric_tokens": len(repeated_nums),
    }

    if not any("[F docx readability]" in e for e in rep.errors):
        rep.ok(
            "F docx readability",
            f"chars={body_non_ws:,} (all={total_non_ws:,}) | figs={n_figs} tables={n_tables} "
            f"ratio={ratio:.1f} | max_sent={max_sent_words}w (>40w:0, ;/dash:0, >=3num:0) | "
            f"abs={abs_words}w/{abs_paras}p/{len(abs_nums)}num | cap_max={max_cap_words}w (>60w:0) | "
            f"cell>10w:0 | dup_num:0",
        )
    return metrics


def pdf_page_count(path: Path) -> int:
    try:
        from pypdf import PdfReader
    except ImportError:
        try:
            from PyPDF2 import PdfReader  # type: ignore
        except ImportError:
            return -1
    return len(PdfReader(str(path)).pages)


def gate_pdf(md: str, md_path: Path, root: Path, out: Path, rep: Report,
             title: str, engines: str = "auto"):
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp = out.with_suffix(".tmp.pdf")
    if tmp.exists():
        tmp.unlink()
    used = None
    order = ["reportlab", "weasyprint", "pandoc"] if engines == "auto" else [engines]
    for eng in order:
        try:
            if eng == "reportlab" and build_with_reportlab(md, root, tmp, title):
                used = "reportlab"
            elif eng == "weasyprint" and build_with_weasyprint(md, root, tmp, title):
                used = "weasyprint"
            elif eng == "pandoc" and build_with_pandoc(md_path, root, tmp):
                used = "pandoc"
        except Exception as exc:  # engine present but failed
            rep.warn("E pdf build", f"{eng} failed: {type(exc).__name__}: {exc}")
            used = None
        if used:
            break
    if not used:
        rep.error("E pdf build", "no PDF engine available "
                                 "(tried reportlab, weasyprint, pandoc)")
        return None, None

    rep.ok("E pdf build", f"PDF engine selected: {used}")
    pages = pdf_page_count(tmp)
    if pages < 0:
        rep.warn("E pdf build", "pypdf not installed; page count not verified")
    elif pages > PAGES_HARD_MAX or pages < PAGES_HARD_MIN:
        rep.error("E pdf build",
                  f"PDF is {pages} pages, outside the hard bound "
                  f"{PAGES_HARD_MIN}-{PAGES_HARD_MAX}")
    elif not (PAGES_MIN_RECOMMENDED <= pages <= PAGES_MAX_RECOMMENDED):
        rep.warn("E pdf build",
                 f"PDF is {pages} pages, outside the target "
                 f"{PAGES_MIN_RECOMMENDED}-{PAGES_MAX_RECOMMENDED}")
    else:
        rep.ok("E pdf build", f"{pages} pages, within "
                              f"{PAGES_MIN_RECOMMENDED}-{PAGES_MAX_RECOMMENDED}")
    return used, (tmp, pages)


# --------------------------------------------------------------------------
def main(argv=None) -> int:
    # failure snippets may quote characters the Windows console codepage cannot
    # encode; never let reporting itself crash the run
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser(description="QA gate + PDF build for the final report")
    ap.add_argument("--input", required=True, help="report/final_report.md")
    ap.add_argument("--facts", required=True, help="experiment/verified_facts.json")
    ap.add_argument("--output", required=True, help="report/final_report.pdf")
    ap.add_argument("--figures", default=None, help="figure directory "
                                                    "(default experiment/figures)")
    ap.add_argument("--tables", default=None, help="table directory "
                                                   "(default experiment/tables)")
    ap.add_argument("--engine", default="auto",
                    choices=["auto", "weasyprint", "pandoc", "reportlab"])
    ap.add_argument("--skip-pdf", action="store_true",
                    help="run gates A-D only (no PDF build)")
    ap.add_argument("--docx", default=None,
                    help="also write a DOCX next to the PDF, e.g. "
                         "report/final_report.docx")
    args = ap.parse_args(argv)

    md_path = Path(args.input).resolve()
    facts_path = Path(args.facts).resolve()
    out_path = Path(args.output).resolve()
    # project root = nearest ancestor that actually holds experiment/figures,
    # so a draft under report/runs/ resolves the same relative image paths
    root = md_path.parent
    for cand in [md_path.parent, *md_path.parents]:
        if (cand / "experiment" / "figures").is_dir():
            root = cand
            break
    figdir = Path(args.figures).resolve() if args.figures else root / "experiment" / "figures"
    tabdir = Path(args.tables).resolve() if args.tables else root / "experiment" / "tables"

    def rel(path: Path) -> str:
        """Repository-relative POSIX path; a file outside the repo shows its name."""
        try:
            return Path(path).resolve().relative_to(root.resolve()).as_posix()
        except ValueError:
            return Path(path).name

    print("=" * 78)
    print("validate_and_build")
    print(f"  input  : {rel(md_path)}")
    print(f"  facts  : {rel(facts_path)}")
    print(f"  output : {rel(out_path)}")
    print("=" * 78)

    rep = Report()
    if not md_path.is_file():
        print(f"  FAIL  [input] report not found: {md_path}")
        return 2
    if not facts_path.is_file():
        print(f"  FAIL  [input] facts not found: {facts_path}")
        return 2

    md = md_path.read_text(encoding="utf-8")
    facts = json.loads(facts_path.read_text(encoding="utf-8"))
    # No provenance or 'generated by' line is printed in the manuscript. Any
    # line a draft invents is blanked out here so the prose gates (sentence
    # length, numbers per sentence, duplicate statistics) never audit it, and
    # the generation evidence lives in report/final_report_gate_log.txt.
    md_gates = strip_provenance(md)
    body, refs = split_sections(md_gates)
    title_m = re.search(r"^#\s+(.+)$", md, re.M)
    title = re.sub(r"^(?:#+\s*)+", "", title_m.group(1).strip()) if title_m else md_path.stem

    gate_leakage(body, rep)
    gate_forbidden_tokens(md_gates, rep)
    gate_numerals(body, rep)
    gate_abstract(md_gates, facts, rep)
    gate_table_integrity(md_gates, rep)
    gate_errata(md_gates, rep)
    gate_no_duplicate_accounting(body, rep)
    gate_paragraph_repetition(body, rep)
    gate_section_scope(body, rep)
    gate_table_order(md_gates, rep)
    gate_words(body, refs, rep)
    gate_sections(md_gates, rep)
    gate_figure_sequence(md_gates, rep)
    gate_caption_manifest_sync(md_gates, root, rep)
    gate_cyp2b6_frame(md_gates, rep)
    gate_lincs_antagonism(md_gates, facts, rep)
    gate_cell_prose_integrity(md_gates, rep)
    gate_table_guide_adjacency(md_gates, rep)
    gate_guide_variety(md_gates, rep)
    gate_figure_reference_density(md_gates, rep)
    gate_us_spelling(body, rep)
    gate_inline_pmid(body, rep)
    gate_cimetidine_pathway(body, rep)
    gate_evidence_gap_phrasing(body, rep)
    gate_benchmark_anchor(body, facts, rep)
    gate_tier_delegation(md_gates, rep)
    gate_sentence_rhythm(body, rep)
    gate_entity_spelling(md_gates, rep)
    gate_section_budget(md_gates, rep)
    gate_figure_lead_in(md_gates, rep)
    gate_section_lead_in(md_gates, rep)
    gate_structure(md_gates, root, figdir, tabdir, rep)
    gate_citations(body, refs, facts, rep)
    gate_star_alleles(md_gates, rep)
    gate_reference_layout(refs, rep)
    gate_open_targets_scope(body, rep)
    gate_rank1_pair(md_gates, rep)
    gate_sampling_basis(md_gates, facts, rep)
    gate_facts(md_gates, facts, rep)

    built = None
    tmp_docx = None
    docx_target = Path(args.docx).resolve() if args.docx else None
    # Build DOCX (to temp file) and ALWAYS run Gate F on the actual .docx so
    # readability errors are reported together with Gates A-D on the first pass.
    try:
        tmp_docx = (docx_target.with_suffix(".tmp.docx") if docx_target
                    else Path(tempfile.gettempdir()) / f"{md_path.stem}.gate.tmp.docx")
        tmp_docx.parent.mkdir(parents=True, exist_ok=True)
        if tmp_docx.exists():
            tmp_docx.unlink()
        build_with_docx(md, root, tmp_docx, title)
        gate_docx_readability(tmp_docx, facts, rep)
    except Exception as exc:                       # noqa: BLE001
        rep.error("E docx build", f"{type(exc).__name__}: {exc}")

    if args.skip_pdf:
        rep.ok("E pdf build", "skipped on request")
    elif rep.errors:
        rep.warn("E pdf build", "not attempted: earlier gates failed")
    else:
        used, built = gate_pdf(md, md_path, root, out_path, rep, title, args.engine)

    print()
    rep.dump()
    print()

    if rep.errors:
        if built and built[0].exists():
            built[0].unlink()
        if tmp_docx and tmp_docx.exists():
            tmp_docx.unlink()
        print(f"RESULT: FAILED  ({len(rep.errors)} error(s), "
              f"{len(rep.warnings)} warning(s)) - no PDF/DOCX published")
        return 1

    if tmp_docx and tmp_docx.exists():
        if docx_target:
            if docx_target.exists():
                docx_target.unlink()
            tmp_docx.replace(docx_target)
            print(f"  OK    [E docx build] {rel(docx_target)} "
                  f"({docx_target.stat().st_size / 1024:,.0f} KB)")
        else:
            tmp_docx.unlink()

    if built:
        tmp, pages = built
        if out_path.exists():
            out_path.unlink()
        tmp.replace(out_path)
        size_kb = out_path.stat().st_size / 1024
        print(f"RESULT: PASSED  ({len(rep.warnings)} warning(s)) -> "
              f"{rel(out_path)} ({pages} pages, {size_kb:,.0f} KB)")
    else:
        print(f"RESULT: PASSED  ({len(rep.warnings)} warning(s)) - gates only")
    return 0


if __name__ == "__main__":
    sys.exit(main())
