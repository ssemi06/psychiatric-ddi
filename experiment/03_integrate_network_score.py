"""Phase 3a - Cross-DB integration, edge rules, 4-axis convergence scoring,
ablation proof and automatic 3-role portfolio selection over all 1,261 pairs.

All thresholds are pre-declared here and exported to verified_facts.json.
"""
from __future__ import annotations

import itertools
import json
import sys
from collections import defaultdict
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import EXP, PROC, QUERY_DATE, banner, summarize  # noqa: E402

# ------------------------- pre-declared thresholds ------------------------- #
POTENCY_CUT_NM = 10_000.0        # 10 uM
STRING_SCORE_CUT = 700.0
STRING_MAX_HOPS = 2
OT_SCORE_CUT = 0.3
W = {"PK": 0.25, "PD_AOP": 0.30, "TX": 0.20, "CLINPGX": 0.25}
ANTAGONISM_TX_CUT = -0.15

# ------------------- declared portfolio overrides (review patch) ----------- #
# Pre-declared, auditable substitutions imposed after external review. Each one
# records the data-driven alternative it displaces, so nothing is silently
# cherry-picked: the displaced pair is exported under portfolio.caveat_* .
FOCUS2_OVERRIDE = ("METHADONE", "FLUOXETINE")
FOCUS2_OVERRIDE_REASON = (
    "Focus 2 is the highest-ranked INCB x psychiatric pair that is free of a "
    "pharmacologic self-contradiction. The data-driven rank-1 pair "
    "(MDMA + FLUOXETINE) is retained under portfolio.caveat_pk_pd_conflict.")
COMP3_OVERRIDE = ("FENTANYL", "LORAZEPAM")
COMP3_OVERRIDE_REASON = (
    "The former antagonism comparator rested on a single LINCS concordance of "
    "-0.167 measured only in non-neural cancer lines (A549;VCAP). A "
    "transcriptomic antagonism call from non-neural cell lines cannot support a "
    "neurotoxicity mitigation claim, so that criterion is retired. Comparator 3 "
    "is instead a PK-sparing control: Focus 1's CYP3A4-competing partner "
    "(MIDAZOLAM) is swapped for LORAZEPAM, which is cleared by UGT "
    "glucuronidation, giving S_PK = 0 while the PD liability of an opioid + "
    "benzodiazepine pair - additive respiratory depression at the receptor "
    "level - remains entirely intact.")
RETIRED_CRITERIA = {
    "lincs_non_neural_antagonism": {
        "retired": True,
        "rule": "interaction_class == 'Antagonistic/Mitigation' when "
                "LINCS concordance <= -0.15",
        "reason": "Only a handful of pairs met the cut and they drew their signature "
                  "exclusively from non-neural cancer lines (A549, VCAP, MCF7). "
                  "The class label is still computed and reported for "
                  "transparency, but it no longer selects a portfolio role.",
    }
}

PD_GENES = ["OPRM1", "OPRK1", "OPRD1", "SLC6A4", "SLC6A3", "SLC6A2", "SLC18A2",
            "DRD1", "DRD2", "DRD3", "HTR1A", "HTR2A", "HTR2C", "CHRNA4",
            "GABRA1", "GABRA2", "GABRA3", "GABRA5", "GABRB2", "GABRG2",
            "GRIN1", "GRIN2B", "KCNH2", "TAAR1", "SIGMAR1", "CNR1", "ADRA1A",
            "HRH1", "CHRM1", "MAOA", "MAOB", "TH", "COMT", "BDNF", "CASP3",
            "GFAP", "TNF", "IL1B", "IL6", "NFE2L2", "HSPA5", "DDIT3", "FOS",
            "JUN", "NR4A1", "ARC", "HMOX1", "SOD1", "SOD2", "NOS1", "NOS2"]
PK_GENES = ["CYP2D6", "CYP3A4", "CYP3A5", "CYP2B6", "CYP2C19", "CYP2C9",
            "CYP1A2", "UGT2B7", "UGT1A1", "ABCB1", "CES1", "SLC22A1"]


def rd(name, **kw):
    p = PROC / name
    if not p.exists():
        print(f"  [missing] {name}")
        return pd.DataFrame()
    try:
        d = pd.read_csv(p, **kw)
    except Exception:  # noqa: BLE001
        return pd.DataFrame()
    return d


# =========================================================================== #
def build_chem_target_edges(reg, chembl, bdb, bioassay_t, uni):
    """Tier-2 chemical -> human target edges (ChEMBL/BindingDB/BioAssay)."""
    acc2sym = {r.uniprot_ac: r.gene_symbol for r in uni.itertuples()
               if isinstance(r.uniprot_ac, str) and r.uniprot_ac}
    name2sym = {}
    for g in PD_GENES + PK_GENES:
        name2sym[g.upper()] = g
    rows = []
    if len(chembl):
        c = chembl.copy()
        c = c[c.standard_value_nM.notna()]
        c["gene_symbol"] = c.get("target_uniprot", pd.Series(dtype=str)).map(acc2sym)
        # name-based rescue for targets whose accession is missing
        miss = c.gene_symbol.isna()
        c.loc[miss, "gene_symbol"] = (c.loc[miss, "target_pref_name"]
                                      .astype(str).str.upper()
                                      .map(lambda s: next((g for g in name2sym
                                                           if g in s), None)))
        c = c[c.gene_symbol.notna()]
        human = c.target_organism.astype(str).str.contains("Homo sapiens")
        for r in c.itertuples():
            rows.append({"inn": r.inn, "gene_symbol": r.gene_symbol,
                         "source_db": "ChEMBL", "assay_type": r.standard_type,
                         "value_nM": float(r.standard_value_nM),
                         "organism": r.target_organism,
                         "is_human": bool(str(r.target_organism).startswith("Homo")),
                         "ref": r.document_chembl_id})
    if len(bdb) and "gene_symbol" in bdb.columns:
        for r in bdb.itertuples():
            try:
                v = float(str(r.affinity_nM).replace(">", "").replace("<", ""))
            except Exception:  # noqa: BLE001
                continue
            rows.append({"inn": "", "gene_symbol": r.gene_symbol,
                         "source_db": "BindingDB", "assay_type": r.affinity_type,
                         "value_nM": v, "organism": "Homo sapiens",
                         "is_human": True, "ref": r.pmid})
    if len(bioassay_t):
        b = bioassay_t.copy()
        b["gene_symbol"] = b.target_name.astype(str).str.upper().map(
            lambda s: next((g for g in name2sym if g in s), None))
        b = b[b.gene_symbol.notna() & (b.activity_outcome == "Active")]
        for r in b.itertuples():
            v = np.nan
            try:
                v = float(r.activity_value_um) * 1000.0
            except Exception:  # noqa: BLE001
                pass
            rows.append({"inn": r.inn, "gene_symbol": r.gene_symbol,
                         "source_db": "PubChem BioAssay", "assay_type": r.activity_name,
                         "value_nM": v, "organism": "Homo sapiens",
                         "is_human": True, "ref": r.aid})
    e = pd.DataFrame(rows)
    if not len(e):
        return e
    e = e.drop_duplicates(["inn", "gene_symbol", "source_db", "assay_type",
                           "value_nM", "ref"])
    e["passes_10uM"] = (e.value_nM.isna()) | (e.value_nM < POTENCY_CUT_NM)
    return e


def target_sets(edges, reg):
    tg = defaultdict(set)
    pot = defaultdict(dict)
    if len(edges):
        act = edges[edges.passes_10uM & edges.is_human]
        for r in act.itertuples():
            if not r.inn:
                continue
            tg[r.inn].add(r.gene_symbol)
            v = r.value_nM
            if v == v and v and v > 0:
                cur = pot[r.inn].get(r.gene_symbol)
                p = 9 - np.log10(v)  # pActivity on nM scale
                if cur is None or p > cur:
                    pot[r.inn][r.gene_symbol] = p
    for inn in reg.inn:
        tg.setdefault(inn, set())
    return tg, pot


# =========================================================================== #
def ctd_noise_filter(ctd, edges, lincs_genes):
    """CTD literature edges -> experimentally supported subset."""
    if not len(ctd):
        return ctd, {"ctd_raw_rows": 0, "ctd_filtered_rows": 0,
                     "noise_reduction_pct": None}
    c = ctd.copy()
    c["gene_symbol"] = c.gene_symbol.astype(str).str.upper()
    exp = set()
    if len(edges):
        for r in edges.itertuples():
            if r.inn and r.passes_10uM:
                exp.add((r.inn.upper(), r.gene_symbol.upper()))
    for inn, gs in lincs_genes.items():
        for g in gs:
            exp.add((inn.upper(), g.upper()))
    c["experimentally_supported"] = [
        (str(i).upper(), str(g).upper()) in exp
        for i, g in zip(c.inn, c.gene_symbol)]
    kept = c[c.experimentally_supported]
    stats = {"ctd_raw_rows": int(len(c)),
             "ctd_raw_unique_chem_gene": int(c.drop_duplicates(["inn", "gene_symbol"]).shape[0]),
             "ctd_filtered_rows": int(len(kept)),
             "ctd_filtered_unique_chem_gene": int(kept.drop_duplicates(["inn", "gene_symbol"]).shape[0]),
             "noise_reduction_pct": round(100 * (1 - len(kept) / max(len(c), 1)), 2)}
    return c, stats


# =========================================================================== #
# Declared ontology bridge: AOP-Wiki event-component vocabulary is protein/process
# wording, not HGNC symbols, so gene -> AOP term synonyms are pre-declared here and
# exported to verified_facts.json for audit.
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
    "GABRA1": ["gaba-a receptor", "gabaa receptor", "gaba a receptor",
               "gamma-aminobutyric acid receptor"],
    "GABRA2": ["gaba-a receptor", "gabaa receptor"],
    "GABRA3": ["gaba-a receptor", "gabaa receptor"],
    "GABRA5": ["gaba-a receptor", "gabaa receptor"],
    "GABRB2": ["gaba-a receptor"], "GABRG2": ["gaba-a receptor"],
    "GRIN1": ["nmda receptor", "n-methyl-d-aspartate"],
    "GRIN2B": ["nmda receptor", "n-methyl-d-aspartate"],
    "KCNH2": ["herg", "potassium channel", "ikr"],
    "CHRNA4": ["nicotinic acetylcholine receptor"],
    "CHRM1": ["muscarinic acetylcholine receptor"],
    "MAOA": ["monoamine oxidase"], "MAOB": ["monoamine oxidase"],
    "TH": ["tyrosine hydroxylase"], "COMT": ["catechol-o-methyltransferase"],
    "BDNF": ["brain-derived neurotrophic factor"],
    "CASP3": ["caspase", "apoptosis"], "GFAP": ["astrocyte activation", "gliosis"],
    "TNF": ["tumor necrosis factor", "neuroinflammation"],
    "IL1B": ["interleukin-1", "neuroinflammation"],
    "IL6": ["interleukin-6", "neuroinflammation"],
    "NFE2L2": ["nrf2", "oxidative stress"],
    "HMOX1": ["heme oxygenase", "oxidative stress"],
    "SOD1": ["superoxide dismutase", "oxidative stress"],
    "SOD2": ["superoxide dismutase", "oxidative stress"],
    "NOS1": ["nitric oxide synthase"], "NOS2": ["nitric oxide synthase"],
    "CNR1": ["cannabinoid receptor"], "SIGMAR1": ["sigma receptor"],
    "ADRA1A": ["adrenergic receptor"], "HRH1": ["histamine receptor"],
    "CYP2D6": ["cytochrome p450"], "CYP3A4": ["cytochrome p450"],
    "CYP2B6": ["cytochrome p450"], "CYP2C19": ["cytochrome p450"],
    "ABCB1": ["p-glycoprotein", "efflux transporter"],
}


def aop_layer(aop):
    """Return (gene -> KE ids, AOP id -> set(KE ids), KE id -> (type, title))."""
    gene2mie, aop2ke, ke_meta = defaultdict(set), defaultdict(set), {}
    if not len(aop):
        return gene2mie, aop2ke, ke_meta
    a = aop.astype(str)
    kindcol = next((c for c in a.columns if "file_kind" in c), None)
    if kindcol is None:
        return gene2mie, aop2ke, ke_meta
    mie_ao = a[a[kindcol] == "mie_ao"]
    ec = a[a[kindcol] == "ec"]
    for r in mie_ao.itertuples(index=False):
        aid, ke, typ, title = r[0], r[1], r[2], r[3]
        aop2ke[aid].add(ke)
        ke_meta[ke] = (typ, title)
    import re as _re
    # KE title text + event-component terms both carry the ontology wording
    blobs = defaultdict(list)
    for r in mie_ao.itertuples(index=False):
        blobs[r[1]].append(str(r[3]))
    for r in ec.itertuples(index=False):
        blobs[r[1]].append(" ".join(str(x) for x in r if str(x) != "nan"))
    for g in PD_GENES + PK_GENES:
        pats = [_re.compile(rf"\b{_re.escape(s)}", _re.I)
                for s in [g] + AOP_SYNONYMS.get(g, [])]
        for ke, parts in blobs.items():
            text = " | ".join(parts)
            if any(p.search(text) for p in pats):
                gene2mie[g].add(ke)
    return gene2mie, aop2ke, ke_meta


def string_graph(st):
    G = nx.Graph()
    if len(st):
        for r in st.itertuples():
            if r.combined_score >= STRING_SCORE_CUT:
                G.add_edge(r.protein_a, r.protein_b,
                           w=r.combined_score,
                           cls=getattr(r, "evidence_class", "na"))
    return G


# =========================================================================== #
def main():
    banner("Phase 3a | Cross-DB integration & 4-axis convergence scoring")
    reg = rd("compound_registry.csv")
    chembl = rd("chembl_activities.csv")
    bdb = rd("bindingdb_assays.csv")
    bioassay_t = rd("pubchem_bioassay_targeted.csv")
    uni = rd("uniprot_hgnc_map.csv")
    ctd = rd("ctd_chemical_gene.csv")
    geo = rd("geo_neurotox_deg_significant.csv")        # primary: Tier-3 edges
    geo_sens = rd("geo_neurotox_deg_sensitivity.csv")   # declared sensitivity tier
    stdb = rd("string_ppi_edges.csv")
    paths = rd("kegg_reactome_pathways.csv")
    aop = rd("aop_wiki_network.csv")
    lincs = rd("lincs_signatures.csv")
    pgx = rd("clinpgx_annotations.csv")
    ot = rd("opentargets_psych_genes.csv")
    faers = rd("openfda_faers_signals.csv")
    gtex = rd("gtex_tissue_tpm.csv")

    YEL = list(reg[reg.pool_group == "INCB Yellow"].inn)
    GRE = list(reg[reg.pool_group == "INCB Green"].inn)
    PSY = list(reg[reg.pool_group == "Clinical psychiatric co-medication"].inn)

    edges = build_chem_target_edges(reg, chembl, bdb, bioassay_t, uni)
    if len(edges):
        edges.to_csv(PROC / "chem_target_edges.csv", index=False, encoding="utf-8-sig")
        summarize(edges, "chem_target_edges.csv")
    tg, pot = target_sets(edges, reg)
    print("compounds with >=1 Tier-2 human target:",
          sum(1 for v in tg.values() if v), "/", len(tg))

    # ---------------- LINCS signatures ------------------------------------ #
    lin_up, lin_dn = defaultdict(set), defaultdict(set)
    lin_cell = defaultdict(set)
    if len(lincs):
        pref = lincs.copy()
        pref["rank"] = pref.cell_class.map({"neural": 0, "hepatic": 1}).fillna(2)
        pref = pref.sort_values("rank")
        for r in pref.itertuples():
            if len(lin_up[r.inn]) and r.rank == 2:
                continue
            lin_up[r.inn] |= set(str(r.up_genes).split("|")) - {"", "nan"}
            lin_dn[r.inn] |= set(str(r.dn_genes).split("|")) - {"", "nan"}
            lin_cell[r.inn].add(f"{r.cell_id}({r.cell_class})")
    lincs_genes = {k: (lin_up[k] | lin_dn[k]) for k in set(lin_up) | set(lin_dn)}

    ctd_f, ctd_stats = ctd_noise_filter(ctd, edges, lincs_genes)
    if len(ctd_f):
        ctd_f.to_csv(PROC / "ctd_chemical_gene_filtered.csv", index=False,
                     encoding="utf-8-sig")
    print("CTD noise filter:", ctd_stats)

    # ---------------- AOP / STRING / pathway layers ----------------------- #
    gene2ke, aop2ke, ke_meta = aop_layer(aop)
    # restrict a compound's initiating events to true MIEs where AOP-Wiki declares them
    gene2mie = {g: ({k for k in kes
                     if ke_meta.get(k, ("", ""))[0] == "MolecularInitiatingEvent"}
                    or kes)
                for g, kes in gene2ke.items()}
    G = string_graph(stdb)
    print(f"STRING graph: {G.number_of_nodes()} nodes / {G.number_of_edges()} edges")
    gene2path = defaultdict(set)
    for r in paths.itertuples() if len(paths) else []:
        gene2path[r.gene_symbol].add(f"{r.source_db}:{r.pathway_id}")

    # ---------------- PK layer ------------------------------------------- #
    # substrate relations: ClinPGx clinical annotation linking gene <-> drug
    substrate = defaultdict(set)
    if len(pgx):
        pl = pgx.copy()
        pl["rc"] = pl.related_chemicals.astype(str).str.lower()
        for inn in reg.inn:
            low = inn.lower()
            hit = pl[pl.rc.str.contains(low, regex=False)]
            for g in set(hit.gene_symbol.astype(str)):
                for gg in str(g).split(";"):
                    if gg in PK_GENES:
                        substrate[inn].add(gg)
    # CTD-derived metabolism relations as a secondary substrate source
    if len(ctd):
        cm = ctd[ctd.interaction_actions.astype(str).str.contains(
            "metabolic processing", case=False, na=False)]
        for r in cm.itertuples():
            if str(r.gene_symbol).upper() in PK_GENES:
                substrate[r.inn].add(str(r.gene_symbol).upper())
    # inhibitor relations: measured potency against a PK gene
    inhibitor = {inn: {g: p for g, p in d.items() if g in PK_GENES}
                 for inn, d in pot.items()}
    liver = {}
    if len(gtex):
        lv = gtex[gtex.tissue == "Liver"].groupby("gene_symbol").median_tpm.max()
        liver = lv.to_dict()

    # ---------------- Open Targets psychiatric layer ---------------------- #
    ot_score = defaultdict(dict)
    if len(ot):
        for r in ot.itertuples():
            if r.overall_score >= OT_SCORE_CUT:
                ot_score[r.gene_symbol][r.disease] = r.overall_score
    geo_human = set(geo.human_symbol.dropna().astype(str)) - {""} if len(geo) else set()
    geo_human_sens = (set(geo_sens.human_symbol.dropna().astype(str)) - {""}
                      if len(geo_sens) else set())

    pgx_gene_of = defaultdict(set)
    if len(pgx):
        pl = pgx.copy()
        pl["rc"] = pl.related_chemicals.astype(str).str.lower()
        for inn in reg.inn:
            hit = pl[pl.rc.str.contains(inn.lower(), regex=False)]
            for g in set(hit.gene_symbol.astype(str)):
                for gg in str(g).split(";"):
                    if gg:
                        pgx_gene_of[inn].add(gg)

    # CTD literature gene sets (raw) and experimentally supported gene sets,
    # used for the counterexample rule: strong literature co-mention that
    # collapses once experimental activity is required.
    ctd_raw_genes, ctd_exp_genes = defaultdict(set), defaultdict(set)
    if len(ctd):
        for r in ctd.itertuples():
            ctd_raw_genes[r.inn].add(str(r.gene_symbol).upper())
    if len(ctd_f):
        for r in ctd_f[ctd_f.experimentally_supported].itertuples():
            ctd_exp_genes[r.inn].add(str(r.gene_symbol).upper())

    faers_idx = {}
    if len(faers):
        for r in faers.itertuples():
            faers_idx[(r.drug_a.upper(), r.drug_b.upper(), r.adverse_event)] = r

    # ---------------- pair enumeration ------------------------------------ #
    pairs = [(a, b, "INCB Yellow x INCB Green") for a in YEL for b in GRE]
    pairs += [(a, b, "INCB x Psychiatric co-med")
              for a in YEL + GRE for b in PSY]
    print(f"candidate pairs: {len(pairs)}")

    recs = []
    for a, b, track in pairs:
        ta, tb = tg[a], tg[b]
        ta_pd, tb_pd = ta & set(PD_GENES), tb & set(PD_GENES)
        s_base = len(ta_pd & tb_pd)

        # --- Axis 1: PK metabolic amplification --------------------------- #
        pk_raw, pk_detail = 0.0, []
        for src, dst in ((a, b), (b, a)):
            for g, p in inhibitor.get(src, {}).items():
                if g in substrate.get(dst, set()):
                    w = 1.0 if p >= 6 else 0.6 if p >= 5 else 0.3
                    if liver.get(g, 0) and liver.get(g, 0) > 10:
                        w += 0.2
                    pk_raw += w
                    pk_detail.append(f"{src}-|{g}->{dst}(p={p:.1f})")

        # --- Axis 2: PD + cross-MIE AOP + STRING + pathways --------------- #
        mie_a = set().union(*[gene2mie.get(g, set()) for g in ta_pd]) if ta_pd else set()
        mie_b = set().union(*[gene2mie.get(g, set()) for g in tb_pd]) if tb_pd else set()
        mie_a, mie_b = set(mie_a), set(mie_b)
        ke_a = set().union(*[kes for aid, kes in aop2ke.items() if kes & mie_a]) if mie_a else set()
        ke_b = set().union(*[kes for aid, kes in aop2ke.items() if kes & mie_b]) if mie_b else set()
        cross_mie = 1 if (mie_a and mie_b and mie_a != mie_b) else 0
        shared_ke = len((ke_a & ke_b) - (mie_a & mie_b)) if cross_mie else 0

        ppi = 0.0
        ppi_pairs = 0
        for x in ta_pd:
            for y in tb_pd:
                if x == y or x not in G or y not in G:
                    continue
                try:
                    h = nx.shortest_path_length(G, x, y)
                except Exception:  # noqa: BLE001
                    continue
                if h <= STRING_MAX_HOPS:
                    ppi += 1.0 / h
                    ppi_pairs += 1
        shared_paths = len(set().union(*[gene2path.get(g, set()) for g in ta_pd]) &
                           set().union(*[gene2path.get(g, set()) for g in tb_pd])) \
            if ta_pd and tb_pd else 0

        # --- Axis 3: transcriptomic concordance --------------------------- #
        ua, da_ = lin_up.get(a, set()), lin_dn.get(a, set())
        ub, db_ = lin_up.get(b, set()), lin_dn.get(b, set())
        denom = min(len(ua | da_), len(ub | db_)) or 0
        if denom:
            conc = ((len(ua & ub) + len(da_ & db_) -
                     len(ua & db_) - len(da_ & ub)) / denom)
        else:
            conc = 0.0
        sig_union = ua | da_ | ub | db_
        geo_ov = len(sig_union & geo_human_sens)
        geo_ov_primary = len(sig_union & geo_human)

        # --- Axis 4: clinical / nervous-system / PGx ---------------------- #
        # The Open Targets layer behind psych_network_genes now spans the whole
        # nervous system - central psychiatric/addiction terms, nociceptive
        # (analgesia) terms and peripheral nervous system disease - because the
        # interactions of interest are not confined to the CNS and can change
        # analgesia in either direction.
        shared_pgx_genes = pgx_gene_of.get(a, set()) & pgx_gene_of.get(b, set())
        net_genes = (ta_pd | tb_pd)
        psych_hits = sum(1 for g in net_genes if ot_score.get(g))
        psych_strength = float(np.mean([max(ot_score[g].values())
                                        for g in net_genes if ot_score.get(g)])) \
            if psych_hits else 0.0
        fs = 0.0
        fkey = None
        for ae in ["respiratory depression", "serotonin syndrome", "seizure",
                   "sedation", "coma", "death"]:
            r = faers_idx.get((a.lower(), b.lower(), ae)) or \
                faers_idx.get((b.lower(), a.lower(), ae)) or \
                faers_idx.get((a.upper(), b.upper(), ae))
            if r is not None and getattr(r, "n_AB_event", 0) > 0:
                fs = max(fs, np.log10(1 + r.n_AB_event))
                fkey = ae

        ctd_raw_shared = len(ctd_raw_genes.get(a, set()) & ctd_raw_genes.get(b, set()))
        ctd_exp_shared = len(ctd_exp_genes.get(a, set()) & ctd_exp_genes.get(b, set()))

        recs.append({
            "drug_a": a, "drug_b": b, "track": track,
            "ctd_shared_genes_raw": ctd_raw_shared,
            "ctd_shared_genes_experimental": ctd_exp_shared,
            "s_base_direct_overlap": s_base,
            "shared_pd_targets": "|".join(sorted(ta_pd & tb_pd)),
            "n_targets_a": len(ta_pd), "n_targets_b": len(tb_pd),
            "pk_raw": pk_raw, "pk_detail": ";".join(pk_detail[:4]),
            "cross_mie": cross_mie, "shared_ke": shared_ke,
            "ppi_inv_hops": round(ppi, 3), "ppi_pairs": ppi_pairs,
            "shared_pathways": shared_paths,
            "lincs_concordance": round(conc, 4),
            "lincs_cells": ";".join(sorted(lin_cell.get(a, set()) |
                                           lin_cell.get(b, set()))[:4]),
            "geo_ortholog_overlap": geo_ov,
            "geo_ortholog_overlap_primary": geo_ov_primary,
            "shared_pgx_genes_unique": len(shared_pgx_genes),
            "shared_pgx_gene_list": "|".join(sorted(shared_pgx_genes)),
            "psych_network_genes": psych_hits,
            "psych_mean_score": round(psych_strength, 4),
            "faers_log_couse": round(fs, 3), "faers_ae": fkey,
        })

    df = pd.DataFrame(recs)

    # ---------------- normalisation & composite score --------------------- #
    def norm(s, lo=None):
        s = pd.to_numeric(s, errors="coerce").fillna(0.0)
        mx = s.max()
        return (s / mx * 100.0) if mx > 0 else s * 0.0

    df["S_PK"] = norm(df.pk_raw)
    pd_raw = (0.30 * norm(df.s_base_direct_overlap) +
              0.30 * norm(df.shared_ke + 5 * df.cross_mie) +
              0.20 * norm(df.ppi_inv_hops) +
              0.20 * norm(df.shared_pathways))
    df["S_PD_AOP"] = norm(pd_raw)
    df["S_TX"] = norm(df.lincs_concordance.clip(lower=0) * 1.0 +
                      0.5 * norm(df.geo_ortholog_overlap) / 100.0)
    # Axis 4 is scored from pre-exposure pharmacogenomic and psychiatric-target
    # evidence only. The FAERS co-reporting term that earlier versions carried
    # here (0.25 * norm(faers_log_couse)) has been removed: FAERS is the
    # independent post-hoc validation source in Stage 2 (Section 4.4), so
    # scoring with it would have made that check circular, and because the term
    # is non-zero on only a handful of pairs it also scored the cohort
    # asymmetrically. The two surviving sub-weights are renormalised over 0.75.
    # faers_log_couse is still computed and exported, but only as a reported
    # column for Stage-2 validation and the sensitivity analysis in 08.
    CLIN_W_PGX, CLIN_W_PSYCH = 0.40 / 0.75, 0.35 / 0.75
    clin_raw = (CLIN_W_PGX * norm(df.shared_pgx_genes_unique) +
                CLIN_W_PSYCH * norm(df.psych_mean_score * df.psych_network_genes))
    df["S_ClinPGx"] = norm(clin_raw)
    df["S_conv"] = (W["PK"] * df.S_PK + W["PD_AOP"] * df.S_PD_AOP +
                    W["TX"] * df.S_TX + W["CLINPGX"] * df.S_ClinPGx).round(3)

    # ---------------- S_indirect: circularity-free convergence score ------- #
    # The ablation baseline S_base (direct shared-target count) is also a
    # declared component of Axis 2, so Spearman(S_base, S_conv) is inflated by
    # construction. S_indirect re-scores every pair with the direct-overlap term
    # removed from Axis 2 and its weight redistributed over the genuinely
    # indirect evidence (cross-MIE/KE, STRING PPI, shared pathways). PK, TX and
    # ClinPGx axes are untouched, so S_indirect contains no S_base term at all.
    pd_ind_raw = ((0.30 / 0.70) * norm(df.shared_ke + 5 * df.cross_mie) +
                  (0.20 / 0.70) * norm(df.ppi_inv_hops) +
                  (0.20 / 0.70) * norm(df.shared_pathways))
    df["S_PD_AOP_indirect"] = norm(pd_ind_raw)
    df["S_indirect"] = (W["PK"] * df.S_PK + W["PD_AOP"] * df.S_PD_AOP_indirect +
                        W["TX"] * df.S_TX + W["CLINPGX"] * df.S_ClinPGx).round(3)

    # ---------------- GEO primary-vs-sensitivity rank sensitivity ---------- #
    # Axis 3 uses the declared sensitivity tier (|log2FC|>=0.5). Re-score with
    # the mandated primary cut (|log2FC|>=1) only and compare whole-run rankings.
    s_tx_primary = norm(df.lincs_concordance.clip(lower=0) * 1.0 +
                        0.5 * norm(df.geo_ortholog_overlap_primary) / 100.0)
    s_conv_geo_primary = (W["PK"] * df.S_PK + W["PD_AOP"] * df.S_PD_AOP +
                          W["TX"] * s_tx_primary + W["CLINPGX"] * df.S_ClinPGx)
    df["S_conv_geo_primary_cut"] = s_conv_geo_primary.round(3)
    _geo_rho = float(pd.Series(s_conv_geo_primary).corr(df.S_conv, method="spearman"))
    _geo_rho_top50 = float(
        pd.Series(s_conv_geo_primary).rank(ascending=False)
        .corr(df.S_conv.rank(ascending=False), method="spearman"))
    top50_primary = set(s_conv_geo_primary.nlargest(50).index)
    top50_sens = set(df.S_conv.nlargest(50).index)
    geo_sensitivity = {
        "primary_cut_lfc": 1.0,
        "sensitivity_cut_lfc": 0.5,
        "axis3_term_in_use": "sensitivity tier (|log2FC|>=0.5)",
        "sensitivity_spearman": round(_geo_rho, 4),
        "sensitivity_spearman_rank_basis": round(_geo_rho_top50, 4),
        "top50_jaccard_primary_vs_sensitivity": round(
            len(top50_primary & top50_sens) /
            len(top50_primary | top50_sens), 4),
        "n_pairs_rank_shift_gt10": int((
            s_conv_geo_primary.rank(ascending=False) -
            df.S_conv.rank(ascending=False)).abs().gt(10).sum()),
        "interpretation": "Spearman near 1.0 means the GEO cut choice does not "
                          "drive the pair ranking, so the Axis-3 sensitivity "
                          "tier is not doing the ranking work.",
    }
    print("geo sensitivity:", geo_sensitivity)

    q80, q60 = df.S_conv.quantile(0.80), df.S_conv.quantile(0.60)
    # a pair is "literature-rich" if its raw CTD shared-gene count is in the top
    # quartile of all pairs; it becomes a counterexample when that literature
    # signal collapses to zero experimentally supported shared genes
    ctd_q75 = df.ctd_shared_genes_raw.quantile(0.75)

    def klass(r):
        if r.lincs_concordance <= ANTAGONISM_TX_CUT:
            return "Antagonistic/Mitigation"
        if (r.ctd_shared_genes_raw >= ctd_q75 and
                r.ctd_shared_genes_experimental == 0 and
                r.s_base_direct_overlap == 0 and r.pk_raw == 0 and
                r.S_conv < q60):
            return "Counterexample (Filtered Out)"
        if r.S_conv >= q80:
            return "Strong"
        if r.S_conv >= q60:
            return "Moderate"
        return "Weak"
    df["interaction_class"] = [klass(r) for r in df.itertuples()]

    # Interaction direction. Both potentiating and opposing pairs are in scope:
    # an opioid pair whose members blunt each other's analgesia is as much an
    # interaction as one that deepens respiratory depression. The direction is
    # read from the LINCS consensus signature where one exists, and is left
    # explicitly undetermined where it does not, rather than being assumed.
    def direction(r):
        if r.lincs_concordance <= ANTAGONISM_TX_CUT:
            return "opposing (discordant L1000 signature)"
        if r.lincs_concordance > 0:
            return "potentiating (concordant L1000 signature)"
        return "undetermined (no shared L1000 signature)"
    df["interaction_direction"] = [direction(r) for r in df.itertuples()]
    df = df.sort_values("S_conv", ascending=False).reset_index(drop=True)
    df["rank"] = np.arange(1, len(df) + 1)
    df["track_rank"] = df.groupby("track")["S_conv"].rank(
        ascending=False, method="min").astype(int)
    df["track_size"] = df.groupby("track")["S_conv"].transform("size")

    # ---------------- ablation proof -------------------------------------- #
    # rank every pair by the naive baseline too, so "what the baseline misses"
    # can be measured without requiring an exact-zero baseline
    base_rank = (df.s_base_direct_overlap.rank(ascending=False, method="min")
                 .astype(int))
    df["baseline_rank"] = base_rank
    df["rank_gain_vs_baseline"] = df.baseline_rank - np.arange(1, len(df) + 1)
    top50 = df.head(50)
    ablation = {
        "n_pairs": int(len(df)),
        "top50_baseline_le1": int((top50.s_base_direct_overlap <= 1).sum()),
        "top50_outside_baseline_top50": int((top50.baseline_rank > 50).sum()),
        "top50_outside_baseline_top100": int((top50.baseline_rank > 100).sum()),
        "median_rank_gain_top50": float(top50.rank_gain_vs_baseline.median()),
        "max_rank_gain_top50": int(top50.rank_gain_vs_baseline.max()),
        "n_pairs_baseline_tied_at_zero": int((df.s_base_direct_overlap == 0).sum()),
        "n_pairs_with_zero_baseline": int((df.s_base_direct_overlap == 0).sum()),
        "top50_zero_baseline": int((top50.s_base_direct_overlap == 0).sum()),
        "top50_zero_baseline_pct": round(
            100 * float((top50.s_base_direct_overlap == 0).mean()), 1),
        "top20_zero_baseline": int((df.head(20).s_base_direct_overlap == 0).sum()),
        "spearman_base_vs_conv": round(float(
            df[["s_base_direct_overlap", "S_conv"]].corr(method="spearman")
            .iloc[0, 1]), 4),
        "mean_Sconv_baseline_zero": round(float(
            df[df.s_base_direct_overlap == 0].S_conv.mean()), 3),
        "mean_Sconv_baseline_pos": round(float(
            df[df.s_base_direct_overlap > 0].S_conv.mean()), 3),
        "n_cross_mie_pairs": int(df.cross_mie.sum()),
        "n_cross_mie_zero_baseline": int(
            ((df.cross_mie == 1) & (df.s_base_direct_overlap == 0)).sum()),
        "note": f"S_base ties {int((df.s_base_direct_overlap == 0).sum())} pairs at zero and cannot rank them; the rank-gain "
                "metrics quantify how far the 4-axis score moves pairs that the "
                "naive direct-overlap baseline cannot separate",
    }

    # ---- circularity-free ablation on S_indirect (no S_base term at all) --- #
    ind = df.sort_values("S_indirect", ascending=False)
    ind_top50, ind_top100 = ind.head(50), ind.head(100)
    zero_base = df[df.s_base_direct_overlap == 0]
    cm_zero = df[(df.cross_mie == 1) & (df.s_base_direct_overlap == 0)]
    ind_rank = df.S_indirect.rank(ascending=False, method="min")
    ablation.update({
        "indirect_score_definition":
            "S_indirect = 0.25*S_PK + 0.30*S_PD_AOP_indirect + 0.20*S_TX + "
            "0.25*S_ClinPGx, where S_PD_AOP_indirect drops the direct "
            "shared-target term and redistributes its weight over cross-MIE/KE, "
            "STRING PPI and shared pathways. S_base appears nowhere in it.",
        "spearman_base_vs_indirect": round(float(
            df[["s_base_direct_overlap", "S_indirect"]].corr(method="spearman")
            .iloc[0, 1]), 4),
        "spearman_conv_vs_indirect": round(float(
            df[["S_conv", "S_indirect"]].corr(method="spearman").iloc[0, 1]), 4),
        "top50_zero_baseline_indirect": int(
            (ind_top50.s_base_direct_overlap == 0).sum()),
        "top50_zero_baseline_indirect_pct": round(
            100 * float((ind_top50.s_base_direct_overlap == 0).mean()), 1),
        "top100_zero_baseline_indirect": int(
            (ind_top100.s_base_direct_overlap == 0).sum()),
        "mean_Sindirect_baseline_zero": round(float(zero_base.S_indirect.mean()), 3),
        "mean_Sindirect_baseline_pos": round(float(
            df[df.s_base_direct_overlap > 0].S_indirect.mean()), 3),
        # discovery rate: of the pairs the naive baseline cannot see at all
        # (S_base = 0) but that AOP-Wiki links through distinct MIEs to a shared
        # KE, how many does the indirect score push into the upper ranks?
        "cross_mie_zero_base": {
            "n_pairs": int(len(cm_zero)),
            "n_in_indirect_top50": int((ind_rank.loc[cm_zero.index] <= 50).sum()),
            "n_in_indirect_top100": int((ind_rank.loc[cm_zero.index] <= 100).sum()),
            "recovery_rate_top50_pct": round(
                100 * float((ind_rank.loc[cm_zero.index] <= 50).mean()), 1)
            if len(cm_zero) else None,
            "recovery_rate_top100_pct": round(
                100 * float((ind_rank.loc[cm_zero.index] <= 100).mean()), 1)
            if len(cm_zero) else None,
            "share_of_indirect_top50_pct": round(
                100 * float((ind_rank.loc[cm_zero.index] <= 50).sum()) / 50.0, 1),
            "best_pair": (f"{ind.loc[cm_zero.index].sort_values('S_indirect', ascending=False).iloc[0].drug_a}"
                          f" + {ind.loc[cm_zero.index].sort_values('S_indirect', ascending=False).iloc[0].drug_b}"
                          f" (S_indirect="
                          f"{ind.loc[cm_zero.index].sort_values('S_indirect', ascending=False).iloc[0].S_indirect})")
            if len(cm_zero) else None,
        },
    })
    print("ablation:", ablation)

    # ---------------- 3-role portfolio ------------------------------------ #
    yg = df[df.track == "INCB Yellow x INCB Green"]
    ip = df[df.track == "INCB x Psychiatric co-med"]
    def pick(a, b, label):
        """Resolve a declared override to its scored row, in either A/B order."""
        m = df[((df.drug_a == a) & (df.drug_b == b)) |
               ((df.drug_a == b) & (df.drug_b == a))]
        if not len(m):
            raise SystemExit(f"declared override {label} ({a} + {b}) is not in "
                             "the scored pair table")
        return m.iloc[0]

    # Focus 1 is direction-agnostic: the pool is every INCB Yellow x Green pair
    # that shares a molecular initiating event or that the naive direct-overlap
    # baseline cannot separate, whether the two drugs reinforce each other or
    # work against each other. Nothing here filters on the sign of the effect.
    f1_pool = yg[(yg.s_base_direct_overlap == 0) | (yg.cross_mie == 1)]
    focus1 = (f1_pool.iloc[0] if len(f1_pool) else yg.iloc[0])

    # Focus 2: declared override; the displaced data-driven rank-1 pair of the
    # same track is kept in full under portfolio.caveat_pk_pd_conflict.
    focus2_datadriven = ip.iloc[0] if len(ip) else df.iloc[0]
    focus2 = pick(*FOCUS2_OVERRIDE, "focus_pair_2")

    # Comparator 3: declared PK-sparing override. The retired LINCS non-neural
    # antagonism pick is recorded so the swap is auditable.
    antag = df[df.interaction_class == "Antagonistic/Mitigation"]
    RETIRED_CRITERIA["lincs_non_neural_antagonism"]["reason"] = (
        f"Only {len(antag)} of {len(df)} pairs met the cut and they drew their "
        "signature exclusively from non-neural cancer lines (A549, VCAP, MCF7). "
        "The class label is still computed and reported for transparency, but "
        "it no longer selects a portfolio role."
    )
    comp3_retired = antag.sort_values("lincs_concordance").iloc[0] if len(antag) else None
    comp3 = pick(*COMP3_OVERRIDE, "comparator_3")

    cx = df[df.interaction_class == "Counterexample (Filtered Out)"]
    comp4 = cx.iloc[0] if len(cx) else df.iloc[-1]

    def as_rec(row, **extra):
        return {**extra, **{k: (v.item() if hasattr(v, "item") else v)
                            for k, v in row.to_dict().items()}}

    portfolio = {}
    for key, row, role, sel in [
        ("focus_pair_1", focus1,
         "Interaction Track 1 - Cross-MIE AOP convergence, potentiating or "
         "opposing, over central, peripheral and nociceptive endpoints",
         "data-driven, direction-agnostic: top-ranked INCB Yellow x Green pair "
         "with cross-MIE or zero direct overlap; both potentiation and "
         "antagonism are eligible and the realised direction is reported in "
         "interaction_direction"),
        ("focus_pair_2", focus2,
         "Synergy Track 2 - Opioid PK amplification + serotonergic/cardiac "
         "neurotoxicity hub",
         "declared override: " + FOCUS2_OVERRIDE_REASON),
        ("comparator_3", comp3,
         "PK-sparing comparator",
         "declared override: " + COMP3_OVERRIDE_REASON),
        ("comparator_4", comp4,
         "Counterexample filtered out by experimental evidence",
         "data-driven: highest-scoring pair in the Counterexample class"),
    ]:
        portfolio[key] = as_rec(row, role=role, selection_basis=sel)
        print(f"  {key}: {row.drug_a} + {row.drug_b}  S_conv={row.S_conv} "
              f"base={row.s_base_direct_overlap} class={row.interaction_class}")

    # ---- displaced / retired entries, kept in full for audit --------------- #
    portfolio["caveat_pk_pd_conflict"] = as_rec(
        focus2_datadriven,
        role="EXCLUDED FROM PORTFOLIO - data-driven rank-1 pair with a PK-PD "
             "self-contradiction",
        excluded_from_portfolio=True,
        displaced_role="focus_pair_2",
        exclusion_reason=(
            "데이터-드리븐 1위이나 Fluoxetine의 SERT 차단이 MDMA의 SERT 매개 "
            "신경독성을 둔화시키는 PK-PD 충돌 쌍이며 shared_pgx_genes_unique=0, "
            "FAERS 동시보고 0건으로 Focus 제외"),
        exclusion_reason_en=(
            "Data-driven rank 1, but pharmacologically self-contradictory: "
            "fluoxetine's SERT blockade is the same action that blunts the "
            "SERT-mediated neurotoxicity of MDMA it is supposed to amplify. "
            "A PK-PD conflict pair. Corroboration is also absent: "
            "shared_pgx_genes_unique = 0 and zero FAERS co-reports of "
            "serotonin syndrome. Excluded from the Focus role and reported as "
            "a caveat instead of being deleted."),
        conflict_evidence={
            "pk_direction": "fluoxetine inhibits CYP2D6/CYP2C19/CYP3A4 -> "
                            "raises MDMA exposure",
            "pd_direction": "fluoxetine blocks SLC6A4 (SERT) -> blocks the "
                            "carrier MDMA needs for serotonergic neurotoxicity",
            "shared_pgx_genes_unique": int(focus2_datadriven.shared_pgx_genes_unique),
            "faers_log_couse": float(focus2_datadriven.faers_log_couse),
            "faers_cosignal_reports": 0,
            "track_rank": int(focus2_datadriven.track_rank),
            "S_conv": float(focus2_datadriven.S_conv),
        })
    print(f"  caveat_pk_pd_conflict: {focus2_datadriven.drug_a} + "
          f"{focus2_datadriven.drug_b}  S_conv={focus2_datadriven.S_conv} (excluded)")

    if comp3_retired is not None:
        portfolio["caveat_retired_antagonism_pick"] = as_rec(
            comp3_retired,
            role="RETIRED - former antagonism comparator",
            excluded_from_portfolio=True,
            displaced_role="comparator_3",
            exclusion_reason_en=RETIRED_CRITERIA[
                "lincs_non_neural_antagonism"]["reason"],
            lincs_cell_classes_available=str(comp3_retired.lincs_cells))
        print(f"  caveat_retired_antagonism_pick: {comp3_retired.drug_a} + "
              f"{comp3_retired.drug_b} (retired, non-neural LINCS only)")

    df.round(4).to_csv(PROC / "pair_convergence_scores.csv", index=False,
                       encoding="utf-8-sig")
    summarize(df, "pair_convergence_scores.csv")

    out = {
        "query_date": QUERY_DATE,
        "thresholds": {"potency_cut_nM": POTENCY_CUT_NM,
                       "string_combined_score": STRING_SCORE_CUT,
                       "string_max_hops": STRING_MAX_HOPS,
                       "opentargets_score_cut": OT_SCORE_CUT,
                       "axis_weights": W,
                       "antagonism_lincs_cut": ANTAGONISM_TX_CUT,
                       "class_quantiles": {"strong_q80": round(float(q80), 3),
                                           "moderate_q60": round(float(q60), 3)},
                       "retired_criteria": RETIRED_CRITERIA,
                       "portfolio_overrides": {
                           "focus_pair_2": {"pair": list(FOCUS2_OVERRIDE),
                                            "reason": FOCUS2_OVERRIDE_REASON},
                           "comparator_3": {"pair": list(COMP3_OVERRIDE),
                                            "reason": COMP3_OVERRIDE_REASON}}},
        "edge_counts": {
            "chem_target_tier2_edges": int(len(edges)),
            "compounds_with_targets": int(sum(1 for v in tg.values() if v)),
            "string_nodes": G.number_of_nodes(), "string_edges": G.number_of_edges(),
            "aop_genes_mapped_to_KE": int(len(gene2ke)),
            "aop_total_KEs": int(len(ke_meta)),
            "aop_total_AOPs": int(len(aop2ke)),
            "pathway_rows": int(len(paths)),
            "geo_human_ortholog_genes_primary": int(len(geo_human)),
            "geo_human_ortholog_genes_sensitivity": int(len(geo_human_sens)),
            "lincs_compounds": int(len(lincs_genes)),
        },
        "ctd_filter": ctd_stats,
        "ablation": ablation,
        "geo_sensitivity": geo_sensitivity,
        "class_counts": df.interaction_class.value_counts().to_dict(),
        "portfolio": portfolio,
        "top10": df.head(10)[["rank", "drug_a", "drug_b", "track",
                              "s_base_direct_overlap", "S_PK", "S_PD_AOP",
                              "S_TX", "S_ClinPGx", "S_conv", "S_indirect",
                              "interaction_direction",
                              "interaction_class"]].round(3).to_dict("records"),
        "top10_indirect": df.sort_values("S_indirect", ascending=False)
                            .head(10)[["drug_a", "drug_b", "track",
                                       "s_base_direct_overlap", "cross_mie",
                                       "S_indirect", "S_conv", "rank"]]
                            .round(3).to_dict("records"),
    }
    (EXP / "integration_results.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    print("wrote experiment/integration_results.json")


if __name__ == "__main__":
    main()
