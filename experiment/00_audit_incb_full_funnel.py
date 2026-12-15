"""Stage-0 Funnel Audit across the ENTIRE INCB Yellow List 65th + Green List 36th (~354 entries)
against all 21 project databases.

Non-destructive:
  - Does NOT modify existing reports, skill/, verified_facts.json, data_provenance.json,
    or existing data/processed/*.csv files.
  - Reads existing local files/caches where available and stores new audit caches under
    data/cache/funnel_audit/.
  - Outputs: experiment/incb_full_funnel_audit.csv
"""
from __future__ import annotations

import hashlib
import io
import json
import re
import sys
import time
import zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
import requests
from rdkit import Chem, RDLogger
from rdkit.Chem.inchi import MolToInchiKey

RDLogger.DisableLog("rdApp.*")

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROC = ROOT / "data" / "processed"
CACHE = ROOT / "data" / "cache"
ACACHE = CACHE / "funnel_audit"
EXP = ROOT / "experiment"
ACACHE.mkdir(parents=True, exist_ok=True)

XLSX = RAW / "incb_pubchem_crosswalk.xlsx"
OUT_CSV = EXP / "incb_full_funnel_audit.csv"

UA = {"User-Agent": "academic-research-client/1.0 (INCB Stage-0 funnel audit)"}

# --------------------------------------------------------------------------- #
# INCB Exclusion Audit Rules (matching 00_build_compound_registry.py + incb_course_reference_guide.md)
# --------------------------------------------------------------------------- #
EXPLICIT_EXCLUSIONS = {
    "NC 001": "plant_material_mixture (CANNABIS)",
    "NC 008": "plant_material_mixture (CANNABIS RESIN, EXTRACTS and TINCTURES)",
    "NC 003": "plant_material_mixture (COCA LEAF)",
    "NC 020": "process_mixture (CONCENTRATE OF POPPY STRAW)",
    "NO 001": "plant_derived_mixture (OPIUM)",
    "PM 017": "structural_ambiguity (4-methylaminorex cis stereochemistry unconfirmed)",
    "PT 002": "structural_ambiguity (TETRAHYDRO-CANNABINOL multi-isomer entry)",
}
STAT_CODE_RE = re.compile(r"^(NC 0[2-6]\d|NX 0\d0)$")

# Known CAS typos in INCB PDF/Excel
CAS_FIX = {
    "PC 016": "33887-02-4",  # clonazolam printed as 33887-0-4
}

# Known INN -> USAN / clinical / standard full-name aliases (and abbreviation-trap overrides)
MANUAL_ALIASES: dict[str, list[str]] = {
    "AMFETAMINE": ["amphetamine", "amfetamine"],
    "DEXAMFETAMINE": ["dextroamphetamine", "dexamfetamine"],
    "LEVAMFETAMINE": ["levoamphetamine", "levamfetamine"],
    "METAMFETAMINE": ["methamphetamine", "metamfetamine"],
    "METAMFETAMINE RACEMATE": ["methamphetamine", "metamfetamine"],
    "BENZFETAMINE": ["benzphetamine", "benzfetamine"],
    "ETILAMFETAMINE": ["etilamfetamine", "ethylamphetamine"],
    "PETHIDINE": ["meperidine", "pethidine"],
    "HEROIN": ["heroin", "diamorphine", "diacetylmorphine"],
    "MDMA": ["3,4-methylenedioxymethamphetamine", "mdma", "midomafetamine"],
    "DMA": ["2,5-dimethoxyamphetamine"],
    "DOC": ["4-chloro-2,5-dimethoxyamphetamine"],
    "PMA": ["4-methoxyamphetamine", "para-methoxyamphetamine"],
    "DET": ["N,N-diethyltryptamine"],
    "DMT": ["N,N-dimethyltryptamine"],
    "DMHP": ["dimethylheptylpyran"],
    "DOB": ["2,5-dimethoxy-4-bromoamphetamine", "brolamfetamine"],
    "DOM": ["2,5-dimethoxy-4-methylamphetamine"],
    "STP, DOM": ["2,5-dimethoxy-4-methylamphetamine"],
    "MDA": ["3,4-methylenedioxyamphetamine", "tenamfetamine"],
    "MDE": ["3,4-methylenedioxyethylamphetamine"],
    "PCP": ["phencyclidine"],
    "PHP, PCPY": ["rolicyclidine"],
    "TCP": ["tenocyclidine"],
    "GHB": ["sodium oxybate", "gamma-hydroxybutyric acid", "4-hydroxybutyric acid"],
    # INCB Green List 36th prints PG 002 as "gamma-HYDROXYBUTIRIC ACID" (source typo)
    "GAMMA-HYDROXYBUTIRIC ACID": ["sodium oxybate", "gamma-hydroxybutyric acid",
                                  "GHB", "4-hydroxybutyric acid", "oxybate sodium"],
    "BZP": ["1-benzylpiperazine", "benzylpiperazine"],
    "2C-B": ["2,5-dimethoxy-4-bromophenethylamine", "2C-B"],
    "4-MTA": ["4-methylthioamphetamine"],
    "PMMA": ["para-methoxymethamphetamine", "4-methoxymethamphetamine"],
    "MPPP": ["1-methyl-4-phenyl-4-propionoxypiperidine"],
    "PEPAP": ["1-phenethyl-4-phenyl-4-acetoxypiperidine"],
    "(+)-LYSERGIDE": ["lysergide", "lysergic acid diethylamide", "lsd"],
    "DELTA-9-TETRAHYDROCANNABINOL AND ITS STEREOCHEMICAL VARIANTS": [
        "dronabinol", "delta-9-tetrahydrocannabinol", "tetrahydrocannabinol"
    ],
    "DRONABINOL": ["dronabinol", "delta-9-tetrahydrocannabinol"],
    "BROLAMFETAMINE (DOB)": ["brolamfetamine", "2,5-dimethoxy-4-bromoamphetamine"],
    "TENAMFETAMINE (MDA)": ["tenamfetamine", "3,4-methylenedioxyamphetamine"],
    "PHENCYCLIDINE": ["phencyclidine"],
    "MEPROBAMATE": ["meprobamate"],
    "ZOLPIDEM": ["zolpidem"],
    "BUPRENORPHINE": ["buprenorphine"],
    "METHYLPHENIDATE": ["methylphenidate"],
    "PHENOBARBITAL": ["phenobarbital"],
    "AMOBARBITAL": ["amobarbital"],
    "SECOBARBITAL": ["secobarbital"],
    "PENTOBARBITAL": ["pentobarbital"],
    "BUTALBITAL": ["butalbital"],
    "TRIAZOLAM": ["triazolam"],
    "TEMAZEPAM": ["temazepam"],
    "OXAZEPAM": ["oxazepam"],
    "CHLORDIAZEPOXIDE": ["chlordiazepoxide"],
    "CLORAZEPATE": ["clorazepate"],
    "FLURAZEPAM": ["flurazepam"],
    "ESTAZOLAM": ["estazolam"],
    "FLUNITRAZEPAM": ["flunitrazepam"],
    "NITRAZEPAM": ["nitrazepam"],
    "BROMAZEPAM": ["bromazepam"],
    "CLOBAZAM": ["clobazam"],
    "ALPRAZOLAM": ["alprazolam"],
    "DIAZEPAM": ["diazepam"],
    "MIDAZOLAM": ["midazolam"],
    "LORAZEPAM": ["lorazepam"],
    "CLONAZEPAM": ["clonazepam"],
    "METHADONE": ["methadone"],
    "FENTANYL": ["fentanyl"],
    "MORPHINE": ["morphine"],
    "CODEINE": ["codeine"],
    "OXYCODONE": ["oxycodone"],
    "HYDROCODONE": ["hydrocodone"],
    "HYDROMORPHONE": ["hydromorphone"],
    "OXYMORPHONE": ["oxymorphone"],
    "DIHYDROCODEINE": ["dihydrocodeine"],
    "ALFENTANIL": ["alfentanil"],
    "SUFENTANIL": ["sufentanil"],
    "REMIFENTANIL": ["remifentanil"],
    "COCAINE": ["cocaine"],
    "TAPENTADOL": ["tapentadol"],
    "TRAMADOL": ["tramadol"],
    "KETAMINE": ["ketamine"],
    "PHENTERMINE": ["phentermine"],
    "PHENDIMETRAZINE": ["phendimetrazine"],
    "DIETHYLPROPION": ["diethylpropion", "amfepramone"],
    "AMFEPRAMONE": ["diethylpropion", "amfepramone"],
    "MAZINDOL": ["mazindol"],
    "PEMOLINE": ["pemoline"],
    "MODAFINIL": ["modafinil"],
    "PENTAZOCINE": ["pentazocine"],
    "BUTORPHANOL": ["butorphanol"],
    "DIPHENOXYLATE": ["diphenoxylate"],
    "DEXTROPROPOXYPHENE": ["propoxyphene", "dextropropoxyphene"],
    "LEVORPHANOL": ["levorphanol"],
    "TILIDINE": ["tilidine"],
    "NICOMORPHINE": ["nicomorphine"],
    "ETHYLMORPHINE": ["ethylmorphine"],
    "PHOLCODINE": ["pholcodine"],
    "THEBAINE": ["thebaine"],
    "CATHINE": ["cathine", "norpseudoephedrine"],
    "FENCAMFAMIN": ["fencamfamin", "fencamfamine"],
    "FENPROPOREX": ["fenproporex"],
    "MEFENOREX": ["mefenorex"],
    "MESOCARB": ["mesocarb"],
    "PIPRADROL": ["pipradrol"],
    "LEFETAMINE": ["lefetamine"],
    "PROPYLHEXEDRINE": ["propylhexedrine"],
    "PYROVALERONE": ["pyrovalerone"],
    "ETCLORVYNOL": ["ethchlorvynol"],
    "ETHCHLORVYNOL": ["ethchlorvynol"],
    "ETHINAMATE": ["ethinamate"],
    "GLUTETHIMIDE": ["glutethimide"],
    "METHAQUALONE": ["methaqualone"],
    "MECLOQUALONE": ["mecloqualone"],
    "METHYPRYLON": ["methyprylon"],
}

CORE5 = ["METHADONE", "FENTANYL", "MIDAZOLAM", "LORAZEPAM", "MDMA"]

# AOP-Wiki gene->KE ontology synonyms (copied from 03_integrate_network_score.py)
AOP_SYNONYMS = {
    "OPRM1": ["mu opioid receptor", "mu-opioid", "opioid receptor, mu", "oprm"],
    "OPRK1": ["kappa opioid receptor", "opioid receptor, kappa"],
    "OPRD1": ["delta opioid receptor", "opioid receptor, delta"],
    "SLC6A4": ["serotonin transporter", "5-ht transporter", "sert"],
    "SLC6A3": ["dopamine transporter", "dat"],
    "SLC6A2": ["norepinephrine transporter", "noradrenaline transporter"],
    "SLC18A2": ["vesicular monoamine transporter", "vmat"],
    "DRD2": ["dopamine receptor", "dopamine d2"],
    "DRD1": ["dopamine d1"],
    "HTR2A": ["5-ht2a", "serotonin receptor", "serotonin 2a"],
    "HTR1A": ["5-ht1a"],
    "GABRA1": ["gaba-a receptor", "gabaa receptor", "gaba a receptor", "gamma-aminobutyric acid receptor"],
    "GABRA2": ["gaba-a receptor", "gabaa receptor"],
    "GABRA3": ["gaba-a receptor", "gabaa receptor"],
    "GABRA5": ["gaba-a receptor", "gabaa receptor"],
    "GABRB2": ["gaba-a receptor"],
    "GABRG2": ["gaba-a receptor"],
    "GRIN1": ["nmda receptor", "n-methyl-d-aspartate"],
    "GRIN2B": ["nmda receptor", "n-methyl-d-aspartate"],
    "KCNH2": ["herg", "potassium channel", "ikr"],
    "CHRNA4": ["nicotinic acetylcholine receptor"],
    "CHRM1": ["muscarinic acetylcholine receptor"],
    "MAOA": ["monoamine oxidase"],
    "MAOB": ["monoamine oxidase"],
    "TH": ["tyrosine hydroxylase"],
    "COMT": ["catechol-o-methyltransferase"],
    "BDNF": ["brain-derived neurotrophic factor"],
    "CASP3": ["caspase", "apoptosis"],
    "GFAP": ["astrocyte activation", "gliosis"],
    "TNF": ["tumor necrosis factor", "neuroinflammation"],
    "IL1B": ["interleukin-1", "neuroinflammation"],
    "IL6": ["interleukin-6", "neuroinflammation"],
    "NFE2L2": ["nrf2", "oxidative stress"],
    "HMOX1": ["heme oxygenase", "oxidative stress"],
    "SOD1": ["superoxide dismutase", "oxidative stress"],
    "SOD2": ["superoxide dismutase", "oxidative stress"],
    "NOS1": ["nitric oxide synthase"],
    "NOS2": ["nitric oxide synthase"],
    "CNR1": ["cannabinoid receptor"],
    "SIGMAR1": ["sigma receptor"],
    "ADRA1A": ["adrenergic receptor"],
    "HRH1": ["histamine receptor"],
    "CYP2D6": ["cytochrome p450"],
    "CYP3A4": ["cytochrome p450"],
    "CYP2B6": ["cytochrome p450"],
    "CYP2C19": ["cytochrome p450"],
    "ABCB1": ["p-glycoprotein", "efflux transporter"],
    "ACHE": ["acetylcholinesterase"],
    "ESR1": ["estrogen receptor"],
    "AR": ["androgen receptor"],
    "NR1I2": ["pregnane x receptor", "pxr"],
    "NR1I3": ["constitutive androstane receptor"],
    "AHR": ["aryl hydrocarbon receptor"],
    "PPARA": ["ppar", "peroxisome proliferator"],
    "PPARG": ["ppar", "peroxisome proliferator"],
    "SCN1A": ["sodium channel", "voltage-gated sodium"],
    "SCN5A": ["sodium channel", "voltage-gated sodium"],
    "CACNA1C": ["calcium channel"],
    "TP53": ["p53"],
}


# --------------------------------------------------------------------------- #
# Resilient HTTP with funnel_audit disk cache (also checks shared data/cache)
# --------------------------------------------------------------------------- #
_SESSION = requests.Session()
_SESSION.headers.update(UA)


def _hash_key(*parts) -> str:
    blob = json.dumps(parts, sort_keys=True, default=str)
    return hashlib.sha256(blob.encode()).hexdigest()[:24]


def cached_request(
    url: str,
    *,
    method: str = "GET",
    params=None,
    data=None,
    json_body=None,
    parse: str = "json",
    cache_key: str | None = None,
    shared_cache_key: str | None = None,
    timeout: int = 45,
    sleep: float = 0.0,
    max_retry: int = 3,
    cache_404: bool = False,
):
    """Fetch URL with disk cache under data/cache/funnel_audit/."""
    if shared_cache_key:
        scf = CACHE / f"{shared_cache_key}.cache"
        if scf.exists():
            txt = scf.read_text(encoding="utf-8", errors="replace")
            return _parse(txt, parse), "shared_cache"

    ck = cache_key or _hash_key(method, url, params, data, json_body)
    cf = ACACHE / f"{ck}.cache"
    if cf.exists():
        if parse == "bytes":
            return cf.read_bytes(), "cached"
        txt = cf.read_text(encoding="utf-8", errors="replace")
        if txt == "__HTTP_404__":
            return None, "cached_404"
        return _parse(txt, parse), "cached"

    last = ""
    for attempt in range(max_retry):
        try:
            if sleep > 0:
                time.sleep(sleep)
            r = _SESSION.request(
                method, url, params=params, data=data, json=json_body, timeout=timeout
            )
            if r.status_code == 404:
                if cache_404:
                    cf.write_text("__HTTP_404__", encoding="utf-8")
                return None, "http_404"
            if 400 <= r.status_code < 500 and r.status_code != 429:
                return None, f"http_{r.status_code}"
            if r.status_code in (429, 500, 502, 503, 504):
                last = f"http_{r.status_code}"
                time.sleep((2.0 ** (attempt + 1)) + 0.5)
                continue
            r.raise_for_status()
            if parse == "bytes":
                cf.write_bytes(r.content)
                return r.content, "live"
            cf.write_text(r.text, encoding="utf-8")
            return _parse(r.text, parse), "live"
        except Exception as e:  # noqa: BLE001
            last = f"{type(e).__name__}: {str(e)[:100]}"
            time.sleep(1.5 ** (attempt + 1))
    return None, f"failed({last})"


def _parse(txt, parse):
    if parse == "json":
        try:
            return json.loads(txt)
        except Exception:  # noqa: BLE001
            return None
    return txt


# --------------------------------------------------------------------------- #
# Name / Alias Helpers
# --------------------------------------------------------------------------- #
def _strip_footnote(s: str) -> str:
    """Drop an INCB PDF footnote marker glued to a name (LEVORPHANOL2 -> LEVORPHANOL).

    Only digits attached directly to a letter at the very end are removed, so
    locant-bearing chemical names (2C-B, 5F-ADB, PMA-6) are untouched unless the
    trailing run really is a footnote index.
    """
    return re.sub(r"(?<=[A-Za-z])\d+$", "", str(s or "").strip())


def _split_multi_inn(s: str) -> list[str]:
    """Split comma-co-listed INN variants ("phenazepam, fenazepam").

    The split ignores commas that are immediately followed by a digit, so
    locants inside systematic names ("3,4-methylenedioxypyrovalerone") survive.
    """
    parts = [p.strip() for p in re.split(r",(?!\d)", str(s or ""))]
    return [p for p in parts if p]


def build_aliases(row) -> list[str]:
    """Return ordered list of clean, unambiguous query names (USAN/FDA first)."""
    inn_raw = str(row["inn"]).strip()
    inn_up = inn_raw.upper()
    out: list[str] = []

    def add(s: str):
        s = re.sub(r"\s+", " ", str(s or "").strip())
        if not s or s.lower() == "nan":
            return
        # strip trailing footnote digits only when attached to letters like OPIUM3
        if s.lower() not in [x.lower() for x in out]:
            out.append(s)

    # 1. Manual aliases (handles USAN & abbreviation traps first!)
    if inn_up in MANUAL_ALIASES:
        for a in MANUAL_ALIASES[inn_up]:
            add(a)

    # 2. If lookup key in Excel is a non-CAS full synonym/name (e.g. DMA -> 2,5-dimethoxyamphetamine)
    lk = str(row.get("lookup_key", "") or "").strip()
    if lk and lk.lower() != "nan" and not re.match(r"^\d+-\d+-\d+$", lk):
        add(lk)

    # 3. Clean INN itself (skip short ambiguous <=4-char abbreviations if we already have full name)
    # Extract parenthetical alternative if any: e.g., "ACRYLOYLFENTANYL (ACRYLFENTANYL)"
    # Each comma-co-listed variant is handled separately, and an INCB footnote
    # marker glued to the end of a name is stripped before querying.
    for variant in _split_multi_inn(inn_raw):
        m_par = re.match(r"^(.+?)\s*\(([^()]+)\)\s*$", variant)
        names = ([m_par.group(1).strip(), m_par.group(2).strip()]
                 if m_par else [variant])
        for n in names:
            n = _strip_footnote(n)
            if len(n) >= 5 or not out:
                add(n.lower())

    # 4. Automatic INN -> USAN substitutions (amfetamine -> amphetamine, fetamine -> phetamine)
    for cand in list(out):
        low = cand.lower()
        if "amfetamine" in low:
            add(low.replace("amfetamine", "amphetamine"))
        if "fetamine" in low and "amphetamine" not in low:
            add(low.replace("fetamine", "phetamine"))

    # 5. Other common names column from Excel
    other = str(row.get("other_name", "") or "").strip()
    if other and other.lower() != "nan":
        for tok in re.split(r"[;/,]", other):
            tok = tok.strip()
            if len(tok) >= 5:
                add(tok.lower())

    # Deduplicate case-insensitively while preserving order
    seen, final = set(), []
    for x in out:
        k = x.lower()
        if k not in seen:
            seen.add(k)
            final.append(x)
    return final


# --------------------------------------------------------------------------- #
# Step 1: Load INCB Yellow 65th + Green 36th, Deduplicate, Exclude, Verify CID
# --------------------------------------------------------------------------- #
def step1_load_and_verify() -> pd.DataFrame:
    t0 = time.time()
    print("[Step 1] Loading INCB Yellow 65th + Green 36th workbook...")
    xl = pd.ExcelFile(XLSX)
    y = xl.parse("Yellow List (마약)")
    g = xl.parse("Green List (향정신)")
    y["list"] = "Yellow"
    g["list"] = "Green"
    raw_df = pd.concat([y, g], ignore_index=True)
    raw_df["IDS 코드"] = raw_df["IDS 코드"].astype(str).str.strip()
    print(f"  Raw workbook rows: Yellow={len(y)}, Green={len(g)}, Total={len(raw_df)}")

    # Deduplicate Schedule IV duplicates (18 in Yellow) + duplicate NC 020 (1 in Yellow)
    dedup = raw_df.drop_duplicates(subset=["list", "IDS 코드"], keep="first").copy()
    print(
        f"  Unique IDS entries: Yellow={(dedup['list']=='Yellow').sum()}, "
        f"Green={(dedup['list']=='Green').sum()}, Total={len(dedup)}"
    )

    records = []
    for _, r in dedup.iterrows():
        ids = str(r["IDS 코드"]).strip()
        lst = r["list"]
        inn = str(r["약물명(일반명/INN)"]).strip()
        other = "" if pd.isna(r["기타명(다른 일반명)"]) else str(r["기타명(다른 일반명)"]).strip()
        cas = "" if pd.isna(r["CAS Number (INCB 기재)"]) else str(r["CAS Number (INCB 기재)"]).strip()
        if ids in CAS_FIX:
            cas = CAS_FIX[ids]
        sched = str(r["스케줄"]).strip()
        grade = "" if pd.isna(r["조회 방법 (참고 등급)"]) else str(r["조회 방법 (참고 등급)"]).strip()
        lkey = "" if pd.isna(r["조회 키"]) else str(r["조회 키"]).strip()
        cid = int(r["CID"]) if not pd.isna(r["CID"]) else -1
        ik = "" if pd.isna(r["InChIKey"]) else str(r["InChIKey"]).strip()
        smi = "" if pd.isna(r["SMILES (Isomeric)"]) else str(r["SMILES (Isomeric)"]).strip()

        excl_reason = ""
        if ids in EXPLICIT_EXCLUSIONS:
            excl_reason = EXPLICIT_EXCLUSIONS[ids]
        elif STAT_CODE_RE.match(ids):
            excl_reason = "statistical_reporting_code (CPS/NX)"
        elif cid <= 0:
            excl_reason = "no_pubchem_cid_in_workbook"

        valid_entity = 0 if excl_reason else 1
        rec = {
            "list": lst,
            "ids_code": ids,
            "schedule": sched,
            "inn": inn,
            "other_name": other,
            "lookup_key": lkey,
            "cas_incb": cas,
            "lookup_grade": grade,
            "db01_incb_valid_entity": valid_entity,
            "exclusion_reason": excl_reason,
            "pubchem_cid": cid if valid_entity else -1,
            "inchikey": ik if valid_entity else "",
            "smiles": smi if valid_entity else "",
        }
        aliases = build_aliases(rec) if valid_entity else []
        rec["query_name"] = aliases[0] if aliases else ""
        rec["aliases_pipe"] = "|".join(aliases)
        records.append(rec)

    df = pd.DataFrame(records)

    # Live batch verification of all valid CIDs via PubChem PUG REST
    valid_cids = sorted({int(c) for c in df.loc[df.db01_incb_valid_entity == 1, "pubchem_cid"] if c > 0})
    verified_cids: dict[int, str] = {}
    chunk_size = 80
    for i in range(0, len(valid_cids), chunk_size):
        chunk = valid_cids[i : i + chunk_size]
        cid_str = ",".join(str(c) for c in chunk)
        url = (
            f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid_str}"
            "/property/InChIKey,CanonicalSMILES/JSON"
        )
        js, _ = cached_request(url, cache_key=f"pubchem_verify_chunk_{i}", sleep=0.2, timeout=45)
        for p in ((js or {}).get("PropertyTable") or {}).get("Properties", []):
            verified_cids[int(p["CID"])] = str(p.get("InChIKey", ""))

    df["db02_pubchem_single_cid"] = [
        1 if (v == 1 and int(c) in verified_cids) else 0
        for v, c in zip(df["db01_incb_valid_entity"], df["pubchem_cid"])
    ]

    ny = int(df.loc[df["list"] == "Yellow", "db02_pubchem_single_cid"].sum())
    ng = int(df.loc[df["list"] == "Green", "db02_pubchem_single_cid"].sum())
    print(
        f"  Step 1 done in {time.time()-t0:.1f}s: valid single CID = {ny+ng} "
        f"(Yellow={ny}, Green={ng}; excluded={len(df)-(ny+ng)})"
    )
    return df


# --------------------------------------------------------------------------- #
# Step 2A: 11 Compound-Level Direct Databases
# --------------------------------------------------------------------------- #
# Clinical salt forms discovered through the ChEMBL molecule hierarchy in DB03,
# reused by DB04 so that a compound registered in INCB as a free base is also
# screened under the salt actually used in the clinic.
SALT_CIDS_BY_IDS: dict[str, set[int]] = defaultdict(set)


def chembl_hierarchy_forms(base: str, parent_mid: str) -> list[tuple[str, str]]:
    """Return [(molecule_chembl_id, standard_inchi_key)] for a parent and its salts.

    ChEMBL files affinity data against whichever form was assayed, so a parent
    free base can show zero human activities while its hydrochloride carries the
    EC50 record (e.g. ALFENTANIL CHEMBL634 vs CHEMBL1200531). Screening the whole
    molecule_hierarchy keeps the <10 uM cutoff intact while removing that
    registration artefact.
    """
    js, _ = cached_request(
        f"{base}/molecule.json",
        params={"molecule_hierarchy__parent_chembl_id": parent_mid, "limit": 50},
        cache_key=f"chembl_hier_{parent_mid}",
        timeout=45,
    )
    forms: list[tuple[str, str]] = []
    for m in (js or {}).get("molecules", []):
        mid = m.get("molecule_chembl_id")
        ik = ((m.get("molecule_structures") or {}).get("standard_inchi_key") or "")
        if mid:
            forms.append((mid, ik))
    if not any(mid == parent_mid for mid, _ in forms):
        forms.append((parent_mid, ""))
    return forms


def pubchem_cids_for_inchikey(ik: str) -> set[int]:
    """Resolve an InChIKey to PubChem CIDs (used for clinical salt forms)."""
    if not ik:
        return set()
    js, _ = cached_request(
        f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/inchikey/{ik}/cids/JSON",
        cache_key=f"pc_cid_ik_{ik}",
        sleep=0.4,
        timeout=45,
        cache_404=True,
    )
    return {int(c) for c in ((js or {}).get("IdentifierList", {}) or {}).get("CID", [])
            if int(c) > 0}


def query_db03_chembl(df: pd.DataFrame) -> tuple[dict[str, dict], dict[str, set[str]]]:
    """ChEMBL REST: human target Ki/IC50/EC50/Kd < 10 uM (>=1). Returns (stats_by_ids, uniprot_accs_by_ids)."""
    t0 = time.time()
    print("[DB03] ChEMBL REST (human target Ki/IC50/EC50/Kd < 10 uM)...")
    base = "https://www.ebi.ac.uk/chembl/api/data"
    valid = df[df.db02_pubchem_single_cid == 1]

    # 1. Resolve molecule_chembl_id via exact InChIKey (check shared cache first, then batch)
    ik_to_mid: dict[str, str] = {}
    need_iks: list[str] = []
    for r in valid.itertuples():
        ik = r.inchikey
        if not ik:
            continue
        scf = CACHE / f"chembl_mol_{ik}.cache"
        if scf.exists():
            try:
                js = json.loads(scf.read_text(encoding="utf-8", errors="replace"))
                mols = (js or {}).get("molecules", [])
                if mols:
                    ik_to_mid[ik] = mols[0]["molecule_chembl_id"]
                continue
            except Exception:
                pass
        need_iks.append(ik)

    for i in range(0, len(need_iks), 25):
        chunk = need_iks[i : i + 25]
        js, _ = cached_request(
            f"{base}/molecule.json",
            params={
                "molecule_structures__standard_inchi_key__in": ",".join(chunk),
                "limit": 100,
            },
            cache_key=f"chembl_mol_batch_{_hash_key(chunk)}",
            timeout=45,
        )
        for m in (js or {}).get("molecules", []):
            ms = m.get("molecule_structures") or {}
            sik = ms.get("standard_inchi_key", "")
            if sik and sik not in ik_to_mid:
                ik_to_mid[sik] = m["molecule_chembl_id"]

    # Also check unmatched via 14-char connectivity block (handles racemate vs stereoisomer in ChEMBL)
    still_missing = [r.inchikey for r in valid.itertuples() if r.inchikey and r.inchikey not in ik_to_mid]
    print(f"  Exact InChIKey matched in ChEMBL: {len(ik_to_mid)}/{len(valid)} (checking {len(still_missing)} by 14-char block)")

    def _lookup_ik14(ik: str):
        ik14 = ik.split("-")[0]
        js, _ = cached_request(
            f"{base}/molecule.json",
            params={"molecule_structures__standard_inchi_key__istartswith": ik14, "limit": 5},
            cache_key=f"chembl_mol14_{ik14}",
            timeout=30,
        )
        mols = (js or {}).get("molecules", [])
        if mols:
            return ik, mols[0]["molecule_chembl_id"]
        return ik, ""

    with ThreadPoolExecutor(max_workers=6) as ex:
        for ik, mid in ex.map(_lookup_ik14, still_missing):
            if mid:
                ik_to_mid[ik] = mid

    print(f"  Total ChEMBL molecules mapped: {len(ik_to_mid)}/{len(valid)}")

    # 2. Fetch human Ki/IC50/EC50/Kd < 10,000 nM activities per molecule_chembl_id.
    #    Each parent is expanded over its molecule_hierarchy (parent + clinical
    #    salts) so that affinity filed against the salt is not lost.
    mids = sorted(set(ik_to_mid.values()))
    parent_forms: dict[str, list[tuple[str, str]]] = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for pm, forms in zip(mids, ex.map(lambda m: chembl_hierarchy_forms(base, m), mids)):
            parent_forms[pm] = forms
    form_ids = sorted({fid for forms in parent_forms.values() for fid, _ in forms})
    n_salts = len(form_ids) - len(mids)
    print(f"  ChEMBL molecule_hierarchy: {len(mids)} parents -> {len(form_ids)} forms "
          f"(+{n_salts} salt/alternate forms)")

    def _fetch_act(mid: str):
        # Reuse existing shared cache if present (contains all organisms/values, we filter)
        scf = CACHE / f"chembl_act_{mid}.cache"
        if scf.exists():
            try:
                js = json.loads(scf.read_text(encoding="utf-8", errors="replace"))
                acts = (js or {}).get("activities", [])
                hits = [
                    a for a in acts
                    if str(a.get("target_organism", "")).startswith("Homo sapiens")
                    and a.get("standard_units") == "nM"
                    and a.get("standard_value") is not None
                    and float(a["standard_value"]) < 10000.0
                    and str(a.get("standard_relation", "=")).strip() not in (">", ">=")
                ]
                tids = {a["target_chembl_id"] for a in hits if a.get("target_chembl_id")}
                return mid, len(hits), tids
            except Exception:
                pass
        js, _ = cached_request(
            f"{base}/activity.json",
            params={
                "molecule_chembl_id": mid,
                "target_organism": "Homo sapiens",
                "standard_type__in": "Ki,IC50,EC50,Kd",
                "standard_units": "nM",
                "standard_value__lt": 10000,
                "limit": 1000,
            },
            cache_key=f"chembl_hact10uM_{mid}",
            timeout=45,
        )
        acts = (js or {}).get("activities", [])
        hits = [
            a for a in acts
            if a.get("standard_value") is not None
            and float(a["standard_value"]) < 10000.0
            and str(a.get("standard_relation", "=")).strip() not in (">", ">=")
        ]
        tids = {a["target_chembl_id"] for a in hits if a.get("target_chembl_id")}
        return mid, len(hits), tids

    form_hits: dict[str, int] = {}
    form_tids: dict[str, set[str]] = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for mid, cnt, tids in ex.map(_fetch_act, form_ids):
            form_hits[mid] = cnt
            form_tids[mid] = tids

    # Fold salt forms back onto their parent molecule_chembl_id
    mid_hits: dict[str, int] = {}
    mid_tids: dict[str, set[str]] = {}
    mid_salt_iks: dict[str, set[str]] = {}
    for pm, forms in parent_forms.items():
        mid_hits[pm] = sum(form_hits.get(fid, 0) for fid, _ in forms)
        tids: set[str] = set()
        for fid, _ in forms:
            tids |= form_tids.get(fid, set())
        mid_tids[pm] = tids
        mid_salt_iks[pm] = {ik for fid, ik in forms if ik and fid != pm}

    # 3. Resolve all target_chembl_ids -> UniProt accessions in batch
    all_tids = sorted({t for ts in mid_tids.values() for t in ts})
    tid2accs: dict[str, set[str]] = defaultdict(set)
    need_tids = []
    for t in all_tids:
        scf = CACHE / f"chembl_tgt_{t}.cache"
        if scf.exists():
            try:
                js = json.loads(scf.read_text(encoding="utf-8", errors="replace"))
                for comp in (js or {}).get("target_components", []):
                    if comp.get("accession"):
                        tid2accs[t].add(comp["accession"])
                continue
            except Exception:
                pass
        need_tids.append(t)

    for i in range(0, len(need_tids), 40):
        chunk = need_tids[i : i + 40]
        js, _ = cached_request(
            f"{base}/target.json",
            params={"target_chembl_id__in": ",".join(chunk), "limit": 100},
            cache_key=f"chembl_tgt_batch_{_hash_key(chunk)}",
            timeout=45,
        )
        for tgt in (js or {}).get("targets", []):
            tid = tgt.get("target_chembl_id")
            for comp in tgt.get("target_components", []):
                if comp.get("accession"):
                    tid2accs[tid].add(comp["accession"])

    # Resolve every discovered salt InChIKey to its PubChem CID once, so DB04 can
    # screen the clinical salt alongside the INCB-registered free base.
    all_salt_iks = sorted({ik for iks in mid_salt_iks.values() for ik in iks})
    ik2cids: dict[str, set[int]] = {}
    with ThreadPoolExecutor(max_workers=3) as ex:
        for ik, cids in zip(all_salt_iks, ex.map(pubchem_cids_for_inchikey, all_salt_iks)):
            ik2cids[ik] = cids

    stats: dict[str, dict] = {}
    accs_by_ids: dict[str, set[str]] = defaultdict(set)
    for r in valid.itertuples():
        mid = ik_to_mid.get(r.inchikey, "")
        cnt = mid_hits.get(mid, 0) if mid else 0
        stats[r.ids_code] = {"has": int(cnt >= 1), "n": cnt, "mid": mid}
        if mid and cnt >= 1:
            for tid in mid_tids.get(mid, set()):
                accs_by_ids[r.ids_code] |= tid2accs.get(tid, set())
        for ik in mid_salt_iks.get(mid, set()):
            SALT_CIDS_BY_IDS[r.ids_code] |= (ik2cids.get(ik, set()) - {int(r.pubchem_cid)})
    n_with_salt = sum(1 for v in SALT_CIDS_BY_IDS.values() if v)
    print(f"  Clinical salt CIDs resolved for {n_with_salt} compounds (passed to DB04)")

    n_has = sum(v["has"] for v in stats.values())
    print(f"  [DB03] ChEMBL done in {time.time()-t0:.1f}s: {n_has}/{len(valid)} compounds with human <10 uM activity")
    return stats, accs_by_ids


# Non-human cell systems whose PubChem rows are annotated with human ortholog
# GeneIDs and would otherwise be miscounted as human target activity.
NON_HUMAN_ASSAY_RE = re.compile(r"\bDT40\b", re.I)


def query_db04_pubchem_bioassay(df: pd.DataFrame) -> tuple[dict[str, dict], dict[str, set[str]]]:
    """PubChem BioAssay: human target Active >= 1. Returns (stats_by_ids, human_gene_symbols_by_ids)."""
    t0 = time.time()
    print("[DB04] PubChem BioAssay (human target Active >= 1)...")
    valid = df[df.db02_pubchem_single_cid == 1]

    def _fetch_cid(cid: int):
        url = f"https://pubchem.ncbi.nlm.nih.gov/rest/pug/compound/cid/{cid}/assaysummary/JSON"
        js, st = cached_request(
            url,
            cache_key=f"pc_assay_{cid}",
            shared_cache_key=f"pc_assay_{cid}",
            sleep=0.55,
            timeout=45,
            max_retry=5,
            cache_404=True,
        )
        active_gids: list[str] = []
        active_accs: list[str] = []
        if js and "Table" in js:
            cols = js["Table"]["Columns"]["Column"]
            idx = {c: i for i, c in enumerate(cols)}
            i_out = idx.get("Activity Outcome")
            i_gid = idx.get("Target GeneID")
            i_acc = idx.get("Target Accession")
            i_name = idx.get("Assay Name")
            for row in js["Table"]["Row"]:
                c = row["Cell"]
                out = str(c[i_out]) if i_out is not None and i_out < len(c) else ""
                if out != "Active":
                    continue
                # Tox21 DT40 is a chicken B-cell DNA-damage panel. PubChem annotates
                # its readout against the human ortholog GeneID, so the taxid filter
                # below would let it through as "human Active" even though it is a
                # non-human genotoxicity screen, not a human pharmacological target.
                aname = str(c[i_name]) if i_name is not None and i_name < len(c) else ""
                if NON_HUMAN_ASSAY_RE.search(aname):
                    continue
                gid = str(c[i_gid]).strip() if i_gid is not None and i_gid < len(c) else ""
                acc = str(c[i_acc]).strip().split(".")[0] if i_acc is not None and i_acc < len(c) else ""
                if gid and gid.isdigit():
                    active_gids.append(gid)
                elif acc:
                    active_accs.append(acc)
        return cid, active_gids, active_accs

    # Screen the INCB-registered form together with any clinical salt CID found
    # through the ChEMBL molecule hierarchy in DB03. Target filtering below stays
    # strictly human (MyGene taxid == 9606), so non-human salt screens such as the
    # chicken DT40 Tox21 panel carried by some salts contribute nothing.
    cids_by_ids: dict[str, list[int]] = {}
    for r in valid.itertuples():
        base_cid = int(r.pubchem_cid)
        cids_by_ids[r.ids_code] = [base_cid] + sorted(
            SALT_CIDS_BY_IDS.get(r.ids_code, set()) - {base_cid})
    cid_gids: dict[int, list[str]] = {}
    cid_accs: dict[int, list[str]] = {}
    cids = sorted({c for cs in cids_by_ids.values() for c in cs})
    with ThreadPoolExecutor(max_workers=3) as ex:
        for cid, gids, accs in ex.map(_fetch_cid, cids):
            cid_gids[cid] = gids
            cid_accs[cid] = accs

    # Batch-resolve ALL unique Target GeneIDs via MyGene.info v3 to filter strictly to taxid == 9606
    all_gids = sorted({g for gs in cid_gids.values() for g in gs})
    human_gid2sym: dict[str, str] = {}
    for i in range(0, len(all_gids), 500):
        chunk = all_gids[i : i + 500]
        js, _ = cached_request(
            "https://mygene.info/v3/gene",
            method="POST",
            json_body={"ids": chunk, "fields": "symbol,taxid,entrezgene"},
            cache_key=f"mygene_pcgid_{_hash_key(chunk)}",
            timeout=60,
        )
        for item in (js or []):
            if isinstance(item, dict) and item.get("taxid") == 9606 and item.get("symbol"):
                human_gid2sym[str(item.get("query", item.get("entrezgene", "")))] = str(item["symbol"]).upper()

    # Also resolve any Target Accession without GeneID via MyGene.info refseq/uniprot query
    all_accs = sorted({a for accs in cid_accs.values() for a in accs if a})
    human_acc2sym: dict[str, str] = {}
    for i in range(0, len(all_accs), 400):
        chunk = all_accs[i : i + 400]
        js, _ = cached_request(
            "https://mygene.info/v3/query",
            method="POST",
            json_body={
                "q": chunk,
                "scopes": "uniprot,refseq.protein,accession.protein",
                "species": "human",
                "fields": "symbol,taxid",
            },
            cache_key=f"mygene_pcacc_{_hash_key(chunk)}",
            timeout=60,
        )
        for item in (js or []):
            if isinstance(item, dict) and not item.get("notfound") and item.get("symbol"):
                human_acc2sym[str(item.get("query", ""))] = str(item["symbol"]).upper()

    stats: dict[str, dict] = {}
    genes_by_ids: dict[str, set[str]] = defaultdict(set)
    for r in valid.itertuples():
        h_cnt = 0
        for cid in cids_by_ids.get(r.ids_code, [int(r.pubchem_cid)]):
            for g in cid_gids.get(cid, []):
                if g in human_gid2sym:
                    h_cnt += 1
                    genes_by_ids[r.ids_code].add(human_gid2sym[g])
            for a in cid_accs.get(cid, []):
                if a in human_acc2sym:
                    h_cnt += 1
                    genes_by_ids[r.ids_code].add(human_acc2sym[a])
        stats[r.ids_code] = {"has": int(h_cnt >= 1), "n": h_cnt}

    n_has = sum(v["has"] for v in stats.values())
    print(f"  [DB04] PubChem BioAssay done in {time.time()-t0:.1f}s: {n_has}/{len(valid)} compounds with human Active assay")
    return stats, genes_by_ids


def query_db05_bindingdb(df: pd.DataFrame) -> tuple[dict[str, dict], dict[str, set[str]]]:
    """BindingDB: match against local data/processed/bindingdb_assays.csv (collected via /rest/getLigandsByUniprots)."""
    t0 = time.time()
    print("[DB05] BindingDB (local /rest/getLigandsByUniprots match by RDKit InChIKey-14)...")
    valid = df[df.db02_pubchem_single_cid == 1]
    bdb_path = PROC / "bindingdb_assays.csv"
    cache_map = ACACHE / "bdb_ik14_summary.json"

    if cache_map.exists():
        ik14_data = json.loads(cache_map.read_text(encoding="utf-8"))
    else:
        bdb = pd.read_csv(bdb_path)
        uniq_smi = bdb["smiles"].dropna().unique()
        smi2ik14: dict[str, str] = {}
        for s in uniq_smi:
            m = Chem.MolFromSmiles(str(s))
            if m is not None:
                try:
                    smi2ik14[s] = MolToInchiKey(m).split("-")[0]
                except Exception:
                    pass
        bdb["ik14"] = bdb["smiles"].map(smi2ik14)
        sub = bdb[bdb["ik14"].notna()]
        ik14_data = {}
        for ik14, grp in sub.groupby("ik14"):
            ik14_data[ik14] = {
                "n": int(len(grp)),
                "genes": sorted(set(grp["gene_symbol"].dropna().astype(str))),
            }
        cache_map.write_text(json.dumps(ik14_data), encoding="utf-8")

    stats: dict[str, dict] = {}
    genes_by_ids: dict[str, set[str]] = defaultdict(set)
    for r in valid.itertuples():
        ik14 = r.inchikey.split("-")[0] if r.inchikey else ""
        hit = ik14_data.get(ik14)
        if hit:
            stats[r.ids_code] = {"has": 1, "n": hit["n"]}
            genes_by_ids[r.ids_code] |= set(hit["genes"])
        else:
            stats[r.ids_code] = {"has": 0, "n": 0}

    n_has = sum(v["has"] for v in stats.values())
    print(f"  [DB05] BindingDB done in {time.time()-t0:.1f}s: {n_has}/{len(valid)} compounds matched")
    return stats, genes_by_ids


def query_db06_ctd(df: pd.DataFrame) -> tuple[dict[str, dict], dict[str, set[str]]]:
    """CTD batchQuery.go (chemical-gene interactions >= 1). Returns (stats_by_ids, human_genes_by_ids)."""
    t0 = time.time()
    print("[DB06] CTD batchQuery.go (chemical-gene records >= 1)...")
    valid = df[df.db02_pubchem_single_cid == 1]

    term_counts: dict[str, int] = defaultdict(int)
    term_hgenes: dict[str, set[str]] = defaultdict(set)

    def _run_batch(terms: list[str], tag: str):
        for i in range(0, len(terms), 20):
            chunk = terms[i : i + 20]
            txt, _ = cached_request(
                "https://ctdbase.org/tools/batchQuery.go",
                method="POST",
                data={
                    "inputType": "chem",
                    "inputTerms": "|".join(chunk),
                    "report": "cgixns",
                    "format": "tsv",
                    "actionTypes": "ANY",
                    "ontology": "ANY",
                },
                parse="text",
                cache_key=f"ctd_batch_{tag}_{_hash_key(chunk)}",
                timeout=180,
                sleep=0.3,
            )
            if not txt:
                continue
            for line in txt.splitlines():
                if not line or line.startswith("#"):
                    continue
                parts = line.split("\t")
                if len(parts) < 8:
                    continue
                inp = parts[0].strip().lower()
                gene_sym = parts[4].strip().upper()
                org_id = parts[7].strip()
                if org_id not in ("9606", "10090", "10116", ""):
                    continue
                term_counts[inp] += 1
                if org_id == "9606" and gene_sym:
                    term_hgenes[inp].add(gene_sym)

    # Pass 1: query by CAS where available
    cas_terms = sorted({r.cas_incb.strip() for r in valid.itertuples() if r.cas_incb.strip()})
    _run_batch(cas_terms, "cas")

    # Pass 2: query by name for compounds without CAS OR whose CAS returned 0 hits
    name_terms: set[str] = set()
    for r in valid.itertuples():
        cas = r.cas_incb.strip().lower()
        if not cas or term_counts.get(cas, 0) == 0:
            aliases = [a for a in r.aliases_pipe.split("|") if a]
            if aliases:
                name_terms.add(aliases[0])
                if len(aliases) > 1 and aliases[1].lower() != aliases[0].lower():
                    name_terms.add(aliases[1])
    _run_batch(sorted(name_terms), "name")

    stats: dict[str, dict] = {}
    hgenes_by_ids: dict[str, set[str]] = defaultdict(set)
    for r in valid.itertuples():
        cands = []
        if r.cas_incb.strip():
            cands.append(r.cas_incb.strip().lower())
        for a in r.aliases_pipe.split("|"):
            if a:
                cands.append(a.lower())
        best_n = 0
        best_g: set[str] = set()
        for c in cands:
            n = term_counts.get(c, 0)
            if n > best_n:
                best_n = n
                best_g = term_hgenes.get(c, set())
        stats[r.ids_code] = {"has": int(best_n >= 1), "n": best_n}
        if best_g:
            hgenes_by_ids[r.ids_code] |= best_g

    n_has = sum(v["has"] for v in stats.values())
    print(f"  [DB06] CTD done in {time.time()-t0:.1f}s: {n_has}/{len(valid)} compounds with CTD records")
    return stats, hgenes_by_ids


def query_db07_lincs(df: pd.DataFrame) -> dict[str, dict]:
    """LINCS L1000: match against local Enrichr Chem_Pert up/down/consensus caches."""
    t0 = time.time()
    print("[DB07] LINCS L1000 (local Enrichr Chem Pert libraries)...")
    valid = df[df.db02_pubchem_single_cid == 1]

    # Build lookup map: normalized alias -> set of ids_codes
    alias_to_ids: dict[str, list[str]] = defaultdict(list)
    for r in valid.itertuples():
        for a in r.aliases_pipe.split("|"):
            al = a.strip().lower()
            if len(al) >= 4 or al in ("mdma", "lsd"):
                alias_to_ids[al].append(r.ids_code)
    alias_keys = sorted(alias_to_ids.keys(), key=len, reverse=True)

    def _match_drug(drug_name: str) -> list[str]:
        d = drug_name.strip().lower()
        if d in alias_to_ids:
            return alias_to_ids[d]
        for k in alias_keys:
            if len(k) >= 5 and (d.startswith(k + " ") or d.startswith(k + "-")):
                return alias_to_ids[k]
        return []

    pat = re.compile(r"^(\S+)\s+(\S+)\s+(\S+)-(.+)-([\d.]+)$")
    sigs_by_ids: dict[str, set[str]] = defaultdict(set)

    for lib in ("LINCS_L1000_Chem_Pert_up", "LINCS_L1000_Chem_Pert_down"):
        cf = CACHE / f"enrichr_{lib}.cache"
        if not cf.exists():
            txt, _ = cached_request(
                "https://maayanlab.cloud/Enrichr/geneSetLibrary",
                params={"mode": "text", "libraryName": lib},
                parse="text",
                cache_key=f"enrichr_{lib}",
                timeout=300,
            )
        else:
            txt = cf.read_text(encoding="utf-8", errors="replace")
        for line in (txt or "").splitlines():
            term = line.split("\t", 1)[0].strip()
            m = pat.match(term)
            if not m:
                continue
            drug = m.group(4)
            for ids in _match_drug(drug):
                sigs_by_ids[ids].add(term)

    cf_cons = CACHE / "enrichr_LINCS_consensus.cache"
    txt_cons = (
        cf_cons.read_text(encoding="utf-8", errors="replace")
        if cf_cons.exists()
        else ""
    )
    for line in txt_cons.splitlines():
        term = line.split("\t", 1)[0].strip()
        low = term.lower()
        if low.endswith(" up"):
            drug = term[:-3]
        elif low.endswith(" down"):
            drug = term[:-5]
        else:
            continue
        for ids in _match_drug(drug):
            sigs_by_ids[ids].add(f"consensus:{drug.strip().lower()}")

    stats = {
        r.ids_code: {"has": int(len(sigs_by_ids[r.ids_code]) >= 1), "n": len(sigs_by_ids[r.ids_code])}
        for r in valid.itertuples()
    }
    n_has = sum(v["has"] for v in stats.values())
    print(f"  [DB07] LINCS L1000 done in {time.time()-t0:.1f}s: {n_has}/{len(valid)} compounds with signatures")
    return stats


def query_db08_clinpgx(df: pd.DataFrame) -> tuple[dict[str, dict], dict[str, set[str]]]:
    """ClinPGx (PharmGKB): bulk clinicalAnnotations.zip clinical_annotations.tsv match."""
    t0 = time.time()
    print("[DB08] ClinPGx (clinicalAnnotations.zip exhaustive drug-gene annotations)...")
    valid = df[df.db02_pubchem_single_cid == 1]

    raw_bytes, _ = cached_request(
        "https://api.clinpgx.org/v1/download/file/data/clinicalAnnotations.zip",
        parse="bytes",
        cache_key="clinpgx_clinicalAnnotations_zip",
        timeout=60,
    )
    if not raw_bytes:
        raw_bytes, _ = cached_request(
            "https://s3.pgkb.org/data/clinicalAnnotations.zip",
            parse="bytes",
            cache_key="clinpgx_clinicalAnnotations_zip_s3",
            timeout=60,
        )

    drug_annot_ids: dict[str, set[str]] = defaultdict(set)
    drug_genes: dict[str, set[str]] = defaultdict(set)
    if raw_bytes:
        with zipfile.ZipFile(io.BytesIO(raw_bytes)) as zf:
            with zf.open("clinical_annotations.tsv") as f:
                ca = pd.read_csv(f, sep="\t", dtype=str)
        for idx_row, r in ca.iterrows():
            aid = str(r.get("Clinical Annotation ID", ""))
            genes_raw = str(r.get("Gene", "") or "")
            drugs_raw = str(r.get("Drug(s)", "") or "")
            gset = {g.strip().upper() for g in re.split(r"[;,]", genes_raw) if g.strip() and g.strip().lower() != "nan"}
            for d in re.split(r"[;]", drugs_raw):
                dl = d.strip().lower()
                if dl and dl != "nan":
                    drug_annot_ids[dl].add(aid)
                    drug_genes[dl] |= gset

    # Also fold in local data/processed/clinpgx_annotations.csv if present
    local_pgx = PROC / "clinpgx_annotations.csv"
    if local_pgx.exists():
        lp = pd.read_csv(local_pgx, dtype=str)
        for _, r in lp.iterrows():
            aid = str(r.get("clinical_annotation_id", ""))
            gset = {g.strip().upper() for g in str(r.get("gene_symbol", "")).split(";") if g.strip()}
            for d in str(r.get("related_chemicals", "")).split(";"):
                dl = d.strip().lower()
                if dl and dl != "nan":
                    drug_annot_ids[dl].add(aid)
                    drug_genes[dl] |= gset

    # Match each compound by exact drug name or salt-form prefix
    all_pgx_drugs = list(drug_annot_ids.keys())
    stats: dict[str, dict] = {}
    genes_by_ids: dict[str, set[str]] = defaultdict(set)
    for r in valid.itertuples():
        matched_aids: set[str] = set()
        matched_genes: set[str] = set()
        aliases = [a.strip().lower() for a in r.aliases_pipe.split("|") if a.strip()]
        for a in aliases:
            if a in drug_annot_ids:
                matched_aids |= drug_annot_ids[a]
                matched_genes |= drug_genes[a]
            if len(a) >= 5:
                for pdrug in all_pgx_drugs:
                    if pdrug.startswith(a + " ") or pdrug.startswith(a + "-") or pdrug.endswith(" " + a):
                        matched_aids |= drug_annot_ids[pdrug]
                        matched_genes |= drug_genes[pdrug]
        stats[r.ids_code] = {"has": int(len(matched_aids) >= 1), "n": len(matched_aids)}
        if matched_genes:
            genes_by_ids[r.ids_code] |= matched_genes

    n_has = sum(v["has"] for v in stats.values())
    print(f"  [DB08] ClinPGx done in {time.time()-t0:.1f}s: {n_has}/{len(valid)} compounds with clinical annotations")
    return stats, genes_by_ids


def query_db09_dailymed(df: pd.DataFrame) -> dict[str, dict]:
    """DailyMed v2: FDA SPL label count >= 1."""
    t0 = time.time()
    print("[DB09] DailyMed v2 (FDA SPL labels >= 1)...")
    valid = df[df.db02_pubchem_single_cid == 1]

    def _one(row_tuple):
        ids, aliases_pipe = row_tuple
        aliases = [a for a in aliases_pipe.split("|") if a]
        best = 0
        for a in aliases[:2]:
            js, _ = cached_request(
                "https://dailymed.nlm.nih.gov/dailymed/services/v2/spls.json",
                params={"drug_name": a, "pagesize": 1},
                cache_key=f"dm2_{_hash_key(a.lower())}",
                timeout=30,
                cache_404=True,
            )
            tot = int(((js or {}).get("metadata") or {}).get("total_elements", 0) or 0)
            if tot > best:
                best = tot
            if best >= 1:
                break
        return ids, best

    items = [(r.ids_code, r.aliases_pipe) for r in valid.itertuples()]
    stats: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for ids, tot in ex.map(_one, items):
            stats[ids] = {"has": int(tot >= 1), "n": tot}

    n_has = sum(v["has"] for v in stats.values())
    print(f"  [DB09] DailyMed v2 done in {time.time()-t0:.1f}s: {n_has}/{len(valid)} compounds with SPL labels")
    return stats


def _faers_binary_count(field: str, items: list[tuple[str, str]]) -> dict[str, int]:
    """Efficiently get exact FAERS event counts for many (ids_code, drug_name) pairs.
    Uses OR-group screening (groups of 8) to eliminate 0-hit drugs in 1 call,
    then splits only positive groups down to exact per-drug counts.
    """
    counts: dict[str, int] = {ids: 0 for ids, _ in items}
    url = "https://api.fda.gov/drug/event.json"

    def _query_raw(q: str, tag: str) -> int:
        js, st = cached_request(
            url,
            params={"search": q, "limit": 1},
            cache_key=f"faers_{field.split('.')[-1]}_{_hash_key(q)}",
            sleep=0.55,
            timeout=30,
            max_retry=5,
            cache_404=True,
        )
        if js and "meta" in js:
            return int(js["meta"]["results"]["total"])
        return 0

    def _resolve_group(grp: list[tuple[str, str]]):
        if not grp:
            return
        if len(grp) == 1:
            ids, name = grp[0]
            q = f'{field}:"{name}"'
            counts[ids] = _query_raw(q, ids)
            return
        q = " OR ".join(f'{field}:"{name}"' for _, name in grp)
        tot = _query_raw(q, f"grp_{len(grp)}")
        if tot == 0:
            return
        mid = len(grp) // 2
        _resolve_group(grp[:mid])
        _resolve_group(grp[mid:])

    # Filter out short <=3-char ambiguous strings for medicinalproduct (except known exact like MDMA/LSD)
    clean_items = []
    for ids, name in items:
        if field.endswith("medicinalproduct") and len(name) < 4 and name.lower() not in ("mdma", "lsd"):
            continue
        # Escape quotes
        safe = name.replace('"', "").strip()
        if safe:
            clean_items.append((ids, safe))

    for i in range(0, len(clean_items), 8):
        _resolve_group(clean_items[i : i + 8])
    return counts


def query_db10_faers(df: pd.DataFrame) -> dict[str, dict]:
    """openFDA FAERS: query both patient.drug.openfda.generic_name and patient.drug.medicinalproduct."""
    t0 = time.time()
    print("[DB10] openFDA FAERS (binary-split OR screening on generic_name + medicinalproduct)...")
    valid = df[df.db02_pubchem_single_cid == 1]

    primary_items = [(r.ids_code, r.query_name) for r in valid.itertuples() if r.query_name]
    gen_counts = _faers_binary_count("patient.drug.openfda.generic_name", primary_items)
    med_counts = _faers_binary_count("patient.drug.medicinalproduct", primary_items)

    # Check 2nd alias only for compounds still 0 on both fields
    alt_items = []
    for r in valid.itertuples():
        if gen_counts.get(r.ids_code, 0) == 0 and med_counts.get(r.ids_code, 0) == 0:
            aliases = [a for a in r.aliases_pipe.split("|") if a]
            if len(aliases) >= 2:
                alt_items.append((r.ids_code, aliases[1]))
    if alt_items:
        gen2 = _faers_binary_count("patient.drug.openfda.generic_name", alt_items)
        med2 = _faers_binary_count("patient.drug.medicinalproduct", alt_items)
        for ids, v in gen2.items():
            gen_counts[ids] = max(gen_counts.get(ids, 0), v)
        for ids, v in med2.items():
            med_counts[ids] = max(med_counts.get(ids, 0), v)

    stats: dict[str, dict] = {}
    for r in valid.itertuples():
        gn = gen_counts.get(r.ids_code, 0)
        mn = med_counts.get(r.ids_code, 0)
        stats[r.ids_code] = {
            "has": int(gn >= 1 or mn >= 1),
            "has_generic": int(gn >= 1),
            "generic_n": gn,
            "medicinal_n": mn,
        }

    n_any = sum(v["has"] for v in stats.values())
    n_gen = sum(v["has_generic"] for v in stats.values())
    print(
        f"  [DB10] openFDA FAERS done in {time.time()-t0:.1f}s: "
        f"{n_any}/{len(valid)} any FAERS ({n_gen} openfda.generic_name)"
    )
    return stats


def query_db11_clinicaltrials(df: pd.DataFrame) -> dict[str, dict]:
    """ClinicalTrials.gov v2: registered studies (query.intr, countTotal=true, pageSize=1)."""
    t0 = time.time()
    print("[DB11] ClinicalTrials.gov v2 (clinical trial registration >= 1)...")
    valid = df[df.db02_pubchem_single_cid == 1]

    def _one(row_tuple):
        ids, aliases_pipe = row_tuple
        aliases = [a for a in aliases_pipe.split("|") if a]
        best = 0
        for a in aliases[:2]:
            js, _ = cached_request(
                "https://clinicaltrials.gov/api/v2/studies",
                params={"query.intr": f'"{a}"', "countTotal": "true", "pageSize": 1},
                cache_key=f"ctgov2_{_hash_key(a.lower())}",
                timeout=30,
            )
            tot = int((js or {}).get("totalCount", 0) or 0)
            if tot > best:
                best = tot
            if best >= 1:
                break
        return ids, best

    items = [(r.ids_code, r.aliases_pipe) for r in valid.itertuples()]
    stats: dict[str, dict] = {}
    with ThreadPoolExecutor(max_workers=6) as ex:
        for ids, tot in ex.map(_one, items):
            stats[ids] = {"has": int(tot >= 1), "n": tot}

    n_has = sum(v["has"] for v in stats.values())
    print(f"  [DB11] ClinicalTrials.gov v2 done in {time.time()-t0:.1f}s: {n_has}/{len(valid)} compounds")
    return stats


def query_db12_pubmed(df: pd.DataFrame) -> dict[str, dict]:
    """PubMed E-utilities: human pharmacology/DDI/toxicity literature count >= 1."""
    t0 = time.time()
    print("[DB12] PubMed E-utilities (human pharmacology/DDI literature >= 1)...")
    valid = df[df.db02_pubchem_single_cid == 1]

    stats: dict[str, dict] = {}
    for r in valid.itertuples():
        aliases = [a for a in r.aliases_pipe.split("|") if a]
        if not aliases:
            stats[r.ids_code] = {"has": 0, "n": 0}
            continue
        # Combine up to 2 primary aliases with OR in a SINGLE E-utilities request (saves 2x rate limit!)
        or_clause = " OR ".join(f'"{a}"[Title/Abstract]' for a in aliases[:2])
        term = (
            f"({or_clause}) AND "
            "(drug interaction[Title/Abstract] OR toxicity[Title/Abstract] OR "
            "pharmacology[MeSH Terms] OR pharmacokinetics[MeSH Terms]) AND humans[MeSH Terms]"
        )
        js, _ = cached_request(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
            params={"db": "pubmed", "term": term, "retmax": 0, "retmode": "json"},
            cache_key=f"pm_hddi_{_hash_key(term)}",
            sleep=0.35,  # polite <=3 req/sec NCBI limit
            timeout=30,
        )
        cnt = int(((js or {}).get("esearchresult") or {}).get("count", 0) or 0)
        stats[r.ids_code] = {"has": int(cnt >= 1), "n": cnt}

    n_has = sum(v["has"] for v in stats.values())
    print(f"  [DB12] PubMed done in {time.time()-t0:.1f}s: {n_has}/{len(valid)} compounds")
    return stats


def query_db13_geo_gds(df: pd.DataFrame) -> dict[str, dict]:
    """GEO curated GDS: batched esearch + esummary metadata scan + local geo_dataset_candidates.csv."""
    t0 = time.time()
    print("[DB13] GEO curated GDS (metadata + local candidate scan)...")
    valid = df[df.db02_pubchem_single_cid == 1]

    gds_by_ids: dict[str, set[str]] = defaultdict(set)

    # 1. Local geo_dataset_candidates.csv (already curated in Phase 2)
    local_geo = PROC / "geo_dataset_candidates.csv"
    local_terms: dict[str, set[str]] = defaultdict(set)
    if local_geo.exists():
        gdf = pd.read_csv(local_geo)
        for r in gdf.itertuples():
            local_terms[str(r.drug_term).strip().lower()].add(str(r.gds).strip())

    for r in valid.itertuples():
        for a in r.aliases_pipe.split("|"):
            al = a.strip().lower()
            if al in local_terms:
                gds_by_ids[r.ids_code] |= local_terms[al]

    # 2. Batched NCBI GEO GDS esearch across all 319 compounds (chunks of 12 -> ~27 calls)
    items = [(r.ids_code, [a for a in r.aliases_pipe.split("|") if a][:2]) for r in valid.itertuples()]
    for i in range(0, len(items), 12):
        chunk = items[i : i + 12]
        terms = []
        for _, als in chunk:
            for a in als:
                if len(a) >= 4 or a.lower() in ("mdma", "lsd"):
                    terms.append(f'"{a}"[Title]')
        if not terms:
            continue
        q = "(" + " OR ".join(terms) + ") AND gds[Filter]"
        js, _ = cached_request(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
            params={"db": "gds", "term": q, "retmax": 200, "retmode": "json"},
            cache_key=f"geo_gds_batch_{_hash_key(q)}",
            sleep=0.35,
            timeout=30,
        )
        idlist = ((js or {}).get("esearchresult") or {}).get("idlist", [])
        if not idlist:
            continue
        js2, _ = cached_request(
            "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",
            params={"db": "gds", "id": ",".join(idlist[:200]), "retmode": "json"},
            cache_key=f"geo_gds_sum_{_hash_key(idlist[:200])}",
            sleep=0.35,
            timeout=30,
        )
        res = (js2 or {}).get("result", {})
        for uid in res.get("uids", []):
            rec = res[uid]
            acc = str(rec.get("accession", ""))
            if not acc.startswith("GDS"):
                continue
            title = str(rec.get("title", "")).lower()
            for ids, als in chunk:
                for a in als:
                    al = a.lower()
                    if (len(al) >= 4 or al in ("mdma", "lsd")) and re.search(rf"\b{re.escape(al)}\b", title):
                        gds_by_ids[ids].add(acc)

    stats = {
        r.ids_code: {
            "has": int(len(gds_by_ids[r.ids_code]) >= 1),
            "n": len(gds_by_ids[r.ids_code]),
            "ids": ";".join(sorted(gds_by_ids[r.ids_code])[:10]),
        }
        for r in valid.itertuples()
    }
    n_has = sum(v["has"] for v in stats.values())
    print(f"  [DB13] GEO curated GDS done in {time.time()-t0:.1f}s: {n_has}/{len(valid)} compounds")
    return stats


# --------------------------------------------------------------------------- #
# Step 2B: 8 Target / Gene / Pathway Indirect Mapping DBs
# --------------------------------------------------------------------------- #
def map_indirect_8_dbs(
    df: pd.DataFrame,
    chembl_accs: dict[str, set[str]],
    bioassay_genes: dict[str, set[str]],
    bdb_genes: dict[str, set[str]],
    ctd_hgenes: dict[str, set[str]],
    clinpgx_genes: dict[str, set[str]],
) -> dict[str, dict]:
    """Map derived human targets/genes per compound across the 8 indirect target/pathway DBs:
       UniProtKB (9606), AOP-Wiki, STRING v12, KEGG (hsa), Reactome, Open Targets v4, GTEx v8, MyGene.info v3.
    """
    t0 = time.time()
    print("[Step 2B] Mapping derived human targets/genes across 8 indirect DBs...")
    valid = df[df.db02_pubchem_single_cid == 1]

    # 1. Map all ChEMBL UniProt accessions -> HGNC human gene symbols via MyGene.info v3
    all_accs = sorted({a for s in chembl_accs.values() for a in s if a})
    acc2sym: dict[str, str] = {}
    # Seed from local uniprot_hgnc_map.csv
    uni_path = PROC / "uniprot_hgnc_map.csv"
    if uni_path.exists():
        u = pd.read_csv(uni_path)
        for r in u.itertuples():
            if isinstance(r.uniprot_ac, str) and r.uniprot_ac:
                acc2sym[r.uniprot_ac] = str(r.gene_symbol).upper()
    need_accs = [a for a in all_accs if a not in acc2sym]
    for i in range(0, len(need_accs), 400):
        chunk = need_accs[i : i + 400]
        js, _ = cached_request(
            "https://mygene.info/v3/query",
            method="POST",
            json_body={"q": chunk, "scopes": "uniprot", "species": "human", "fields": "symbol,entrezgene,uniprot"},
            cache_key=f"mygene_chemblacc_{_hash_key(chunk)}",
            timeout=60,
        )
        for item in (js or []):
            if isinstance(item, dict) and not item.get("notfound") and item.get("symbol"):
                acc2sym[str(item["query"])] = str(item["symbol"]).upper()

    # Build per-compound direct_targets & derived_human_genes sets
    direct_genes_by_ids: dict[str, set[str]] = {}
    derived_genes_by_ids: dict[str, set[str]] = {}
    for r in valid.itertuples():
        ids = r.ids_code
        cg = {acc2sym[a] for a in chembl_accs.get(ids, set()) if a in acc2sym}
        bg = set(bioassay_genes.get(ids, set()))
        dg = set(bdb_genes.get(ids, set()))
        direct = cg | bg | dg
        derived = direct | set(ctd_hgenes.get(ids, set())) | set(clinpgx_genes.get(ids, set()))
        direct_genes_by_ids[ids] = direct
        derived_genes_by_ids[ids] = derived

    all_genes = sorted({g for s in derived_genes_by_ids.values() for g in s if g})
    print(f"  Unique derived human genes across all 319 compounds: {len(all_genes)}")

    # 2. MyGene.info v3 + UniProtKB (reviewed 9606) + Entrez IDs in batch
    mygene_ok: set[str] = set()
    uniprot_rev_ok: set[str] = set()
    sym2entrez: dict[str, str] = {}
    sym2sp: dict[str, set[str]] = defaultdict(set)

    for i in range(0, len(all_genes), 500):
        chunk = all_genes[i : i + 500]
        js, _ = cached_request(
            "https://mygene.info/v3/query",
            method="POST",
            json_body={
                "q": chunk,
                "scopes": "symbol,alias",
                "species": "human",
                "fields": "symbol,entrezgene,uniprot.Swiss-Prot,homologene",
            },
            cache_key=f"mygene_sym_{_hash_key(chunk)}",
            timeout=60,
        )
        for item in (js or []):
            if not isinstance(item, dict) or item.get("notfound"):
                continue
            q = str(item.get("query", "")).upper()
            mygene_ok.add(q)
            if item.get("entrezgene"):
                sym2entrez[q] = str(item["entrezgene"])
            up = item.get("uniprot")
            if isinstance(up, dict) and up.get("Swiss-Prot"):
                sp = up["Swiss-Prot"]
                sp_list = [sp] if isinstance(sp, str) else list(sp)
                if sp_list:
                    uniprot_rev_ok.add(q)
                    sym2sp[q] |= set(sp_list)
    print(f"  [DB14/21] MyGene.info={len(mygene_ok)}, UniProtKB(reviewed,9606)={len(uniprot_rev_ok)} genes")

    # 3. AOP-Wiki (local data/processed/aop_wiki_network.csv)
    aop_genes_ok: set[str] = set()
    aop_path = PROC / "aop_wiki_network.csv"
    if aop_path.exists():
        aop = pd.read_csv(aop_path, dtype=str)
        kindcol = next((c for c in aop.columns if "file_kind" in c), None)
        if kindcol:
            mie_ao = aop[aop[kindcol] == "mie_ao"]
            ec = aop[aop[kindcol] == "ec"]
            corpus = " \n ".join(
                list(mie_ao.iloc[:, 3].dropna().astype(str))
                + [" ".join(str(x) for x in row if str(x) != "nan") for row in ec.itertuples(index=False)]
            ).lower()
            # Pre-token word set for fast exact symbol check
            corpus_words = set(re.findall(r"\b[a-z0-9_-]{3,}\b", corpus))
            for g in all_genes:
                gl = g.lower()
                if len(gl) >= 4 and gl in corpus_words:
                    aop_genes_ok.add(g)
                elif g in AOP_SYNONYMS:
                    if any(syn.lower() in corpus for syn in AOP_SYNONYMS[g]):
                        aop_genes_ok.add(g)
    print(f"  [DB15] AOP-Wiki mapped genes: {len(aop_genes_ok)}")

    # 4. STRING v12 (batch get_string_ids species=9606)
    string_ok: set[str] = set()
    for i in range(0, len(all_genes), 400):
        chunk = all_genes[i : i + 400]
        js, _ = cached_request(
            "https://string-db.org/api/json/get_string_ids",
            method="POST",
            data={"identifiers": "\r".join(chunk), "species": 9606, "limit": 1, "caller_identity": "incb_audit"},
            cache_key=f"string_ids_{_hash_key(chunk)}",
            timeout=60,
        )
        for item in (js or []):
            if isinstance(item, dict) and item.get("queryItem"):
                string_ok.add(str(item["queryItem"]).upper())
    print(f"  [DB16] STRING v12 mapped genes: {len(string_ok)}")

    # 5. KEGG REST (hsa) via local kegg_link_pathway_hsa.cache
    kegg_entrez: set[str] = set()
    kegg_cf = CACHE / "kegg_link_pathway_hsa.cache"
    if kegg_cf.exists():
        ktxt = kegg_cf.read_text(encoding="utf-8", errors="replace")
    else:
        ktxt, _ = cached_request("https://rest.kegg.jp/link/pathway/hsa", parse="text", cache_key="kegg_hsa_link")
    for line in (ktxt or "").splitlines():
        if "\t" in line:
            kegg_entrez.add(line.split("\t", 1)[0].replace("hsa:", "").strip())
    kegg_ok = {g for g in all_genes if sym2entrez.get(g, "") in kegg_entrez}
    print(f"  [DB17] KEGG (hsa) mapped genes: {len(kegg_ok)}")

    # 6. Reactome via official UniProt2Reactome.txt (Homo sapiens)
    reactome_accs: set[str] = set()
    rtxt, _ = cached_request(
        "https://reactome.org/download/current/UniProt2Reactome.txt",
        parse="text",
        cache_key="reactome_UniProt2Reactome_txt",
        timeout=90,
    )
    for line in (rtxt or "").splitlines():
        if "\tHomo sapiens" in line:
            acc = line.split("\t", 1)[0].strip()
            if acc:
                reactome_accs.add(acc)
    reactome_ok = {g for g in all_genes if bool(sym2sp.get(g, set()) & reactome_accs)}
    print(f"  [DB18] Reactome mapped genes: {len(reactome_ok)}")

    # 7. Open Targets v4 (project's 6 psychiatric disorders in data/processed/opentargets_psych_genes.csv)
    ot_path = PROC / "opentargets_psych_genes.csv"
    ot_psych_all: set[str] = set()
    ot_psych_ge03: set[str] = set()
    if ot_path.exists():
        ot = pd.read_csv(ot_path)
        ot_psych_all = set(ot["gene_symbol"].dropna().astype(str).str.upper())
        ot_psych_ge03 = set(ot.loc[ot["overall_score"] >= 0.3, "gene_symbol"].dropna().astype(str).str.upper())
    ot_ok = {g for g in all_genes if g in ot_psych_all}
    print(f"  [DB19] Open Targets v4 (6 psych disorders) mapped genes: {len(ot_ok)} (score>=0.3: {len(set(all_genes) & ot_psych_ge03)})")

    # 8. GTEx v8 (check local gtex_tissue_tpm.csv + batch GTEx v2 reference/gene API)
    gtex_ok: set[str] = set()
    gtex_path = PROC / "gtex_tissue_tpm.csv"
    if gtex_path.exists():
        gt = pd.read_csv(gtex_path)
        gtex_ok |= set(gt["gene_symbol"].dropna().astype(str).str.upper())
    need_gtex = [g for g in all_genes if g not in gtex_ok]
    chunks_gtex = [need_gtex[i : i + 60] for i in range(0, len(need_gtex), 60)]

    def _gtex_chunk(ch: list[str]) -> set[str]:
        params = [("geneId", g) for g in ch] + [
            ("gencodeVersion", "v26"),
            ("genomeBuild", "GRCh38/hg38"),
            ("itemsPerPage", "250"),
        ]
        js, _ = cached_request(
            "https://gtexportal.org/api/v2/reference/gene",
            params=params,
            cache_key=f"gtex_ref_{_hash_key(ch)}",
            timeout=45,
        )
        found = set()
        for d in (js or {}).get("data", []):
            sym = str(d.get("geneSymbolUpper") or d.get("geneSymbol") or "").upper()
            if sym:
                found.add(sym)
        return found

    with ThreadPoolExecutor(max_workers=4) as ex:
        for fset in ex.map(_gtex_chunk, chunks_gtex):
            gtex_ok |= fset
    print(f"  [DB20] GTEx v8 mapped genes: {len(gtex_ok & set(all_genes))}/{len(all_genes)}")

    # Assemble per-compound indirect DB flags
    out: dict[str, dict] = {}
    for r in valid.itertuples():
        ids = r.ids_code
        dg = derived_genes_by_ids[ids]
        out[ids] = {
            "n_direct_human_targets": len(direct_genes_by_ids[ids]),
            "n_derived_human_genes": len(dg),
            "db14_uniprotkb_9606": int(bool(dg & uniprot_rev_ok)),
            "db15_aop_wiki": int(bool(dg & aop_genes_ok)),
            "db16_string_v12": int(bool(dg & string_ok)),
            "db17_kegg_hsa": int(bool(dg & kegg_ok)),
            "db18_reactome": int(bool(dg & reactome_ok)),
            "db19_opentargets_v4": int(bool(dg & ot_ok)),
            "db19_opentargets_psych_ge03": int(bool(dg & ot_psych_ge03)),
            "db20_gtex_v8": int(bool(dg & gtex_ok)),
            "db21_mygene_v3": int(bool(dg & mygene_ok)),
        }
    print(f"  [Step 2B] 8 indirect DBs done in {time.time()-t0:.1f}s")
    return out


# --------------------------------------------------------------------------- #
# Main: Run Full Pipeline & Print Audit Summary
# --------------------------------------------------------------------------- #
def main():
    t_start = time.time()
    print("=" * 74)
    print("Stage-0 Funnel Audit: INCB Yellow 65th + Green 36th x 21 Databases")
    print("=" * 74)

    df = step1_load_and_verify()

    # Step 2A: 11 compound-level direct DBs
    s_chembl, chembl_accs = query_db03_chembl(df)
    s_bioassay, bioassay_genes = query_db04_pubchem_bioassay(df)
    s_bdb, bdb_genes = query_db05_bindingdb(df)
    s_ctd, ctd_hgenes = query_db06_ctd(df)
    s_lincs = query_db07_lincs(df)
    s_clinpgx, clinpgx_genes = query_db08_clinpgx(df)
    s_dailymed = query_db09_dailymed(df)
    s_faers = query_db10_faers(df)
    s_ctgov = query_db11_clinicaltrials(df)
    s_pubmed = query_db12_pubmed(df)
    s_geo = query_db13_geo_gds(df)

    # Step 2B: 8 target/gene/pathway indirect DBs
    s_ind = map_indirect_8_dbs(df, chembl_accs, bioassay_genes, bdb_genes, ctd_hgenes, clinpgx_genes)

    # Merge all 21 DB indicators + counts onto the 354-row master table
    rows = []
    for r in df.itertuples():
        ids = r.ids_code
        cid_ok = int(r.db02_pubchem_single_cid)
        c3 = s_chembl.get(ids, {"has": 0, "n": 0, "mid": ""})
        c4 = s_bioassay.get(ids, {"has": 0, "n": 0})
        c5 = s_bdb.get(ids, {"has": 0, "n": 0})
        c6 = s_ctd.get(ids, {"has": 0, "n": 0})
        c7 = s_lincs.get(ids, {"has": 0, "n": 0})
        c8 = s_clinpgx.get(ids, {"has": 0, "n": 0})
        c9 = s_dailymed.get(ids, {"has": 0, "n": 0})
        c10 = s_faers.get(ids, {"has": 0, "has_generic": 0, "generic_n": 0, "medicinal_n": 0})
        c11 = s_ctgov.get(ids, {"has": 0, "n": 0})
        c12 = s_pubmed.get(ids, {"has": 0, "n": 0})
        c13 = s_geo.get(ids, {"has": 0, "n": 0, "ids": ""})
        ind = s_ind.get(
            ids,
            {
                "n_direct_human_targets": 0,
                "n_derived_human_genes": 0,
                "db14_uniprotkb_9606": 0,
                "db15_aop_wiki": 0,
                "db16_string_v12": 0,
                "db17_kegg_hsa": 0,
                "db18_reactome": 0,
                "db19_opentargets_v4": 0,
                "db19_opentargets_psych_ge03": 0,
                "db20_gtex_v8": 0,
                "db21_mygene_v3": 0,
            },
        )

        has_mech = int(c3["has"] or c4["has"] or c5["has"])
        has_clin_any = int(c9["has"] or c8["has"] or c10["has"])
        has_clin_gen = int(c9["has"] or c8["has"] or c10["has_generic"])

        opt1 = int(cid_ok and has_mech)
        opt2 = int(cid_ok and has_mech and has_clin_any)
        opt2_gen = int(cid_ok and has_mech and has_clin_gen)
        opt3 = int(cid_ok and c3["has"] and c6["has"] and c8["has"] and c9["has"])

        n_comp11 = sum([c3["has"], c4["has"], c5["has"], c6["has"], c7["has"], c8["has"],
                        c9["has"], c10["has"], c11["has"], c12["has"], c13["has"]])
        n_ind8 = sum([
            ind["db14_uniprotkb_9606"], ind["db15_aop_wiki"], ind["db16_string_v12"],
            ind["db17_kegg_hsa"], ind["db18_reactome"], ind["db19_opentargets_v4"],
            ind["db20_gtex_v8"], ind["db21_mygene_v3"],
        ])
        n_tot21 = int(r.db01_incb_valid_entity) + cid_ok + n_comp11 + n_ind8

        rows.append({
            "list": r.list,
            "ids_code": ids,
            "schedule": r.schedule,
            "inn": r.inn,
            "query_name": r.query_name,
            "cas_incb": r.cas_incb,
            "lookup_grade": r.lookup_grade,
            "db01_incb_valid_entity": int(r.db01_incb_valid_entity),
            "exclusion_reason": r.exclusion_reason,
            "pubchem_cid": int(r.pubchem_cid),
            "inchikey": r.inchikey,
            "db02_pubchem_single_cid": cid_ok,
            "molecule_chembl_id": c3["mid"],
            "db03_chembl_human_lt10uM": c3["has"],
            "chembl_human_lt10uM_n": c3["n"],
            "db04_pubchem_bioassay_human_active": c4["has"],
            "pubchem_bioassay_human_active_n": c4["n"],
            "db05_bindingdb": c5["has"],
            "bindingdb_n": c5["n"],
            "db06_ctd": c6["has"],
            "ctd_n": c6["n"],
            "db07_lincs_l1000": c7["has"],
            "lincs_l1000_n": c7["n"],
            "db08_clinpgx": c8["has"],
            "clinpgx_n": c8["n"],
            "db09_dailymed_v2": c9["has"],
            "dailymed_v2_n": c9["n"],
            "db10_openfda_faers": c10["has"],
            "db10_openfda_faers_generic": c10["has_generic"],
            "faers_generic_n": c10["generic_n"],
            "faers_medicinal_n": c10["medicinal_n"],
            "db11_clinicaltrials_v2": c11["has"],
            "clinicaltrials_v2_n": c11["n"],
            "db12_pubmed_human_ddi": c12["has"],
            "pubmed_human_ddi_n": c12["n"],
            "db13_geo_gds": c13["has"],
            "geo_gds_n": c13["n"],
            "geo_gds_ids": c13["ids"],
            "n_direct_human_targets": ind["n_direct_human_targets"],
            "n_derived_human_genes": ind["n_derived_human_genes"],
            "db14_uniprotkb_9606": ind["db14_uniprotkb_9606"],
            "db15_aop_wiki": ind["db15_aop_wiki"],
            "db16_string_v12": ind["db16_string_v12"],
            "db17_kegg_hsa": ind["db17_kegg_hsa"],
            "db18_reactome": ind["db18_reactome"],
            "db19_opentargets_v4": ind["db19_opentargets_v4"],
            "db19_opentargets_psych_ge03": ind["db19_opentargets_psych_ge03"],
            "db20_gtex_v8": ind["db20_gtex_v8"],
            "db21_mygene_v3": ind["db21_mygene_v3"],
            "n_compound_dbs_11": n_comp11,
            "n_indirect_dbs_8": n_ind8,
            "n_total_dbs_21": n_tot21,
            "pass_option1_loose": opt1,
            "pass_option2_mech_clin": opt2,
            "pass_option2_generic_only": opt2_gen,
            "pass_option3_strict_4axis": opt3,
            "is_core5": int(r.inn.upper() in CORE5),
        })

    out_df = pd.DataFrame(rows)
    out_df.to_csv(OUT_CSV, index=False, encoding="utf-8-sig")
    print(f"\nSaved: {OUT_CSV} shape={out_df.shape} (elapsed={time.time()-t_start:.1f}s)")

    # Print structured summary
    print("\n" + "=" * 74)
    print("(1) 21-DB COVERAGE SUMMARY (out of 354 unique INCB / 319 single-CID)")
    print("=" * 74)
    db_cols = [
        ("01. INCB Valid Entity (post-exclusion)", "db01_incb_valid_entity"),
        ("02. PubChem PUG REST (single CID)", "db02_pubchem_single_cid"),
        ("03. ChEMBL REST (human <10 uM)", "db03_chembl_human_lt10uM"),
        ("04. PubChem BioAssay (human Active)", "db04_pubchem_bioassay_human_active"),
        ("05. BindingDB (local REST <=10 uM)", "db05_bindingdb"),
        ("06. CTD (chem-gene >=1)", "db06_ctd"),
        ("07. LINCS L1000 (Chem Pert >=1)", "db07_lincs_l1000"),
        ("08. ClinPGx (drug-gene >=1)", "db08_clinpgx"),
        ("09. DailyMed v2 (FDA SPL >=1)", "db09_dailymed_v2"),
        ("10. openFDA FAERS (any >=1)", "db10_openfda_faers"),
        ("10b. openFDA FAERS (generic_name >=1)", "db10_openfda_faers_generic"),
        ("11. ClinicalTrials.gov v2 (>=1)", "db11_clinicaltrials_v2"),
        ("12. PubMed E-utilities (human DDI/PK)", "db12_pubmed_human_ddi"),
        ("13. GEO curated GDS (>=1)", "db13_geo_gds"),
        ("14. UniProtKB (reviewed, 9606)", "db14_uniprotkb_9606"),
        ("15. AOP-Wiki", "db15_aop_wiki"),
        ("16. STRING v12", "db16_string_v12"),
        ("17. KEGG REST (hsa)", "db17_kegg_hsa"),
        ("18. Reactome", "db18_reactome"),
        ("19. Open Targets v4 (6 psych)", "db19_opentargets_v4"),
        ("20. GTEx v8", "db20_gtex_v8"),
        ("21. MyGene.info v3", "db21_mygene_v3"),
    ]
    for label, col in db_cols:
        ny = int(out_df.loc[out_df["list"] == "Yellow", col].sum())
        ng = int(out_df.loc[out_df["list"] == "Green", col].sum())
        print(f"  {label:42s}: Total={ny+ng:3d} (Yellow={ny:3d}, Green={ng:3d})")

    print("\n" + "=" * 74)
    print("(2) CUTOFF OPTIONS & CORE-5 SURVIVAL")
    print("=" * 74)
    for label, col in [
        ("Option 1 (Loose: CID & Mech)", "pass_option1_loose"),
        ("Option 2 (Mech+Clin [FAERS any] - REC)", "pass_option2_mech_clin"),
        ("Option 2b (Mech+Clin [FAERS generic])", "pass_option2_generic_only"),
        ("Option 3 (Strict 4-axis: ChEMBL+CTD+ClinPGx+DailyMed)", "pass_option3_strict_4axis"),
    ]:
        ny = int(out_df.loc[out_df["list"] == "Yellow", col].sum())
        ng = int(out_df.loc[out_df["list"] == "Green", col].sum())
        pairs = ny * ng + (ny + ng) * 14
        c5_status = {}
        for c in CORE5:
            sub = out_df[out_df["inn"].str.upper() == c]
            c5_status[c] = int(sub[col].iloc[0]) if len(sub) else -1
        n_c5 = sum(v == 1 for v in c5_status.values())
        missing = [k for k, v in c5_status.items() if v != 1]
        print(
            f"  {label}\n"
            f"    Yellow={ny}, Green={ng}, Total={ny+ng}, Candidate Pairs={pairs:,} "
            f"| Core-5: {n_c5}/5 (missing={missing})"
        )

    print("\n--- Core-5 Detailed Row View ---")
    c5_df = out_df[out_df["is_core5"] == 1][
        [
            "list", "inn", "db03_chembl_human_lt10uM", "db04_pubchem_bioassay_human_active",
            "db05_bindingdb", "db06_ctd", "db07_lincs_l1000", "db08_clinpgx",
            "db09_dailymed_v2", "db10_openfda_faers", "db10_openfda_faers_generic",
            "db11_clinicaltrials_v2", "db12_pubmed_human_ddi", "db13_geo_gds",
            "n_total_dbs_21", "pass_option1_loose", "pass_option2_mech_clin", "pass_option3_strict_4axis",
        ]
    ]
    print(c5_df.to_string(index=False))


if __name__ == "__main__":
    main()
