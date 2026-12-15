"""Phase 2 - GEO neurotoxicity volcano analysis + MyGene.info rodent->human ortholog bridge.

Strategy
--------
GEO *curated DataSets* (GDS, full SOFT) are used instead of raw series matrices
because they ship (a) a gene-symbol IDENTIFIER column and (b) machine-readable
experimental `!subset_` group definitions, so control vs. drug assignment is
auditable rather than guessed from free-text sample titles.

Volcano thresholds (pre-declared, per master plan):
    |log2 FC| >= 1.0  AND  -log10(p) > 1.3   (p < 0.05)
Benjamini-Hochberg FDR is computed and reported alongside the raw p-value.

Rodent DEGs are mapped to human HGNC symbol + Entrez ID via MyGene.info
(homologene first, orthology-by-symbol fallback). Unmapped genes are logged.
"""
from __future__ import annotations

import gzip
import io
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (CACHE, PROC, QUERY_DATE, banner, fetch, record_provenance,  # noqa: E402
                    save_df, summarize)

import requests

LFC_CUT = 1.0        # primary, mandated effect-size cut
NLP_CUT = 1.3        # primary, mandated significance cut (p < 0.05)
# Pre-declared secondary tier. Brain-tissue drug-exposure contrasts have small
# effect sizes, so the mandated |log2FC| >= 1 cut leaves very few probes. The
# secondary tier is NEVER used for Tier-3 network edges; it only feeds the
# Axis-3 GEO-overlap term, and is reported separately everywhere.
LFC_CUT_SENS = 0.5

DRUG_TERMS = ["methamphetamine", "amphetamine", "cocaine", "morphine",
              "methadone", "fentanyl", "diazepam", "haloperidol",
              "clozapine", "fluoxetine", "methylphenidate", "MDMA"]
CONTROL_WORDS = ["control", "untreated", "saline", "vehicle", "none", "naive",
                 "water", "placebo", "0 mg", "wild type"]


# --------------------------------------------------------------------------- #
def search_gds():
    """Return candidate GDS accessions for CNS drug-exposure / neurotoxicity."""
    cands = []
    for t in DRUG_TERMS:
        term = (f'{t}[Title] AND ("brain"[All Fields] OR "neuro"[All Fields] OR '
                '"striatum"[All Fields] OR "cortex"[All Fields] OR '
                '"hippocampus"[All Fields]) AND gds[Filter]')
        js, st = fetch("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                       params={"db": "gds", "term": term, "retmax": 25,
                               "retmode": "json"},
                       cache_name=f"geo_esearch_{t}")
        ids = (js or {}).get("esearchresult", {}).get("idlist", [])
        if not ids:
            continue
        js2, _ = fetch("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
                       params={"db": "gds", "id": ",".join(ids), "retmode": "json"},
                       cache_name=f"geo_esummary_{t}")
        res = (js2 or {}).get("result", {})
        for uid in res.get("uids", []):
            r = res[uid]
            acc = r.get("accession", "")
            if not acc.startswith("GDS"):
                continue
            cands.append({"drug_term": t, "gds": acc,
                          "title": str(r.get("title", ""))[:150],
                          "taxon": r.get("taxon", ""),
                          "n_samples": r.get("n_samples", 0),
                          "gpl": r.get("gpl", "")})
    df = pd.DataFrame(cands).drop_duplicates("gds")
    return df


def fetch_gds_soft(acc):
    n = int(re.sub(r"\D", "", acc))
    folder = f"GDS{n // 1000}nnn"
    url = (f"https://ftp.ncbi.nlm.nih.gov/geo/datasets/{folder}/{acc}/soft/"
           f"{acc}_full.soft.gz")
    cf = CACHE / f"{acc}_full.soft"
    if cf.exists():
        return cf.read_text(encoding="utf-8", errors="replace"), "cached"
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=180, stream=True)
            if r.status_code != 200:
                return None, f"http_{r.status_code}"
            raw = r.content
            if len(raw) > 90_000_000:
                return None, "too_large"
            txt = gzip.decompress(raw).decode("utf-8", errors="replace")
            cf.write_text(txt, encoding="utf-8")
            return txt, "live"
        except Exception as e:  # noqa: BLE001
            err = f"{type(e).__name__}"
    return None, f"failed({err})"


def parse_gds(txt):
    """Return (table_df, subsets) where subsets maps description -> [GSM ids]."""
    subsets, cur = {}, {}
    lines = txt.split("\n")
    tbl_start = None
    for i, ln in enumerate(lines):
        if ln.startswith("!subset_description"):
            cur["desc"] = ln.split("=", 1)[1].strip()
        elif ln.startswith("!subset_sample_id"):
            cur["ids"] = [s.strip() for s in ln.split("=", 1)[1].split(",")]
        elif ln.startswith("!subset_type"):
            cur["type"] = ln.split("=", 1)[1].strip()
            if "desc" in cur and "ids" in cur:
                subsets[(cur["type"], cur["desc"])] = cur["ids"]
            cur = {}
        elif ln.startswith("!dataset_table_begin"):
            tbl_start = i + 1
        elif ln.startswith("!dataset_table_end"):
            tbl_end = i
            break
    if tbl_start is None:
        return None, subsets
    body = "\n".join(lines[tbl_start:tbl_end])
    df = pd.read_csv(io.StringIO(body), sep="\t", low_memory=False)
    return df, subsets


def pick_groups(subsets):
    """Choose (control_ids, treated_ids, label) from subset definitions."""
    pref = [t for t in ("agent", "dose", "protocol", "stress", "specimen")
            if any(k[0] == t for k in subsets)]
    for t in pref:
        items = {d: ids for (ty, d), ids in subsets.items() if ty == t}
        if len(items) < 2:
            continue
        ctrl = [d for d in items if any(w in d.lower() for w in CONTROL_WORDS)]
        trt = [d for d in items if d not in ctrl]
        if not ctrl or not trt:
            continue
        c_ids = sorted({x for d in ctrl for x in items[d]})
        # pick the treated subset with the most samples
        t_best = max(trt, key=lambda d: len(items[d]))
        t_ids = items[t_best]
        if len(c_ids) >= 3 and len(t_ids) >= 3:
            return c_ids, t_ids, f"{t}: {t_best} vs {'/'.join(ctrl)}"
    return None, None, None


def volcano(df, c_ids, t_ids):
    gsm = [c for c in df.columns if c.startswith("GSM")]
    c_ids = [c for c in c_ids if c in gsm]
    t_ids = [c for c in t_ids if c in gsm]
    X = df[c_ids + t_ids].apply(pd.to_numeric, errors="coerce")
    ok = X.notna().sum(axis=1) >= (len(c_ids) + len(t_ids)) * 0.8
    sub = df[ok].copy()
    X = X[ok]
    # GDS VALUE columns are linear intensities; log2-transform when needed
    if np.nanmedian(X.values) > 50:
        X = np.log2(X.clip(lower=1))
    C = X[c_ids].values
    T = X[t_ids].values
    lfc = np.nanmean(T, axis=1) - np.nanmean(C, axis=1)
    t, p = stats.ttest_ind(T, C, axis=1, nan_policy="omit")
    p = np.asarray(p, dtype=float)
    p = np.where(np.isfinite(p), p, 1.0)
    order = np.argsort(p)
    ranked = np.empty_like(order)
    ranked[order] = np.arange(1, len(p) + 1)
    fdr = np.minimum.accumulate((p[order] * len(p) / np.arange(1, len(p) + 1))[::-1])[::-1]
    fdr_full = np.empty_like(p)
    fdr_full[order] = np.clip(fdr, 0, 1)
    out = pd.DataFrame({
        "probe_id": sub.iloc[:, 0].astype(str).values,
        "gene_symbol_native": sub["IDENTIFIER"].astype(str).values
        if "IDENTIFIER" in sub.columns else "",
        "log2FC": lfc, "p_value": p, "neg_log10_p": -np.log10(np.clip(p, 1e-300, 1)),
        "fdr_bh": fdr_full, "n_control": len(c_ids), "n_treated": len(t_ids)})
    return out


# --------------------------------------------------------------------------- #
def mygene_orthologs(symbols, taxid):
    """Rodent symbol -> human HGNC symbol + Entrez via MyGene.info homologene."""
    out, unmapped = [], []
    syms = sorted({s for s in symbols if s and s not in ("", "nan", "---")})
    for i in range(0, len(syms), 200):
        chunk = syms[i:i + 200]
        js, st = fetch("https://mygene.info/v3/query", method="POST",
                       data={"q": ",".join(chunk), "scopes": "symbol,alias",
                             "species": str(taxid),
                             "fields": "symbol,entrezgene,homologene"},
                       cache_name=f"mygene_{taxid}_{i}_{len(chunk)}")
        if not js:
            unmapped.extend(chunk)
            continue
        for rec in js:
            q = rec.get("query")
            hg = rec.get("homologene") or {}
            human = None
            for g in hg.get("genes", []):
                if g and g[0] == 9606:
                    human = g[1]
                    break
            if human:
                out.append({"rodent_symbol": q, "rodent_taxid": taxid,
                            "rodent_entrez": rec.get("entrezgene"),
                            "human_entrez": human, "homologene_id": hg.get("id"),
                            "map_method": "homologene"})
            else:
                unmapped.append(q)
    # resolve human entrez -> HGNC symbol
    hids = sorted({str(r["human_entrez"]) for r in out})
    sym = {}
    for i in range(0, len(hids), 200):
        chunk = hids[i:i + 200]
        js, _ = fetch("https://mygene.info/v3/query", method="POST",
                      data={"q": ",".join(chunk), "scopes": "entrezgene",
                            "species": "9606", "fields": "symbol"},
                      cache_name=f"mygene_h_{i}_{len(chunk)}")
        for rec in (js or []):
            if rec.get("symbol"):
                sym[str(rec.get("query"))] = rec["symbol"]
    for r in out:
        r["human_symbol"] = sym.get(str(r["human_entrez"]), "")
    out = [r for r in out if r["human_symbol"]]
    # symbol-identity fallback for genes homologene missed
    still = sorted(set(unmapped))
    rescued = []
    for i in range(0, len(still), 200):
        chunk = still[i:i + 200]
        js, _ = fetch("https://mygene.info/v3/query", method="POST",
                      data={"q": ",".join(s.upper() for s in chunk),
                            "scopes": "symbol", "species": "9606",
                            "fields": "symbol,entrezgene"},
                      cache_name=f"mygene_fb_{i}_{len(chunk)}")
        for rec in (js or []):
            if rec.get("symbol"):
                rescued.append({"rodent_symbol": rec["query"].capitalize(),
                                "rodent_taxid": taxid, "rodent_entrez": None,
                                "human_entrez": rec.get("entrezgene"),
                                "homologene_id": None,
                                "human_symbol": rec["symbol"],
                                "map_method": "symbol_identity_fallback"})
    mapped_syms = {r["rodent_symbol"].upper() for r in out} | \
                  {r["rodent_symbol"].upper() for r in rescued}
    final_unmapped = [s for s in still if s.upper() not in mapped_syms]
    return pd.DataFrame(out + rescued), final_unmapped


# --------------------------------------------------------------------------- #
def main():
    banner("Phase 2 | GEO volcano + MyGene.info ortholog bridge")
    cand = search_gds()
    print(f"GDS candidates found: {len(cand)}")
    if len(cand):
        summarize(cand.head(10), "gds_candidates")
    cand.to_csv(PROC / "geo_dataset_candidates.csv", index=False, encoding="utf-8-sig")

    cand = cand.sort_values("n_samples", ascending=False)
    selected, deg_frames, audit = [], [], []
    for r in cand.itertuples():
        if len(selected) >= 3:
            break
        txt, st = fetch_gds_soft(r.gds)
        if not txt:
            audit.append({"gds": r.gds, "status": st, "reason": "download failed"})
            continue
        try:
            tbl, subsets = parse_gds(txt)
        except Exception as e:  # noqa: BLE001
            audit.append({"gds": r.gds, "status": "parse_error",
                          "reason": type(e).__name__})
            continue
        if tbl is None or "IDENTIFIER" not in tbl.columns:
            audit.append({"gds": r.gds, "status": "no_identifier_column",
                          "reason": "unsuitable platform"})
            continue
        c_ids, t_ids, label = pick_groups(subsets)
        if not c_ids:
            audit.append({"gds": r.gds, "status": "no_group",
                          "reason": f"subsets={list(subsets)[:3]}"})
            continue
        v = volcano(tbl, c_ids, t_ids)
        v["gds"] = r.gds
        v["drug_term"] = r.drug_term
        v["taxon"] = r.taxon
        v["contrast"] = label
        v["title"] = r.title
        deg_frames.append(v)
        selected.append({"gds": r.gds, "drug_term": r.drug_term,
                         "taxon": r.taxon, "title": r.title,
                         "contrast": label, "n_control": len(c_ids),
                         "n_treated": len(t_ids), "total_probes": len(v)})
        print(f"  + {r.gds} [{r.taxon}] {label} probes={len(v)}")

    if not deg_frames:
        raise SystemExit("No usable GEO dataset; see audit: " + json.dumps(audit[:5]))

    allv = pd.concat(deg_frames, ignore_index=True)
    named = allv[allv.gene_symbol_native.notna() &
                 ~allv.gene_symbol_native.isin(["nan", "---", ""])]
    sig = named[(named.log2FC.abs() >= LFC_CUT) &
                (named.neg_log10_p > NLP_CUT)].copy()
    sens = named[(named.log2FC.abs() >= LFC_CUT_SENS) &
                 (named.neg_log10_p > NLP_CUT)].copy()
    sens["tier_set"] = np.where(sens.log2FC.abs() >= LFC_CUT, "primary", "sensitivity")
    print(f"total probes={len(allv)}  primary significant={len(sig)}  "
          f"sensitivity significant={len(sens)}")

    # ortholog mapping (rodent datasets) -----------------------------------
    taxmap = {"Rattus norvegicus": 10116, "Mus musculus": 10090,
              "Homo sapiens": 9606}
    maps, unmapped_all = [], []
    for tax, grp in sens.groupby("taxon"):
        tid = taxmap.get(str(tax).split(";")[0].strip(), 10090)
        if tid == 9606:
            m = pd.DataFrame({"rodent_symbol": sorted(set(grp.gene_symbol_native)),
                              "rodent_taxid": 9606})
            m["human_symbol"] = m.rodent_symbol
            m["human_entrez"] = None
            m["homologene_id"] = None
            m["map_method"] = "human_native"
            maps.append(m)
            continue
        m, un = mygene_orthologs(set(grp.gene_symbol_native), tid)
        maps.append(m)
        unmapped_all.extend([(tax, u) for u in un])
    omap = pd.concat(maps, ignore_index=True).drop_duplicates(
        ["rodent_symbol", "rodent_taxid"])

    key = {r.rodent_symbol.upper(): (r.human_symbol, r.human_entrez,
                                     r.map_method)
           for r in omap.itertuples()}

    def annotate(df):
        df = df.copy()
        df["human_symbol"] = [key.get(str(s).upper(), ("", None, "unmapped"))[0]
                              for s in df.gene_symbol_native]
        df["human_entrez"] = [key.get(str(s).upper(), ("", None, "unmapped"))[1]
                              for s in df.gene_symbol_native]
        df["ortholog_method"] = [key.get(str(s).upper(), ("", None, "unmapped"))[2]
                                 for s in df.gene_symbol_native]
        df["evidence_tier"] = np.where(df.taxon.str.contains("Homo"), "Tier 2",
                                       "Tier 3 (rodent ortholog)")
        return df

    sig = annotate(sig)
    sens = annotate(sens)

    counts = {
        "total_probes": int(len(allv)),
        "named_probes": int(len(named)),
        "significant_probes": int(len(sig)),
        "significant_unique_native_genes": int(sig.gene_symbol_native.nunique()),
        "mapped_human_orthologs": int(sig[sig.human_symbol != ""].human_symbol.nunique()),
        "unmapped_excluded": int((sig.human_symbol == "").sum()),
        "fdr_significant_probes": int((sig.fdr_bh < 0.05).sum()),
        "sensitivity_probes": int(len(sens)),
        "sensitivity_unique_native_genes": int(sens.gene_symbol_native.nunique()),
        "sensitivity_mapped_human_orthologs": int(
            sens[sens.human_symbol != ""].human_symbol.nunique()),
        "sensitivity_unmapped_excluded": int((sens.human_symbol == "").sum()),
        "lfc_cut": LFC_CUT, "neg_log10_p_cut": NLP_CUT,
        "lfc_cut_sensitivity": LFC_CUT_SENS, "query_date": QUERY_DATE,
        "note": "primary set = mandated |log2FC|>=1 & p<0.05 (Tier-3 network edges); "
                "sensitivity set = |log2FC|>=0.5 & p<0.05, used only for the Axis-3 "
                "GEO-overlap term and reported separately",
    }
    print("counts:", counts)

    save_df(allv[["gds", "drug_term", "taxon", "contrast", "probe_id",
                  "gene_symbol_native", "log2FC", "p_value", "neg_log10_p",
                  "fdr_bh", "n_control", "n_treated"]].round(5),
            "geo_neurotox_deg.csv", db="GEO (NCBI Gene Expression Omnibus)",
            url="https://ftp.ncbi.nlm.nih.gov/geo/datasets/",
            version="curated GDS full SOFT",
            filter_rule=f"full probe table retained; volcano cut |log2FC|>={LFC_CUT} "
                        f"and -log10(p)>{NLP_CUT} applied downstream; BH-FDR reported")
    sig.round(5).to_csv(PROC / "geo_neurotox_deg_significant.csv", index=False,
                        encoding="utf-8-sig")
    summarize(sig, "geo_neurotox_deg_significant.csv")
    sens.round(5).to_csv(PROC / "geo_neurotox_deg_sensitivity.csv", index=False,
                         encoding="utf-8-sig")
    summarize(sens, "geo_neurotox_deg_sensitivity.csv")

    save_df(omap, "mygene_ortholog_map.csv", db="MyGene.info",
            url="https://mygene.info/v3/query",
            version="MyGene.info v3 (homologene)",
            filter_rule="rodent symbol -> homologene human gene; symbol-identity "
                        "fallback logged separately; unmapped genes excluded",
            note=f"{len(unmapped_all)} rodent symbols unmapped and excluded")

    pd.DataFrame(selected).to_csv(PROC / "geo_selected_datasets.csv", index=False,
                                  encoding="utf-8-sig")
    pd.DataFrame(audit).to_csv(PROC / "geo_rejected_datasets.csv", index=False,
                               encoding="utf-8-sig")
    (PROC / "geo_ortholog_counts.json").write_text(
        json.dumps({"counts": counts, "selected": selected,
                    "rejected": audit[:20],
                    "unmapped_examples": unmapped_all[:40]},
                   ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"selected datasets: {len(selected)}  rejected: {len(audit)}")


if __name__ == "__main__":
    main()
