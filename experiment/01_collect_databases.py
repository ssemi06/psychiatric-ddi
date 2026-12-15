"""Phase 1 - Resilient collection from 18 authoritative databases.

Design rules:
  * one function per database, each writes exactly one CSV into data/processed/
  * a database whose CSV already exists is SKIPPED on re-run (idempotent caching)
  * every HTTP call goes through common.fetch (3x exponential backoff + disk cache)
  * failures are never silent: cause + official fallback source go into
    data/data_provenance.json
  * stdout stays compact: shape / columns / head(3) only
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import (PROC, QUERY_DATE, banner, fetch, record_provenance,  # noqa: E402
                    save_df, summarize)

REG = pd.read_csv(PROC / "compound_registry.csv")
CIDS = {r.inn: int(r.pubchem_cid) for r in REG.itertuples() if r.pubchem_cid > 0}
IKS = {r.inn: str(r.inchikey) for r in REG.itertuples() if isinstance(r.inchikey, str)}
CAS = {r.inn: str(r.cas_incb) for r in REG.itertuples()
       if isinstance(r.cas_incb, str) and r.cas_incb.strip()}

# Pharmacologically pre-declared gene universe (PD targets + PK enzymes/transporters)
PD_GENES = ["OPRM1", "OPRK1", "OPRD1", "SLC6A4", "SLC6A3", "SLC6A2", "SLC18A2",
            "DRD1", "DRD2", "DRD3", "HTR1A", "HTR2A", "HTR2C", "CHRNA4",
            "GABRA1", "GABRA2", "GABRA3", "GABRA5", "GABRB2", "GABRG2",
            "GRIN1", "GRIN2B", "KCNH2", "TAAR1", "SIGMAR1", "CNR1", "ADRA1A",
            "HRH1", "CHRM1", "MAOA", "MAOB", "TH", "COMT", "BDNF", "CASP3",
            "GFAP", "TNF", "IL1B", "IL6", "NFE2L2", "HSPA5", "DDIT3", "FOS",
            "JUN", "NR4A1", "ARC", "HMOX1", "SOD1", "SOD2", "NOS1", "NOS2"]
PK_GENES = ["CYP2D6", "CYP3A4", "CYP3A5", "CYP2B6", "CYP2C19", "CYP2C9",
            "CYP1A2", "UGT2B7", "UGT1A1", "ABCB1", "CES1", "SLC22A1"]
GENES = PD_GENES + PK_GENES

# Nervous-system target panel for Axis 4. The interaction endpoints of interest
# are not confined to the central nervous system: opioid and sedative pairs act
# on peripheral nerve and nociceptive pathways as well, and both potentiating
# and opposing effects on analgesia are in scope. The panel therefore spans
# three classes - psychiatric/addiction (central), nociceptive (analgesia) and
# peripheral nervous system - each term verified to resolve to an Open Targets
# v4 disease node with associated targets.
PSYCH_DISEASES = {
    "MDD": "MONDO_0002009", "Schizophrenia": "MONDO_0005090",
    "Bipolar disorder": "MONDO_0004985",
    # MONDO_0007742 returns no disease node in Open Targets v4; the indexed
    # ADHD term is MONDO_0007743 (verified against the platform search API)
    "ADHD": "MONDO_0007743",
    "Substance use disorder": "MONDO_0002491",
    "Opioid use disorder": "EFO_0010702",
    # nociception / analgesia (central and peripheral)
    "Pain": "HP_0012531",
    "Neuropathic pain": "EFO_0005762",
    # peripheral nervous system
    "Peripheral nervous system disorder": "MONDO_0003620",
    # the shared opioid-sedative depressant endpoint
    "Respiratory depression": "EFO_0009842",
}

DISEASE_CLASS = {
    "MDD": "central (psychiatric)", "Schizophrenia": "central (psychiatric)",
    "Bipolar disorder": "central (psychiatric)", "ADHD": "central (psychiatric)",
    "Substance use disorder": "central (addiction)",
    "Opioid use disorder": "central (addiction)",
    "Pain": "nociceptive (central + peripheral)",
    "Neuropathic pain": "nociceptive (peripheral)",
    "Peripheral nervous system disorder": "peripheral",
    "Respiratory depression": "central (brainstem depressant endpoint)",
}

CNS_AES = ["respiratory depression", "serotonin syndrome", "seizure",
           "sedation", "coma", "death"]
NEG_CONTROL_AE = "rash"


def done(name):
    p = PROC / name
    if p.exists():
        try:
            df = pd.read_csv(p)
            shape = df.shape
        except Exception:  # noqa: BLE001  (empty file = DB recorded as unavailable)
            shape = (0, 0)
        print(f"[SKIP cached] {name} shape={shape}")
        return True
    return False


# =========================================================================== #
# 1. PubChem BioAssay
# =========================================================================== #
ACC2SYM, GID2SYM = {}, {}


def _load_uniprot_maps():
    p = PROC / "uniprot_hgnc_map.csv"
    if not p.exists():
        return
    u = pd.read_csv(p)
    for r in u.itertuples():
        if isinstance(r.uniprot_ac, str) and r.uniprot_ac:
            ACC2SYM[r.uniprot_ac] = r.gene_symbol
        if not pd.isna(r.entrez_id):
            GID2SYM[str(int(r.entrez_id))] = r.gene_symbol


def db01_pubchem_bioassay():
    name = "pubchem_bioassay.csv"
    if done(name):
        return
    _load_uniprot_maps()
    tgt_path = PROC / "pubchem_bioassay_targeted.csv"
    if tgt_path.exists():
        tgt_path.unlink()
    rows = []
    for inn, cid in CIDS.items():
        url = (f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}"
               "/assaysummary/JSON")
        js, st = fetch(url, cache_name=f"pc_assay_{cid}")
        act = inact = 0
        cyp_rows = []
        if js and "Table" in js:
            cols = js["Table"]["Columns"]["Column"]
            idx = {c: i for i, c in enumerate(cols)}
            for r in js["Table"]["Row"]:
                c = r["Cell"]
                def g(k):
                    i = idx.get(k)
                    return c[i] if i is not None and i < len(c) else ""
                outcome = str(g("Activity Outcome"))
                if outcome == "Active":
                    act += 1
                elif outcome == "Inactive":
                    inact += 1
                acc = str(g("Target Accession")).split(".")[0]
                gene = str(g("Target GeneID"))
                aname = str(g("Assay Name"))
                # strict identifier-based mapping only (no assay-name substring
                # matching, which produces false positives for short symbols)
                sym = ACC2SYM.get(acc) or GID2SYM.get(gene)
                if sym:
                    cyp_rows.append({
                        "inn": inn, "cid": cid, "aid": g("AID"),
                        "target_accession": acc, "gene_symbol": sym,
                        "target_name": sym, "target_geneid": gene,
                        "activity_outcome": outcome,
                        "activity_value_um": g("Activity Value [uM]"),
                        "activity_name": g("Activity Name"),
                        "assay_name": aname[:120],
                        "pubmed_id": g("PubMed ID"),
                    })
        rows.append({"inn": inn, "cid": cid, "active_assays": act,
                     "inactive_assays": inact,
                     "total_assays": act + inact,
                     "cyp_cns_assay_rows": len(cyp_rows),
                     "fetch_status": st, "query_date": QUERY_DATE})
        if cyp_rows:
            pd.DataFrame(cyp_rows).to_csv(
                PROC / "pubchem_bioassay_targeted.csv", mode="a", index=False,
                header=not (PROC / "pubchem_bioassay_targeted.csv").exists(),
                encoding="utf-8-sig")
    df = pd.DataFrame(rows)
    save_df(df, name, db="PubChem BioAssay",
            url="https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/assaysummary/JSON",
            version="live PUG REST",
            filter_rule="assay summary per CID; Active/Inactive counted; "
                        "CYP/CNS-target rows retained in pubchem_bioassay_targeted.csv")


# =========================================================================== #
# 2. ChEMBL
# =========================================================================== #
def db02_chembl():
    name = "chembl_activities.csv"
    if done(name):
        return
    base = "https://www.ebi.ac.uk/chembl/api/data"
    rows = []
    for inn, ik in IKS.items():
        if not ik or ik == "nan":
            continue
        js, _ = fetch(f"{base}/molecule.json",
                      params={"molecule_structures__standard_inchi_key": ik},
                      cache_name=f"chembl_mol_{ik}")
        mols = (js or {}).get("molecules", [])
        if not mols:
            ik14 = ik.split("-")[0]
            js14, _ = fetch(f"{base}/molecule.json",
                            params={"molecule_structures__standard_inchi_key__istartswith": ik14,
                                    "limit": 5},
                            cache_name=f"chembl_mol14_{ik14}")
            mols = (js14 or {}).get("molecules", [])
        if not mols:
            continue
        mid = mols[0]["molecule_chembl_id"]
        js2, st = fetch(f"{base}/activity.json",
                        params={"molecule_chembl_id": mid,
                                "standard_type__in": "Ki,IC50,EC50,Kd",
                                "limit": 1000},
                        cache_name=f"chembl_act_{mid}")
        for a in (js2 or {}).get("activities", []):
            if a.get("standard_units") != "nM" or a.get("standard_value") is None:
                continue
            rows.append({
                "inn": inn, "molecule_chembl_id": mid,
                "target_chembl_id": a.get("target_chembl_id"),
                "target_pref_name": a.get("target_pref_name"),
                "target_organism": a.get("target_organism"),
                "standard_type": a.get("standard_type"),
                "standard_value_nM": float(a["standard_value"]),
                "standard_relation": a.get("standard_relation"),
                "pchembl_value": a.get("pchembl_value"),
                "assay_description": str(a.get("assay_description"))[:140],
                "document_chembl_id": a.get("document_chembl_id"),
                "pmid": a.get("document_journal") and a.get("document_year"),
                "src_pmid": a.get("document_chembl_id"),
                "query_date": QUERY_DATE,
            })
    df = pd.DataFrame(rows)
    # attach UniProt accession per ChEMBL target
    from concurrent.futures import ThreadPoolExecutor
    tids = sorted(set(df["target_chembl_id"].dropna())) if len(df) else []

    def _one(t):
        js, _ = fetch(f"{base}/target/{t}.json", cache_name=f"chembl_tgt_{t}")
        comps = (js or {}).get("target_components", [])
        return t, (comps[0].get("accession") if comps else None)

    with ThreadPoolExecutor(max_workers=8) as ex:
        accs = dict(ex.map(_one, tids))
    print(f"  resolved {len(accs)} ChEMBL target accessions")
    if len(df):
        df["target_uniprot"] = df["target_chembl_id"].map(accs)
    save_df(df, name, db="ChEMBL",
            url="https://www.ebi.ac.uk/chembl/api/data/activity",
            version="ChEMBL REST (live)",
            filter_rule="lookup by standard InChIKey; Ki/IC50/EC50/Kd in nM only; "
                        "target UniProt accession resolved per target_chembl_id")


# =========================================================================== #
# 3. BindingDB
# =========================================================================== #
def db03_bindingdb():
    name = "bindingdb_assays.csv"
    if done(name):
        return
    uni = pd.read_csv(PROC / "uniprot_hgnc_map.csv") if (PROC / "uniprot_hgnc_map.csv").exists() else None
    targets = {}
    if uni is not None:
        targets = {r.gene_symbol: r.uniprot_ac for r in uni.itertuples()
                   if r.gene_symbol in ["OPRM1", "SLC6A4", "SLC6A3", "SLC6A2",
                                        "GABRA1", "DRD2", "HTR2A", "CYP2D6",
                                        "CYP3A4", "KCNH2"]}
    rows, fails = [], []
    rest_url = "https://bindingdb.org/rest/getLigandsByUniprots"
    legacy_url = "https://bindingdb.org/axis2/services/BDBService/getLigandsByUniprot"
    used_url = rest_url
    for gene, acc in targets.items():
        # Try official BindingDB REST endpoint (legacy axis2 SOAP bridge returns HTTP 404)
        js, st = fetch(rest_url, params={"uniprot": acc, "cutoff": "10000",
                                         "response": "application/json"},
                       timeout=90, cache_name=f"bdb_rest_{acc}")
        if not js:
            # Fallback attempt to legacy bridge with explicit response format
            js, st = fetch(legacy_url, params={"uniprot": acc, "cutoff": "10000",
                                               "code": "0",
                                               "response": "application/json"},
                           timeout=60, cache_name=f"bdb_legacy_{acc}")
        if not js:
            fails.append((gene, acc, st))
            continue
        # Note: BindingDB REST returns root key "getLindsByUniprotsResponse" (upstream spelling)
        payload = (js.get("getLindsByUniprotsResponse")
                   or js.get("getLigandsByUniprotsResponse")
                   or js.get("getLigandsByUniprotResponse")
                   or {})
        hits = payload.get("affinities", [])
        if isinstance(hits, dict):
            hits = [hits]
        for h in hits:
            ik = str(h.get("monomerid", ""))
            rows.append({
                "gene_symbol": gene, "target_uniprot": acc,
                "bindingdb_monomerid": ik,
                "smiles": str(h.get("smile", ""))[:120],
                "affinity_type": h.get("affinity_type"),
                "affinity_nM": h.get("affinity"),
                "pmid": h.get("pmid"), "query_date": QUERY_DATE})
    df = pd.DataFrame(rows)
    status = "ok" if len(df) else "unavailable"
    note = (f"Recovered via official BindingDB REST (/rest/getLigandsByUniprots, cutoff<=10000 nM) "
            f"for {len(targets) - len(fails)}/{len(targets)} UniProt targets after legacy axis2 SOAP 404"
            if len(df) else
            f"BindingDB REST and legacy SOAP returned no parsable payload for "
            f"{len(fails)} target queries: {fails[:3]}")
    fb = ("" if len(df) else
          "Official fallback used for quantitative affinity: ChEMBL REST "
          "(data/processed/chembl_activities.csv) + PubChem BioAssay dose-response "
          "(data/processed/pubchem_bioassay_targeted.csv). BindingDB bulk TSV "
          "(https://bindingdb.org/bind/downloads/) is the official alternative route.")
    save_df(df, name, db="BindingDB",
            url=used_url,
            version="BindingDB REST (/rest/getLigandsByUniprots)", status=status,
            note=note, fallback=fb,
            filter_rule="target-level query by UniProt AC (10 core CNS/PK targets, cutoff<=10000 nM); "
                        "legacy axis2 SOAP bridge returned HTTP 404 so official REST endpoint was used")


# =========================================================================== #
# 4. UniProt
# =========================================================================== #
def db04_uniprot():
    name = "uniprot_hgnc_map.csv"
    if done(name):
        return
    rows = []
    for g in GENES:
        js, st = fetch("https://rest.uniprot.org/uniprotkb/search",
                       params={"query": f"gene_exact:{g} AND organism_id:9606 "
                                        "AND reviewed:true",
                               "fields": "accession,id,gene_names,protein_name,"
                                         "xref_geneid,xref_hgnc,cc_function",
                               "size": 1},
                       cache_name=f"uniprot_{g}")
        res = (js or {}).get("results", [])
        if not res:
            rows.append({"gene_symbol": g, "uniprot_ac": "", "entrez_id": "",
                         "hgnc_id": "", "protein_name": "", "status": st})
            continue
        r = res[0]
        xr = r.get("uniProtKBCrossReferences", [])
        entrez = next((x["id"] for x in xr if x["database"] == "GeneID"), "")
        hgnc = next((x["id"] for x in xr if x["database"] == "HGNC"), "")
        rows.append({
            "gene_symbol": g, "uniprot_ac": r.get("primaryAccession", ""),
            "uniprot_id": r.get("uniProtkbId", ""),
            "entrez_id": entrez, "hgnc_id": hgnc,
            "protein_name": (r.get("proteinDescription", {})
                              .get("recommendedName", {})
                              .get("fullName", {}).get("value", ""))[:90],
            "gene_class": "PK" if g in PK_GENES else "PD",
            "status": st, "query_date": QUERY_DATE})
    save_df(pd.DataFrame(rows), name, db="UniProt",
            url="https://rest.uniprot.org/uniprotkb/search",
            version="UniProtKB (reviewed, Homo sapiens 9606)",
            filter_rule="gene_exact + reviewed:true; UniProt AC -> Entrez GeneID -> HGNC ID")


# =========================================================================== #
# 5. CTD
# =========================================================================== #
def db05_ctd():
    name = "ctd_chemical_gene.csv"
    if done(name):
        return
    rows, fails = [], []
    for inn in REG["inn"]:
        term = CAS.get(inn) or inn
        js, st = fetch("https://ctdbase.org/tools/batchQuery.go",
                       params={"inputType": "chem", "inputTerms": term,
                               "report": "cgixns", "format": "json",
                               "actionTypes": "ANY", "ontology": "ANY",
                               "queryNotes": ""},
                       timeout=300,
                       cache_name=f"ctd_{term.replace('/', '_')}")
        if not js:
            fails.append((inn, term, st))
            continue
        recs = js if isinstance(js, list) else js.get("data", [])
        for d in recs:
            oid = str(d.get("OrganismID", d.get("OrganismId", "")))
            if oid not in ("9606", "10090", "10116", ""):
                continue
            rows.append({
                "inn": inn, "query_term": term,
                "chemical_name": d.get("ChemicalName"),
                "mesh_id": d.get("ChemicalID") or d.get("ChemicalId"),
                "cas": d.get("CasRN"),
                "gene_symbol": d.get("GeneSymbol"),
                "gene_id": d.get("GeneID") or d.get("GeneId"),
                "organism": d.get("Organism"),
                "organism_id": d.get("OrganismID") or d.get("OrganismId"),
                "interaction": str(d.get("Interaction", ""))[:200],
                "interaction_actions": d.get("InteractionActions"),
                "pmids": str(d.get("PubMedIDs", d.get("PubMedIds", "")))[:200],
                "query_date": QUERY_DATE})
    df = pd.DataFrame(rows)
    save_df(df, name, db="CTD (Comparative Toxicogenomics Database)",
            url="https://ctdbase.org/tools/batchQuery.go",
            version="CTD batch query (curated chemical-gene interactions)",
            status="ok" if len(df) else "unavailable",
            note=f"{len(fails)} chemical queries returned no payload" if fails else "",
            fallback=("CTD bulk download CTD_chem_gene_ixns.tsv.gz "
                      "(https://ctdbase.org/downloads/) if batch API is throttled"),
            filter_rule="queried by INCB CAS where available (salt-name trap avoided); "
                        "restricted to human/mouse/rat curated interactions")


# =========================================================================== #
# 8. AOP-Wiki
# =========================================================================== #
def db08_aopwiki():
    name = "aop_wiki_network.csv"
    if done(name):
        return
    files = {"mie_ao": "aop_ke_mie_ao.tsv", "ker": "aop_ke_ker.tsv",
             "ec": "aop_ke_ec.tsv"}
    frames, fails = [], []
    for kind, fn in files.items():
        txt, st = fetch(f"https://aopwiki.org/downloads/{fn}", parse="text",
                        cache_name=f"aopwiki_{kind}")
        if not txt or len(txt) < 200:
            fails.append((fn, st))
            continue
        from io import StringIO
        d = pd.read_csv(StringIO(txt), sep="\t", header=None, dtype=str,
                        on_bad_lines="skip")
        d["file_kind"] = kind
        frames.append(d)
    if not frames:
        record_provenance(
            "AOP-Wiki", "https://aopwiki.org/downloads/", "n/a",
            "official TSV snapshots", 0, "data/processed/aop_wiki_network.csv",
            status="unavailable", note=f"downloads unreachable: {fails}",
            fallback="AOP-Wiki SPARQL endpoint https://aopwiki.rdf.bigcat-bioinformatics.org/sparql")
        pd.DataFrame().to_csv(PROC / name, index=False)
        print(f"[{name}] EMPTY - recorded as unavailable with fallback")
        return
    df = pd.concat(frames, ignore_index=True)
    cols = {0: "aop_id", 1: "ke_id", 2: "col2", 3: "col3", 4: "col4",
            5: "col5", 6: "col6", 7: "col7", 8: "col8"}
    df = df.rename(columns={c: cols[c] for c in df.columns if c in cols})
    df["query_date"] = QUERY_DATE
    save_df(df, name, db="AOP-Wiki",
            url="https://aopwiki.org/downloads/",
            version="official TSV snapshot (aop_ke_mie_ao / aop_ke_ker / aop_ke_ec)",
            filter_rule="full MIE/KE/AO + KER relation tables ingested; "
                        "neuro/respiratory AOPs selected downstream")


# =========================================================================== #
# 9. LINCS L1000
# =========================================================================== #
def db09_lincs():
    name = "lincs_signatures.csv"
    if done(name):
        return
    import re
    pat = re.compile(r"^(\S+)\s+(\S+)\s+(\S+)-(.+)-([\d.]+)$")
    # prefix aliases: LINCS stores clinical salt forms (e.g. "paroxetine hydrochloride")
    want = {i.lower(): i for i in REG["inn"]}
    if "query_name" in REG.columns:
        for r in REG.itertuples():
            qn = str(r.query_name).strip().lower()
            if qn and qn != "nan" and qn not in want:
                want[qn] = r.inn
    want.update({"methamphetamine": "METAMFETAMINE", "amphetamine": "AMFETAMINE",
                 "dextroamphetamine": "DEXAMFETAMINE", "meperidine": "PETHIDINE",
                 "mdma": "MDMA", "propoxyphene": "DEXTROPROPOXYPHENE",
                 "diethylpropion": "AMFEPRAMONE", "benzphetamine": "BENZFETAMINE",
                 "dronabinol": "DRONABINOL", "levmethamphetamine": "LEVMETAMFETAMINE"})

    def resolve(drug):
        d = drug.strip().lower()
        if d in want:
            return want[d]
        for k, v in want.items():
            if d.startswith(k + " ") or d.startswith(k + "-"):
                return v
        return None

    sigs = {}
    fails = []
    for lib, direction in (("LINCS_L1000_Chem_Pert_up", "up"),
                           ("LINCS_L1000_Chem_Pert_down", "dn")):
        txt, st = fetch("https://maayanlab.cloud/Enrichr/geneSetLibrary",
                        params={"mode": "text", "libraryName": lib},
                        parse="text", cache_name=f"enrichr_{lib}", timeout=600)
        if not txt:
            fails.append((lib, st))
            continue
        for line in txt.splitlines():
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            term = parts[0].strip()
            m = pat.match(term)
            if not m:
                continue
            _, cell, _time, drug, dose = m.groups()
            inn = resolve(drug)
            if not inn:
                continue
            genes = [g.split(",")[0] for g in parts[1:] if g.strip()]
            k = (inn, term)
            sigs.setdefault(k, {"cell": cell, "dose": dose, "time": _time,
                                "up": [], "dn": []})
            sigs[k][direction] = genes

    # secondary source: consensus signatures ("<drug> Up" / "<drug> Down"),
    # which cover compounds absent from the cell-line-resolved libraries
    txt, st = fetch("https://maayanlab.cloud/Enrichr/geneSetLibrary",
                    params={"mode": "text",
                            "libraryName": "LINCS_L1000_Chem_Pert_Consensus_Sigs"},
                    parse="text", cache_name="enrichr_LINCS_consensus", timeout=600)
    if not txt:
        fails.append(("LINCS_L1000_Chem_Pert_Consensus_Sigs", st))
    else:
        for line in txt.splitlines():
            parts = line.split("\t")
            if len(parts) < 3:
                continue
            term = parts[0].strip()
            low = term.lower()
            if low.endswith(" up"):
                direction, drug = "up", term[:-3]
            elif low.endswith(" down"):
                direction, drug = "dn", term[:-5]
            else:
                continue
            inn = resolve(drug)
            if not inn:
                continue
            genes = [g.split(",")[0] for g in parts[1:] if g.strip()]
            k = (inn, f"consensus-{drug.strip()}")
            sigs.setdefault(k, {"cell": "CONSENSUS", "dose": "consensus",
                                "time": "consensus", "up": [], "dn": []})
            sigs[k][direction] = genes
    rows = []
    for (inn, term), v in sigs.items():
        cell = v["cell"]
        rows.append({
            "inn": inn, "sig_id": term, "cell_id": cell,
            "cell_class": ("neural" if cell in ("NEU", "NPC", "SHSY5Y", "GI1")
                           else "hepatic" if cell == "HEPG2"
                           else "consensus" if cell == "CONSENSUS" else "other"),
            "pert_dose": v["dose"], "pert_time": v["time"],
            "n_up": len(v["up"]), "n_dn": len(v["dn"]),
            "up_genes": "|".join(v["up"][:200]),
            "dn_genes": "|".join(v["dn"][:200]),
            "query_date": QUERY_DATE})
    df = pd.DataFrame(rows)
    status = "ok" if len(df) else "unavailable"
    covered = df.inn.nunique() if len(df) else 0
    save_df(df, name, db="LINCS L1000 (CD signatures)",
            url="https://maayanlab.cloud/Enrichr/geneSetLibrary?libraryName=LINCS_L1000_Chem_Pert_up/down",
            version="LINCS L1000 Chem Pert up/down signature libraries (Ma'ayan lab)",
            status=status,
            note=f"{covered}/{len(REG)} pool compounds have an L1000 perturbagen signature"
                 + (f"; library download issues: {fails}" if fails else ""),
            fallback=("SigCom LINCS metadata API "
                      "https://maayanlab.cloud/sigcom-lincs/metadata-api/signatures/find "
                      "and CLUE.io Touchstone (https://clue.io/data) are the official "
                      "alternative routes"),
            filter_rule="perturbagen matched by compound name; signature terms parsed to "
                        "cell line/time/dose; neural (NEU/NPC/SHSY5Y/GI1) and hepatic "
                        "(HEPG2) cells prioritised at scoring time")


# =========================================================================== #
# 10. STRING
# =========================================================================== #
def db10_string():
    name = "string_ppi_edges.csv"
    if done(name):
        return
    ids = "%0d".join(GENES)
    js, st = fetch("https://string-db.org/api/json/network",
                   params={"identifiers": "\r".join(GENES), "species": 9606,
                           "required_score": 700, "caller_identity": "coursework"},
                   method="POST", cache_name="string_network_v1")
    rows = []
    for e in (js or []):
        rows.append({
            "protein_a": e.get("preferredName_A"), "protein_b": e.get("preferredName_B"),
            "combined_score": float(e.get("score", 0)) * 1000,
            "experimental_score": float(e.get("escore", 0)) * 1000,
            "database_score": float(e.get("dscore", 0)) * 1000,
            "textmining_score": float(e.get("tscore", 0)) * 1000,
            "query_date": QUERY_DATE})
    df = pd.DataFrame(rows)
    if len(df):
        df["evidence_class"] = [
            "experimental/database" if (a > 0 or b > 0) else "textmining_only"
            for a, b in zip(df.experimental_score, df.database_score)]
    save_df(df, name, db="STRING",
            url="https://string-db.org/api/json/network",
            version="STRING v12 API", status="ok" if len(df) else "unavailable",
            filter_rule="species=9606, required_score>=700; experimental/database "
                        "sub-scores separated from text-mining-only edges")


# =========================================================================== #
# 11+12. KEGG & Reactome
# =========================================================================== #
def db11_kegg_reactome():
    name = "kegg_reactome_pathways.csv"
    if done(name):
        return
    uni = pd.read_csv(PROC / "uniprot_hgnc_map.csv")
    rows = []
    # KEGG: entrez -> pathway
    txt, st = fetch("https://rest.kegg.jp/link/pathway/hsa", parse="text",
                    cache_name="kegg_link_pathway_hsa")
    names, _ = fetch("https://rest.kegg.jp/list/pathway/hsa", parse="text",
                     cache_name="kegg_list_pathway_hsa")
    pname = {}
    for line in (names or "").splitlines():
        if "\t" in line:
            k, v = line.split("\t", 1)
            pname[k.replace("path:", "")] = v
    kmap = {}
    for line in (txt or "").splitlines():
        if "\t" not in line:
            continue
        g, p = line.split("\t")
        kmap.setdefault(g.replace("hsa:", ""), []).append(p.replace("path:", ""))
    for r in uni.itertuples():
        eid = str(r.entrez_id) if not pd.isna(r.entrez_id) else ""
        for p in kmap.get(eid, []):
            rows.append({"gene_symbol": r.gene_symbol, "entrez_id": eid,
                         "source_db": "KEGG", "pathway_id": p,
                         "pathway_name": pname.get(p, ""), "query_date": QUERY_DATE})
    # Reactome: uniprot -> pathways
    for r in uni.itertuples():
        acc = str(r.uniprot_ac)
        if not acc or acc == "nan":
            continue
        js, _ = fetch(f"https://reactome.org/ContentService/data/mapping/UniProt/{acc}/pathways",
                      params={"species": "9606"}, cache_name=f"reactome_{acc}")
        for p in (js or [])[:40]:
            rows.append({"gene_symbol": r.gene_symbol, "entrez_id": r.entrez_id,
                         "source_db": "Reactome", "pathway_id": p.get("stId"),
                         "pathway_name": str(p.get("displayName"))[:110],
                         "query_date": QUERY_DATE})
    df = pd.DataFrame(rows)
    nk = int((df.source_db == "KEGG").sum()) if len(df) else 0
    nr = int((df.source_db == "Reactome").sum()) if len(df) else 0
    save_df(df, name)
    record_provenance("KEGG", "https://rest.kegg.jp/link/pathway/hsa",
                      "KEGG REST (hsa)",
                      "Entrez gene -> human pathway memberships", nk,
                      "data/processed/kegg_reactome_pathways.csv")
    record_provenance("Reactome",
                      "https://reactome.org/ContentService/data/mapping/UniProt/{acc}/pathways",
                      "Reactome ContentService", "UniProt AC -> human curated pathways",
                      nr, "data/processed/kegg_reactome_pathways.csv")
    print(f"  KEGG rows={nk}  Reactome rows={nr}")


# =========================================================================== #
# 13. ClinPGx / PharmGKB
# =========================================================================== #
def db13_clinpgx():
    name = "clinpgx_annotations.csv"
    if done(name):
        return
    pgx_genes = ["CYP2D6", "CYP3A4", "CYP2B6", "CYP2C19", "CYP1A2", "UGT2B7",
                 "ABCB1", "OPRM1", "SLC6A4", "COMT", "DRD2", "HTR2A", "CES1"]
    rows, fails = [], []
    host = "https://api.clinpgx.org/v1"
    for g in pgx_genes:
        js, st = fetch(f"{host}/data/clinicalAnnotation",
                       params={"location.genes.symbol": g, "view": "base"},
                       timeout=180, cache_name=f"clinpgx_{g}")
        data = (js or {}).get("data", []) if isinstance(js, dict) else (js or [])
        if not data:
            fails.append((g, st))
            continue
        for d in data:
            loc = d.get("location") or {}
            genes = ";".join(x.get("symbol", "") for x in (loc.get("genes") or []))
            chems = ";".join(x.get("name", "") for x in (d.get("relatedChemicals") or []))
            dis = ";".join(x.get("name", "") for x in (d.get("relatedDiseases") or []))
            lev = d.get("levelOfEvidence")
            lev = lev.get("term", "") if isinstance(lev, dict) else (lev or "")
            cats = d.get("phenotypeCategories") or []
            cats = ";".join(c.get("term", str(c)) if isinstance(c, dict) else str(c)
                            for c in cats)
            alleles = [a.get("allele", "") for a in (d.get("allelePhenotypes") or [])]
            rows.append({
                "clinical_annotation_id": d.get("accessionId") or d.get("id"),
                "gene_symbol": genes or g,
                "queried_gene": g,
                "variant_or_allele": loc.get("displayName", ""),
                "alleles": ";".join(a for a in alleles if a)[:160],
                "n_allele_rows": len(alleles),
                "evidence_level": lev,
                "phenotype_category": cats[:80],
                "related_chemicals": chems[:200], "related_diseases": dis[:140],
                "source_host": host, "query_date": QUERY_DATE})
    df = pd.DataFrame(rows)
    save_df(df, name, db="ClinPGx (PharmGKB)",
            url="https://api.clinpgx.org/v1/data/clinicalAnnotation",
            version="ClinPGx REST (PharmGKB successor)",
            status="ok" if len(df) else "unavailable",
            note=f"no annotations returned for: {fails}" if fails else "",
            fallback=("ClinPGx curated bulk downloads "
                      "https://www.clinpgx.org/downloads (clinical_annotations.tsv) "
                      "and CPIC guideline tables https://cpicpgx.org/guidelines/"),
            filter_rule="clinical annotations for 13 pharmacogenes; unique gene count "
                        "always reported separately from allele-annotation row count")


# =========================================================================== #
# 14. Open Targets
# =========================================================================== #
def db14_opentargets():
    name = "opentargets_psych_genes.csv"
    if done(name):
        return
    q = """query($efo:String!,$i:Int!){
      disease(efoId:$efo){ id name
        associatedTargets(page:{index:$i,size:500}){
          count rows{ score datatypeScores{id score}
            target{ id approvedSymbol } } } } }"""
    rows, fails = [], []
    for label, efo in PSYCH_DISEASES.items():
        for page in (0, 1, 2):
            js, st = fetch("https://api.platform.opentargets.org/api/v4/graphql",
                           method="POST",
                           json_body={"query": q, "variables": {"efo": efo, "i": page}},
                           cache_name=f"ot_{efo}_{page}")
            d = ((js or {}).get("data") or {}).get("disease")
            if not d:
                fails.append((label, efo, st))
                break
            for r in d["associatedTargets"]["rows"]:
                gen = {x["id"]: x["score"] for x in (r.get("datatypeScores") or [])}
                rows.append({
                    "disease": label, "efo_id": efo,
                    "disease_class": DISEASE_CLASS.get(label, ""),
                    "ensembl_id": r["target"]["id"],
                    "gene_symbol": r["target"]["approvedSymbol"],
                    "overall_score": r["score"],
                    "genetic_association": gen.get("genetic_association"),
                    "known_drug": gen.get("known_drug"),
                    "literature": gen.get("literature"),
                    "query_date": QUERY_DATE})
    df = pd.DataFrame(rows).drop_duplicates(["disease", "gene_symbol"])
    save_df(df, name, db="Open Targets Platform",
            url="https://api.platform.opentargets.org/api/v4/graphql",
            version="Open Targets GraphQL v4",
            status="ok" if len(df) else "unavailable",
            note=str(fails[:3]) if fails else "",
            fallback="Open Targets FTP parquet releases https://platform.opentargets.org/downloads",
            filter_rule="top 1500 associated targets per nervous-system EFO/MONDO/HP "
                        "term (central psychiatric/addiction, nociceptive and "
                        "peripheral classes); score>=0.3 applied at enrichment time")


# =========================================================================== #
# 15. ClinicalTrials.gov
# =========================================================================== #
def db15_clinicaltrials():
    name = "clinicaltrials_matches.csv"
    if done(name):
        return
    focus = ["methadone", "oxycodone", "fentanyl", "morphine", "alprazolam",
             "diazepam", "midazolam", "methamphetamine", "methylphenidate",
             "paroxetine", "fluoxetine", "bupropion", "quetiapine", "clozapine",
             "duloxetine", "amitriptyline"]
    rows, fails = [], []
    for d in focus:
        js, st = fetch("https://clinicaltrials.gov/api/v2/studies",
                       params={"query.intr": d,
                               "query.cond": "depression OR schizophrenia OR "
                                             "bipolar OR ADHD OR substance use disorder",
                               "pageSize": 60,
                               "fields": "NCTId,BriefTitle,OverallStatus,Phase,"
                                         "Condition,InterventionName,EligibilityCriteria,"
                                         "EnrollmentCount,StudyType"},
                       cache_name=f"ctgov_{d}")
        if not js:
            fails.append((d, st))
            continue
        for s in js.get("studies", []):
            ps = s.get("protocolSection", {})
            idm = ps.get("identificationModule", {})
            elig = ps.get("eligibilityModule", {}).get("eligibilityCriteria", "")
            conds = ps.get("conditionsModule", {}).get("conditions", [])
            ivs = [i.get("name", "") for i in
                   ps.get("armsInterventionsModule", {}).get("interventions", [])]
            low = elig.lower()
            rows.append({
                "drug_query": d, "nct_id": idm.get("nctId"),
                "brief_title": str(idm.get("briefTitle", ""))[:120],
                "status": ps.get("statusModule", {}).get("overallStatus"),
                "phase": ";".join(ps.get("designModule", {}).get("phases", []) or []),
                "conditions": ";".join(conds)[:110],
                "interventions": ";".join(ivs)[:110],
                "enrollment": (ps.get("designModule", {}).get("enrollmentInfo", {}) or {}).get("count"),
                "excludes_opioid_or_benzo_couse": any(
                    k in low for k in ["opioid", "benzodiazepine", "substance abuse",
                                       "substance use disorder", "drug dependence"]),
                "excludes_suicidality": "suicid" in low,
                "query_date": QUERY_DATE})
    df = pd.DataFrame(rows).drop_duplicates("nct_id")
    save_df(df, name, db="ClinicalTrials.gov",
            url="https://clinicaltrials.gov/api/v2/studies",
            version="CTG API v2", status="ok" if len(df) else "unavailable",
            note=str(fails[:3]) if fails else "",
            filter_rule="intervention = focal drug AND condition in {MDD, schizophrenia, "
                        "bipolar, ADHD, SUD}; co-use/AE exclusion criteria flagged by regex")


# =========================================================================== #
# 16. openFDA FAERS
# =========================================================================== #
def db16_faers():
    name = "openfda_faers_signals.csv"
    if done(name):
        return
    pairs = [("methadone", "alprazolam"), ("methadone", "diazepam"),
             ("oxycodone", "alprazolam"), ("fentanyl", "midazolam"),
             ("morphine", "diazepam"), ("oxycodone", "paroxetine"),
             ("codeine", "paroxetine"), ("methamphetamine", "paroxetine"),
             ("methylphenidate", "fluoxetine"), ("hydrocodone", "fluoxetine"),
             ("oxycodone", "quetiapine"), ("hydromorphone", "lorazepam"),
             ("buprenorphine", "alprazolam"), ("codeine", "bupropion")]
    aes = CNS_AES + [NEG_CONTROL_AE]
    rows, fails = [], []

    def count(q):
        js, st = fetch("https://api.fda.gov/drug/event.json",
                       params={"search": q, "limit": 1},
                       cache_name="faers_" + str(abs(hash(q)))[:16])
        if js and "meta" in js:
            return int(js["meta"]["results"]["total"]), st
        return 0, st

    for a, b in pairs:
        da = f'patient.drug.openfda.generic_name:"{a}"'
        db_ = f'patient.drug.openfda.generic_name:"{b}"'
        for ae in aes:
            rx = f'patient.reaction.reactionmeddrapt:"{ae}"'
            n11, s = count(f"{da} AND {db_} AND {rx}")
            n10, _ = count(f"{da} AND NOT {db_} AND {rx}")
            n01, _ = count(f"NOT {da} AND {db_} AND {rx}")
            tot_ab, _ = count(f"{da} AND {db_}")
            tot_a, _ = count(f"{da} AND NOT {db_}")
            tot_b, _ = count(f"NOT {da} AND {db_}")
            if tot_ab == 0 and n11 == 0:
                fails.append((a, b, ae, s))
            rows.append({
                "drug_a": a, "drug_b": b, "adverse_event": ae,
                "is_negative_control": ae == NEG_CONTROL_AE,
                "n_AB_event": n11, "n_A_only_event": n10, "n_B_only_event": n01,
                "n_AB_total": tot_ab, "n_A_only_total": tot_a,
                "n_B_only_total": tot_b, "query_date": QUERY_DATE})
    df = pd.DataFrame(rows)
    save_df(df, name, db="openFDA FAERS",
            url="https://api.fda.gov/drug/event.json",
            version="openFDA drug/event (live index)",
            status="ok" if len(df) else "unavailable",
            filter_rule="generic_name co-exposure contingency counts for 6 CNS AEs "
                        "+ negative control 'rash'; ROR/Omega computed in 04_")


# =========================================================================== #
# 17. GTEx v8
# =========================================================================== #
def db17_gtex():
    name = "gtex_tissue_tpm.csv"
    if done(name):
        return
    tissues = ["Liver", "Brain_Cortex", "Brain_Hippocampus", "Brain_Amygdala",
               "Brain_Cerebellum", "Brain_Substantia_nigra",
               "Brain_Spinal_cord_cervical_c-1"]
    rows, fails = [], []
    for g in GENES:
        js, _ = fetch("https://gtexportal.org/api/v2/reference/gene",
                      params={"geneId": g, "gencodeVersion": "v26",
                              "genomeBuild": "GRCh38/hg38"},
                      cache_name=f"gtex_gene_{g}")
        data = (js or {}).get("data", [])
        if not data:
            fails.append(g)
            continue
        gid = data[0].get("gencodeId")
        js2, st = fetch("https://gtexportal.org/api/v2/expression/medianGeneExpression",
                        params={"gencodeId": gid, "datasetId": "gtex_v8",
                                "tissueSiteDetailId": tissues},
                        cache_name=f"gtex_expr_{g}")
        for d in (js2 or {}).get("data", []):
            rows.append({"gene_symbol": g, "gencode_id": gid,
                         "tissue": d.get("tissueSiteDetailId"),
                         "median_tpm": d.get("median"),
                         "gene_class": "PK" if g in PK_GENES else "PD",
                         "query_date": QUERY_DATE})
    df = pd.DataFrame(rows)
    save_df(df, name, db="GTEx v8",
            url="https://gtexportal.org/api/v2/expression/medianGeneExpression",
            version="GTEx v8 (gencode v26, GRCh38)",
            status="ok" if len(df) else "unavailable",
            note=f"unresolved gene ids: {fails[:6]}" if fails else "",
            filter_rule="median TPM for Liver + 6 CNS regions")


# =========================================================================== #
# 18. DailyMed + PubMed
# =========================================================================== #
def db18_dailymed_pubmed():
    name = "pubmed_dailymed_evidence.csv"
    if done(name):
        return
    # Every compound in the screening pool is queried, not a hand-picked subset:
    # a partial sweep would leave unqueried ("-") cells in the Fig. 1A evidence
    # matrix that are indistinguishable from a genuine absence of evidence.
    # One row per pool compound. Two INCB entries (METAMFETAMINE and
    # METAMFETAMINE RACEMATE) share a query name; both get a row, and the
    # second one is served from the disk cache rather than re-queried.
    pool = [(str(r.inn).strip().upper(),
             (str(r.query_name or "").strip().lower() or str(r.inn).strip().lower()))
            for r in REG.itertuples()]
    rows = []
    for inn, d in pool:
        js, st = fetch("https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json",
                       params={"drug_name": d, "pagesize": 5},
                       cache_name=f"dailymed_{d}")
        spls = (js or {}).get("data", [])
        setid = spls[0].get("setid") if spls else ""
        title = str(spls[0].get("title", ""))[:140] if spls else ""
        boxed = any(k in title.lower() for k in
                    ["boxed", "warning"]) if title else False
        # PubMed: human interaction / toxicity literature count
        term = (f'("{d}"[Title/Abstract]) AND (drug interaction[Title/Abstract] OR '
                'toxicity[Title/Abstract]) AND humans[MeSH Terms]')
        js2, st2 = fetch("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                         params={"db": "pubmed", "term": term, "retmax": 20,
                                 "retmode": "json"},
                         cache_name=f"pubmed_{d}")
        res = (js2 or {}).get("esearchresult", {})
        rows.append({
            "drug": d, "inn": inn,
            "dailymed_setid": setid, "dailymed_title": title,
            "dailymed_spl_count": len(spls), "label_warning_flag": boxed,
            "pubmed_human_interaction_count": int(res.get("count", 0) or 0),
            "pubmed_sample_pmids": ";".join(res.get("idlist", [])[:10]),
            "dailymed_status": st, "pubmed_status": st2,
            "indexing_caveat": "abstracts must be inspected; in-silico simulations "
                               "are mis-indexed as clinical studies",
            "query_date": QUERY_DATE})
    df = pd.DataFrame(rows)
    save_df(df, name, db="DailyMed",
            url="https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json",
            version="DailyMed REST v2",
            filter_rule="SPL label lookup by generic drug name")
    record_provenance("PubMed (NCBI E-utilities)",
                      "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                      "E-utilities live",
                      'Title/Abstract drug AND (drug interaction OR toxicity) AND humans[MeSH]',
                      int(df["pubmed_human_interaction_count"].sum()),
                      "data/processed/pubmed_dailymed_evidence.csv")


def main():
    banner("Phase 1 | 18-database collection")
    steps = [db04_uniprot, db01_pubchem_bioassay, db02_chembl, db03_bindingdb,
             db05_ctd, db08_aopwiki, db09_lincs, db10_string, db11_kegg_reactome,
             db13_clinpgx, db14_opentargets, db15_clinicaltrials, db16_faers,
             db17_gtex, db18_dailymed_pubmed]
    for fn in steps:
        print(f"\n>>> {fn.__name__}")
        try:
            fn()
        except Exception as e:  # noqa: BLE001
            print(f"  !! {fn.__name__} failed: {type(e).__name__}: {str(e)[:200]}")
            record_provenance(fn.__name__, "", "", "", 0, "", status="error",
                              note=f"{type(e).__name__}: {str(e)[:200]}")
    banner("provenance summary")
    p = json.loads((Path(__file__).resolve().parents[1] /
                    "data" / "data_provenance.json").read_text(encoding="utf-8"))
    for k, v in p["databases"].items():
        print(f"  {k:46s} rows={v['row_count']:>7}  {v['status']}")
    print(f"  TOTAL databases recorded: {len(p['databases'])}")


if __name__ == "__main__":
    main()
