#!/usr/bin/env python
"""Lock one record-level ChEMBL x BindingDB cross-source join example.

Section 2.1 of the manuscript claims that the 21 integrated databases are
joined at record level, not only at compound level. The claim is only
checkable if at least one concrete record is named: the same UniProt target,
the same primary publication (PMID) and the same binding measurement returned
independently by ChEMBL and by the BindingDB official REST recovery.

The processed ChEMBL table carries `document_chembl_id` and the publication
*year* (the column is mislabelled `pmid` in data/processed/chembl_activities.csv),
so the PMID of each ChEMBL document is resolved once from the ChEMBL document
endpoint and cached under data/cache/. No new activity or affinity data is
collected: only the document -> PubMed identifier mapping.

Output: experiment/verified_facts.json gains `cross_source_join`.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import pandas as pd

from common import EXP, PROC, fetch

CHEMBL_DOC = "https://www.ebi.ac.uk/chembl/api/data/document.json"
BATCH = 40


def doc_pmids(doc_ids: list[str]) -> dict[str, int | None]:
    """Resolve ChEMBL document ids to PubMed ids, 40 per request.

    One request per document is rate-limited by the ChEMBL service long before
    423 of them finish, so the `__in` filter is used instead and each batch is
    cached under its own key.
    """
    out: dict[str, int | None] = {}
    for start in range(0, len(doc_ids), BATCH):
        chunk = doc_ids[start:start + BATCH]
        key = f"chembl_docset_{chunk[0]}_{len(chunk)}"
        payload, note = fetch(CHEMBL_DOC,
                              params={"document_chembl_id__in": ",".join(chunk),
                                      "limit": BATCH},
                              cache_name=key)
        docs = payload.get("documents", []) if isinstance(payload, dict) else []
        for d in docs:
            pm = d.get("pubmed_id")
            try:
                out[d["document_chembl_id"]] = int(pm) if pm else None
            except (TypeError, ValueError):
                out[d["document_chembl_id"]] = None
        print(f"  {min(start + BATCH, len(doc_ids))}/{len(doc_ids)} "
              f"documents ({note})", flush=True)
    return {d: out.get(d) for d in doc_ids}


def main() -> int:
    bdb = pd.read_csv(PROC / "bindingdb_assays.csv")
    chembl = pd.read_csv(PROC / "chembl_activities.csv")

    targets = sorted(bdb["target_uniprot"].dropna().unique())
    ch = chembl[chembl["target_uniprot"].isin(targets)].copy()
    ch = ch.dropna(subset=["document_chembl_id", "standard_value_nM",
                           "standard_type"])
    docs = sorted(ch["document_chembl_id"].unique())
    print(f"resolving PMIDs for {len(docs)} ChEMBL documents "
          f"on {len(targets)} shared UniProt targets")

    mapping = doc_pmids(docs)
    ch["chembl_pmid"] = ch["document_chembl_id"].map(mapping)
    ch = ch.dropna(subset=["chembl_pmid"])
    ch["chembl_pmid"] = ch["chembl_pmid"].astype("int64")
    print(f"ChEMBL rows carrying a resolved PMID: {len(ch)} "
          f"({ch['chembl_pmid'].nunique()} distinct PMIDs)")

    bd = bdb.dropna(subset=["pmid", "affinity_nM", "affinity_type"]).copy()
    bd["pmid"] = bd["pmid"].astype("int64")
    # BindingDB reports censored measurements as '>10000' / '<0.1'; only an
    # exact numeric value can agree with a ChEMBL value at record level
    bd["affinity_nM"] = pd.to_numeric(bd["affinity_nM"], errors="coerce")
    bd = bd.dropna(subset=["affinity_nM"])

    merged = ch.merge(bd, left_on=["target_uniprot", "chembl_pmid"],
                      right_on=["target_uniprot", "pmid"],
                      suffixes=("_chembl", "_bdb"))
    print(f"rows sharing target + PMID: {len(merged)} "
          f"({merged['chembl_pmid'].nunique()} distinct PMIDs)")

    same_assay = merged[merged["standard_type"] == merged["affinity_type"]]
    exact = same_assay[
        [math.isclose(float(a), float(b), rel_tol=1e-6)
         for a, b in zip(same_assay["standard_value_nM"],
                         same_assay["affinity_nM"])]
    ]
    print(f"rows sharing target + PMID + assay type: {len(same_assay)}; "
          f"with an identical numeric value: {len(exact)}")

    if exact.empty:
        print("no exact record-level agreement found")
        return 1

    # prefer a record on a core-pair compound, then the lowest PMID for
    # determinism across reruns
    core = {"METHADONE", "FENTANYL", "FLUOXETINE", "MIDAZOLAM", "LORAZEPAM"}
    exact = exact.assign(_core=exact["inn"].isin(core).astype(int))
    exact = exact.sort_values(["_core", "chembl_pmid", "molecule_chembl_id"],
                              ascending=[False, True, True])
    r = exact.iloc[0]

    n_pairs = len(exact.drop_duplicates(
        subset=["target_uniprot", "chembl_pmid", "standard_type",
                "standard_value_nM", "molecule_chembl_id"]))

    rec = {
        "source": "experiment/lock_cross_source_join.py",
        "design": ("ChEMBL activities and the BindingDB official-REST recovery "
                   "were joined at record level on UniProt target + primary "
                   "PubMed identifier + assay type + numeric affinity; ChEMBL "
                   "document identifiers were resolved to PMIDs through the "
                   "ChEMBL document endpoint and cached, and no new affinity "
                   "data was collected"),
        "n_shared_targets": len(targets),
        "n_chembl_documents_resolved": int(sum(1 for v in mapping.values() if v)),
        "n_rows_sharing_target_and_pmid": int(len(merged)),
        "n_record_level_agreements": int(n_pairs),
        "example": {
            "target_uniprot": str(r["target_uniprot"]),
            "gene_symbol": str(r["gene_symbol"]),
            "target_pref_name": str(r["target_pref_name"]),
            "compound": str(r["inn"]),
            "molecule_chembl_id": str(r["molecule_chembl_id"]),
            "bindingdb_monomerid": int(r["bindingdb_monomerid"]),
            "shared_pmid": int(r["chembl_pmid"]),
            "chembl_document_chembl_id": str(r["document_chembl_id"]),
            "assay_type": str(r["standard_type"]),
            "value_nM_chembl": float(r["standard_value_nM"]),
            "value_nM_bindingdb": float(r["affinity_nM"]),
            "pchembl_value": (float(r["pchembl_value"])
                              if pd.notna(r["pchembl_value"]) else None),
            "query_date": str(r["query_date_chembl"]),
        },
    }

    facts_path = EXP / "verified_facts.json"
    facts = json.loads(facts_path.read_text(encoding="utf-8"))
    facts["cross_source_join"] = rec
    facts_path.write_text(json.dumps(facts, ensure_ascii=False, indent=1),
                          encoding="utf-8")
    print(json.dumps(rec["example"], indent=1))
    print(f"locked -> {facts_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
