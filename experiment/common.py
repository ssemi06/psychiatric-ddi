"""Shared utilities: resilient HTTP with exponential backoff + on-disk cache,
provenance ledger, and compact stdout summaries.

Rule: never dump raw API payloads or full CSVs to stdout. Only (shape, columns, head 3).
"""
from __future__ import annotations

import hashlib
import json
import os
import time
from datetime import date, datetime
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
PROC = DATA / "processed"
CACHE = DATA / "cache"
EXP = ROOT / "experiment"
TABLES = EXP / "tables"
FIGURES = EXP / "figures"
REPORT = ROOT / "report"
PROVENANCE = DATA / "data_provenance.json"

for _d in (RAW, PROC, CACHE, TABLES, FIGURES, REPORT):
    _d.mkdir(parents=True, exist_ok=True)

QUERY_DATE = date.today().isoformat()
UA = {"User-Agent": "academic-research-client/1.0 (public-data network analysis)"}

MAX_RETRY = 3
BACKOFF = 2.0
SLEEP = 0.25  # polite base rate limit


# --------------------------------------------------------------------------- #
# HTTP with cache + backoff
# --------------------------------------------------------------------------- #
def _key(method: str, url: str, params=None, data=None) -> str:
    blob = json.dumps([method, url, params, data], sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:24]


def fetch(url, params=None, method="GET", data=None, json_body=None,
          parse="json", cache_name=None, timeout=60, headers=None,
          allow_fail=True):
    """Return (payload, status_note). Cached on disk; 3 exponential-backoff retries."""
    ck = cache_name or _key(method, url, params, data or json_body)
    cf = CACHE / f"{ck}.cache"
    meta = CACHE / f"{ck}.meta.json"
    if cf.exists():
        txt = cf.read_text(encoding="utf-8", errors="replace")
        return (_parse(txt, parse), "cached")
    acf = CACHE / "funnel_audit" / f"{ck}.cache"
    if acf.exists():
        txt = acf.read_text(encoding="utf-8", errors="replace")
        if txt != "__HTTP_404__":
            return (_parse(txt, parse), "cached_funnel")

    hdr = dict(UA)
    if headers:
        hdr.update(headers)

    last = ""
    for attempt in range(MAX_RETRY):
        try:
            time.sleep(SLEEP)
            r = requests.request(method, url, params=params, data=data,
                                 json=json_body, headers=hdr, timeout=timeout)
            if 400 <= r.status_code < 500 and r.status_code != 429:
                # client-side error: retrying cannot fix it
                last = f"http_{r.status_code}"
                break
            if r.status_code in (429, 500, 502, 503, 504):
                last = f"http_{r.status_code}"
                time.sleep(BACKOFF ** (attempt + 1))
                continue
            r.raise_for_status()
            cf.write_text(r.text, encoding="utf-8")
            meta.write_text(json.dumps(
                {"url": url, "params": params, "status": r.status_code,
                 "bytes": len(r.content), "fetched": datetime.now().isoformat()},
                ensure_ascii=False, indent=1), encoding="utf-8")
            return (_parse(r.text, parse), "live")
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {str(e)[:120]}"
            time.sleep(BACKOFF ** (attempt + 1))
    if not allow_fail:
        raise RuntimeError(f"fetch failed {url}: {last}")
    return (None, f"failed({last})")


def _parse(txt, parse):
    if parse == "json":
        try:
            return json.loads(txt)
        except Exception:  # noqa: BLE001
            return None
    return txt


# --------------------------------------------------------------------------- #
# Provenance ledger
# --------------------------------------------------------------------------- #
def load_provenance() -> dict:
    if PROVENANCE.exists():
        return json.loads(PROVENANCE.read_text(encoding="utf-8"))
    return {"generated": QUERY_DATE, "databases": {}}


def record_provenance(db, url, version, filter_rule, row_count, rel_path,
                      status="ok", note="", fallback=""):
    p = load_provenance()
    p["generated"] = QUERY_DATE
    p["databases"][db] = {
        "database": db, "endpoint_url": url, "version": version,
        "query_date": QUERY_DATE, "filter_rule": filter_rule,
        "row_count": int(row_count), "relative_path": rel_path,
        "status": status, "note": note, "official_fallback_source": fallback,
    }
    PROVENANCE.write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8")


# --------------------------------------------------------------------------- #
# Compact reporting
# --------------------------------------------------------------------------- #
def save_df(df, name, db=None, url="", version="", filter_rule="", note="",
            status="ok", fallback=""):
    path = PROC / name
    df.to_csv(path, index=False, encoding="utf-8-sig")
    summarize(df, name)
    if db:
        record_provenance(db, url, version, filter_rule, len(df),
                          f"data/processed/{name}", status, note, fallback)
    return path


def summarize(df, label):
    cols = list(df.columns)
    print(f"[{label}] shape={df.shape} cols={cols}")
    if len(df):
        print(df.head(3).to_string(max_colwidth=28))
    print("-" * 70)


def banner(msg):
    print("\n" + "=" * 70)
    print(msg)
    print("=" * 70)
