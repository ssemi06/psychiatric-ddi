#!/usr/bin/env python
"""Resynchronise the database provenance aggregates with the ledger.

`data/data_provenance.json` is the ledger: one entry per database, each with its
own `row_count` and `status`. Three artefacts restate that ledger in aggregate
form, and each one drifted when TWOSIDES (27 rows) was added as the 22nd
database after they had been written:

  * experiment/verified_facts.json -> databases.total_rows_retained and the
    four database counts
  * experiment/tables/table1_incb_database_provenance.md -> its "1a. Databases
    queried" header line
  * any `limitations` entry that spelled the count inline as "21/21 databases"

`verify_experiment_outputs.py` asserts that the aggregates equal the ledger, so
the drift surfaced as two failing checks (`total rows retained matches the
provenance ledger`, `table1 carries the attempted/ok/unavailable DB counts`).

This script recomputes every aggregate FROM the ledger and rewrites only the
header line of table1, leaving the per-database rows of that file untouched. It
is deterministic and makes no network call, unlike
`lock_clinical_pmids_and_bindingdb.py`, which also refetches eight PubMed
records and rewrites the whole of table1. Run this one whenever the ledger
changes; run that one only when the clinical literature lock needs refreshing.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FACTS = ROOT / "experiment" / "verified_facts.json"
PROV = ROOT / "data" / "data_provenance.json"
TABLE1 = ROOT / "experiment" / "tables" / "table1_incb_database_provenance.md"

#: "21/21 databases usable", "attempted 21", ... any inline restatement of the
#: database count inside a prose string that the ledger alone should decide.
_INLINE_COUNT_RE = re.compile(r"\b(\d{1,3})\s*/\s*(\d{1,3})\s+databases\b")

_HEADER_RE = re.compile(
    r"^Databases attempted: \*\*\d+\*\* \| returned usable data: \*\*\d+\*\* \| "
    r"unavailable: \*\*\d+\*\* \([^)]*\) \| total rows retained: \*\*\d+\*\*$",
    re.M)


def main() -> None:
    facts = json.loads(FACTS.read_text(encoding="utf-8"))
    prov = json.loads(PROV.read_text(encoding="utf-8"))
    dbs = prov["databases"]

    attempted = len(dbs)
    ok = sum(1 for v in dbs.values() if v["status"] == "ok")
    unavailable = {k: v for k, v in dbs.items() if v["status"] != "ok"}
    total_rows = int(sum(int(v["row_count"]) for v in dbs.values()))

    dbf = facts["databases"]
    before = (dbf.get("n_databases_total_attempted"), dbf.get("n_databases_ok"),
              dbf.get("n_databases_unavailable"), dbf.get("total_rows_retained"))

    dbf["n_databases"] = attempted
    dbf["n_databases_total_attempted"] = attempted
    dbf["n_databases_ok"] = ok
    dbf["n_databases_unavailable"] = len(unavailable)
    dbf["total_rows_retained"] = total_rows
    dbf["provenance"] = dbs
    dbf["unavailable"] = {
        k: {"status": v["status"], "note": v.get("note", ""),
            "official_fallback_source": v.get("official_fallback_source", "")}
        for k, v in unavailable.items()}

    # Inline "N/N databases" inside prose strings must follow the ledger too.
    fixed_inline = [0]

    def _retune(text: str) -> str:
        def sub(m: re.Match) -> str:
            if (int(m.group(1)), int(m.group(2))) == (ok, attempted):
                return m.group(0)
            fixed_inline[0] += 1
            return f"{ok}/{attempted} databases"

        return _INLINE_COUNT_RE.sub(sub, text)

    for key in ("limitations", "caveats"):
        if isinstance(facts.get(key), list):
            facts[key] = [_retune(x) if isinstance(x, str) else x
                          for x in facts[key]]
    if isinstance(dbf.get("bindingdb_substitution"), str):
        dbf["bindingdb_substitution"] = _retune(dbf["bindingdb_substitution"])

    FACTS.write_text(json.dumps(facts, ensure_ascii=False, indent=2) + "\n",
                     encoding="utf-8")

    header = (f"Databases attempted: **{attempted}** | "
              f"returned usable data: **{ok}** | "
              f"unavailable: **{len(unavailable)}** "
              f"({', '.join(unavailable) or 'none'}) | "
              f"total rows retained: **{total_rows}**")
    t1 = TABLE1.read_text(encoding="utf-8")
    t1_new, n = _HEADER_RE.subn(lambda _m: header, t1, count=1)
    if n != 1:
        raise SystemExit(f"{TABLE1}: expected exactly 1 summary header line, found {n}")
    t1_new = _retune(t1_new)
    TABLE1.write_text(t1_new, encoding="utf-8")

    print(f"ledger: {attempted} databases, {ok} ok, {len(unavailable)} unavailable, "
          f"{total_rows:,} rows")
    print(f"verified_facts.json: {before} -> "
          f"({attempted}, {ok}, {len(unavailable)}, {total_rows})")
    print(f"table1 header rewritten; {fixed_inline[0]} inline count(s) retuned")


if __name__ == "__main__":
    main()
