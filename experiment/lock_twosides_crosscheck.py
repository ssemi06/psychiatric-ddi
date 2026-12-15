#!/usr/bin/env python
"""Lock the TWOSIDES external cross-check for the three core pairs.

Section 4.4 reports openFDA FAERS disproportionality computed in this project.
TWOSIDES (Tatonetti Lab, nSIDES release) mines the same source - FAERS - but
with a propensity-score-matched control group instead of the whole database as
the comparator, so its PRR is an independently constructed estimate of the
same quantity. Agreeing with it is a real external check; disagreeing with it
is informative too, and either way nothing here is inferred.

The published table is a 388 MB xz-compressed CSV. It is streamed and filtered
on the fly for the three core pairs, so no multi-gigabyte artefact is written:
only the matching rows are saved under data/processed/.

Output: data/processed/twosides_*.csv + *_metadata.json, and the `twosides` block of
experiment/verified_facts.json.
"""
from __future__ import annotations

import csv
import io
import json
import lzma
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROC = ROOT / "data" / "processed"
FACTS = ROOT / "experiment" / "verified_facts.json"

URL = ("http://tatonettilab-resources.s3-us-west-1.amazonaws.com/"
       "nsides/TWOSIDES.csv.xz")

#: the three core pairs, as RxNorm concept names are spelled in TWOSIDES
def _portfolio_pairs() -> dict:
    """The three shipped portfolio pairs, read from the scored run.

    Hard-coding them here is how the external cross-check quietly ends up
    validating a pair the report no longer ships.
    """
    src = Path(__file__).resolve().parent / "integration_results.json"
    port = json.loads(src.read_text(encoding="utf-8"))["portfolio"]
    out = {}
    for k in ("focus_pair_2", "focus_pair_1", "comparator_3"):
        if k in port:
            a, b = port[k]["drug_a"], port[k]["drug_b"]
            out[frozenset({a.lower(), b.lower()})] = f"{a} + {b}"
    return out


PAIRS = _portfolio_pairs()
DRUGS = {d for p in PAIRS for d in p}

#: the three Stage-2 endpoints, matched on the MedDRA term text
ENDPOINTS = {
    "respiratory depression": ("respiratory depression", "respiratory arrest",
                               "hypoventilation", "respiratory failure",
                               "respiratory rate decreased", "apnoea"),
    "QT prolongation": ("electrocardiogram qt prolonged", "long qt syndrome",
                        "torsade de pointes", "qt prolongation"),
    "serotonin syndrome": ("serotonin syndrome", "serotonin toxicity"),
}


def endpoint_of(term: str) -> str | None:
    t = term.strip().lower()
    for name, variants in ENDPOINTS.items():
        if t in variants:
            return name
    return None


def main() -> int:
    PROC.mkdir(parents=True, exist_ok=True)
    started = time.time()
    print(f"streaming {URL}", flush=True)
    req = urllib.request.Request(URL, headers={"User-Agent": "research-script/1.0"})
    rows_all: list[dict] = []
    n_read = 0
    with urllib.request.urlopen(req, timeout=120) as resp:
        with lzma.open(resp, "rt", encoding="utf-8", errors="replace") as fh:
            reader = csv.reader(fh)
            header = next(reader)
            for rec in reader:
                n_read += 1
                if n_read % 5_000_000 == 0:
                    print(f"  {n_read:,} rows scanned "
                          f"({time.time() - started:.0f}s)", flush=True)
                if len(rec) < 9:
                    continue
                d1, d2 = rec[1].strip().lower(), rec[3].strip().lower()
                if d1 not in DRUGS or d2 not in DRUGS:
                    continue
                key = frozenset({d1, d2})
                if key not in PAIRS:
                    continue
                rows_all.append(dict(zip(header, rec)))
    print(f"scanned {n_read:,} rows in {time.time() - started:.0f}s; "
          f"{len(rows_all)} rows match the three pairs", flush=True)

    # full per-pair dump, then the three endpoints
    cols = list(rows_all[0]) if rows_all else header
    with (PROC / "twosides_core_pairs_all_conditions.csv").open(
            "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(rows_all)

    locked = []
    for rec in rows_all:
        term = rec.get("condition_concept_name") or rec.get("condition_concpet_name", "")
        ep = endpoint_of(term)
        if not ep:
            continue
        d1 = rec["drug_1_concept_name"].strip().lower()
        d2 = rec["drug_2_concept_name"].strip().lower()
        locked.append({
            "pair": PAIRS[frozenset({d1, d2})],
            "endpoint": ep,
            "meddra_term": term,
            "A": int(float(rec["A"])), "B": int(float(rec["B"])),
            "C": int(float(rec["C"])), "D": int(float(rec["D"])),
            "PRR": round(float(rec["PRR"]), 3),
            "PRR_error": round(float(rec["PRR_error"]), 3),
            "mean_reporting_frequency": round(
                float(rec["mean_reporting_frequency"]), 6),
        })
    locked.sort(key=lambda r: (r["pair"], r["endpoint"], -r["A"]))

    with (PROC / "twosides_core_endpoints.csv").open(
            "w", newline="", encoding="utf-8") as fh:
        if locked:
            w = csv.DictWriter(fh, fieldnames=list(locked[0]))
            w.writeheader()
            w.writerows(locked)

    meta = {
        "source": URL,
        "release": "nSIDES / TWOSIDES (Tatonetti Lab), effect_nsides-2019-11-13",
        "query_date": datetime.now(timezone.utc).date().isoformat(),
        "rows_scanned": n_read,
        "rows_matching_core_pairs": len(rows_all),
        "rows_on_the_three_endpoints": len(locked),
        "method": ("PRR against a propensity-score-matched control group, as "
                   "published; no value recomputed here"),
        # the manuscript cites the TWOSIDES methods publication as [31]
        "methods_pmid": "22422992",
        "elapsed_seconds": round(time.time() - started, 1),
    }
    (PROC / "twosides_core_endpoints_metadata.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")

    facts = json.loads(FACTS.read_text(encoding="utf-8"))
    facts["twosides_crosscheck"] = {**meta, "rows": locked}
    with FACTS.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(facts, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print(json.dumps(meta, indent=1))
    for r in locked:
        print(f"  {r['pair']:26s} {r['endpoint']:24s} {r['meddra_term'][:38]:38s} "
              f"A={r['A']:5d} PRR={r['PRR']:8.3f} +/- {r['PRR_error']:.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
