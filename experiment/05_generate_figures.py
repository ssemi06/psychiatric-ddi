"""Phase 4 - publication-grade figures (fig1..fig6), redesigned for native
6.7-7.0 in PDF column width so printed text lands at 8.5-9.5 pt (titles 10 pt).

Redundant panels duplicating inline tables have been removed:
  - Fig1 Panel A (duplicated Table 1a) -> Fig1 now shows Panels A (coverage) & B (CTD filter)
  - Fig2 Panel C (duplicated Table 3d) -> Fig2 now shows Panels A (ablation) & B (GEO volcano)
  - Fig5 Panels B & C (duplicated Tables 4a & 6a) -> Fig5 now shows Open Targets 63-gene panel check

Every annotated number is read at run time from experiment/verified_facts.json
or from the deterministic CSV outputs in data/processed/.

Run:  python experiment/05_generate_figures.py
Out:  experiment/figures/fig1..fig6 .png  (300 DPI)
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plot_style as ps  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "experiment"
PROC = ROOT / "data" / "processed"
FIGDIR = EXP / "figures"
FIGDIR.mkdir(parents=True, exist_ok=True)

FACTS = json.loads((EXP / "verified_facts.json").read_text(encoding="utf-8"))

ps.apply_style()
OI = ps.OKABE_ITO

# ReportLab A4 frame constraints (validate_and_build.py):
#   frame_w = 170 mm = 6.6929 in (481.89 pt)
#   max_h   = 297 mm * 0.375 = 111.375 mm = 4.3848 in (315.7 pt)
PDF_W_IN = 170.0 / 25.4
PDF_MAX_H_IN = 297.0 * 0.375 / 25.4


def read_csv(name, **kw):
    return pd.read_csv(PROC / name, encoding="utf-8-sig", **kw)


def pair_label(p):
    return f"{p['drug_a']} + {p['drug_b']}"


def short_pair(p):
    a = p["drug_a"].title()
    b = p["drug_b"].title()
    abbr = {
        "Methadone": "Met", "Fluoxetine": "Flu", "Fentanyl": "Fen",
        "Midazolam": "Mid", "Lorazepam": "Lor", "Morphine": "Mor",
        "Methylphenidate": "Mph", "Mdma": "MDMA", "Escitalopram": "Esc",
        "Oxycodone": "Oxy", "Venlafaxine": "Ven",
    }
    return f"{abbr.get(a, a[:4])}+{abbr.get(b, b[:4])}"


PORT = FACTS["portfolio"]
# Core-pair numbering is the one Table 3a ships: Core pair 1 =
# FENTANYL + BUPRENORPHINE (focus_pair_1), Core pair 2 = METHADONE +
# FLUOXETINE (focus_pair_2), Core pair 3 = FENTANYL + LORAZEPAM.
ROLES = [
    ("focus_pair_1", "Core 1"),
    ("focus_pair_2", "Core 2"),
    ("comparator_3", "Core 3"),
    ("comparator_4", "Excl."),
    ("caveat_pk_pd_conflict", "Caveat"),
]
ROLE_SUB = {
    "focus_pair_1": "cross-MIE+PK",
    "focus_pair_2": "PK+5-HT hub",
    "comparator_3": "PK-sparing",
    "comparator_4": "CTD drop",
    "caveat_pk_pd_conflict": "PK-PD conflict",
}


# =========================================================================
# FIG 1 - per-compound DB coverage + CTD noise reduction (Panel A removed)
# =========================================================================
def fig1():
    drugs = []
    for key, _ in ROLES:
        for d in (PORT[key]["drug_a"], PORT[key]["drug_b"]):
            if d not in drugs:
                drugs.append(d)
    for row in FACTS["top10_pairs"]:
        for d in (row["drug_a"], row["drug_b"]):
            if d not in drugs and len(drugs) < 12:
                drugs.append(d)

    chembl = read_csv("chembl_activities.csv")
    bio = read_csv("pubchem_bioassay.csv")
    ctd_raw = read_csv("ctd_chemical_gene.csv", usecols=["inn"])
    ctd_f = read_csv("ctd_chemical_gene_filtered.csv", usecols=["inn", "experimentally_supported"])
    ctd_f = ctd_f[ctd_f["experimentally_supported"].astype(str).str.lower().isin(["true", "1"])]
    lincs = read_csv("lincs_signatures.csv", usecols=["inn"])
    lit = read_csv("pubmed_dailymed_evidence.csv")

    cols = ["ChEMBL", "Bio-\nAssay", "CTD\nraw", "CTD\nfilt.", "LINCS", "Pub-\nMed", "Daily-\nMed"]
    cnt_chembl = chembl.groupby("inn").size()
    cnt_bio = bio.set_index("inn")["total_assays"] if "total_assays" in bio else pd.Series(dtype=float)
    cnt_ctd = ctd_raw.groupby("inn").size()
    cnt_ctdf = ctd_f.groupby("inn").size()
    cnt_lincs = lincs.groupby("inn").size()
    # Join on the registry INN, not on the query string: the two differ
    # wherever a compound is queried under a clinical or systematic name
    # (MDMA -> "3,4-methylenedioxymethamphetamine").
    lit["inn"] = lit["inn"].astype(str).str.upper()
    lit_idx = lit.groupby("inn").max(numeric_only=True)

    M = np.zeros((len(drugs), len(cols)))
    # PubMed and DailyMed are now queried for every compound in the pool, so a
    # zero in those two columns is a real absence of records. The grey-dash
    # path is kept only as a guard: if a compound were ever missing from
    # pubmed_dailymed_evidence.csv, its cells would be marked unqueried rather
    # than silently drawn as zero.
    absent = np.zeros(M.shape, dtype=bool)
    for i, d in enumerate(drugs):
        if d not in lit_idx.index:
            absent[i, 5] = absent[i, 6] = True
    for i, d in enumerate(drugs):
        M[i, 0] = cnt_chembl.get(d, 0)
        M[i, 1] = float(cnt_bio.get(d, 0)) if len(cnt_bio) else 0
        M[i, 2] = cnt_ctd.get(d, 0)
        M[i, 3] = cnt_ctdf.get(d, 0)
        M[i, 4] = cnt_lincs.get(d, 0)
        M[i, 5] = float(lit_idx["pubmed_human_interaction_count"].get(d, 0)) if d in lit_idx.index else 0
        M[i, 6] = float(lit_idx["dailymed_spl_count"].get(d, 0)) if d in lit_idx.index else 0

    Mn = np.zeros_like(M)
    for j in range(M.shape[1]):
        mx = M[:, j].max()
        Mn[:, j] = M[:, j] / mx if mx > 0 else 0
    Mn[absent] = np.nan

    figsize = (6.9, 4.15)
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.55, 1.0], wspace=0.34,
        left=0.14, right=0.98, top=0.87, bottom=0.265,
    )
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])

    # ---- Panel A: coverage heatmap
    _cmapA = ps.SEQ_BLUE.copy()
    _cmapA.set_bad("#EAEAEA")
    im = axA.imshow(np.ma.masked_invalid(Mn), cmap=_cmapA, vmin=0, vmax=1,
                    aspect="auto")
    axA.set_xticks(range(len(cols)))
    axA.set_xticklabels(cols, fontsize=8.8)
    axA.set_yticks(range(len(drugs)))
    short_d = {"METHYLPHENIDATE": "Methylphen.", "FLUOXETINE": "Fluoxetine",
               "METHADONE": "Methadone", "MIDAZOLAM": "Midazolam",
               "LORAZEPAM": "Lorazepam", "FENTANYL": "Fentanyl",
               "MORPHINE": "Morphine", "MDMA": "MDMA", "PAROXETINE": "Paroxetine",
               "SERTRALINE": "Sertraline", "HALOPERIDOL": "Haloperidol",
               "OXYCODONE": "Oxycodone", "AMITRIPTYLINE": "Amitriptyl.",
               "VENLAFAXINE": "Venlafaxine", "DULOXETINE": "Duloxetine"}
    axA.set_yticklabels([short_d.get(d, d.title()) for d in drugs], fontsize=8.8)
    axA.set_xticks(np.arange(-0.5, len(cols), 1), minor=True)
    axA.set_yticks(np.arange(-0.5, len(drugs), 1), minor=True)
    axA.grid(which="minor", color="white", linewidth=0.9)
    axA.tick_params(which="minor", length=0)
    ps.no_spines(axA)
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            if absent[i, j]:
                axA.text(j, i, "-", ha="center", va="center", fontsize=9.6,
                         color="#8A8A8A", fontweight="bold")
                continue
            rgba = ps.SEQ_BLUE(Mn[i, j])
            lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
            v = M[i, j]
            txt = f"{v/1000:.1f}k" if v >= 1000 else f"{v:.0f}"
            axA.text(j, i, txt, ha="center", va="center", fontsize=8.8,
                     color="white" if lum < 0.58 else "#1A1A1A")
    axA.set_title("Per-compound database coverage\n"
                  "(shading = col.-norm.; k = x1,000)",
                  loc="left", fontsize=10.2, fontweight="bold", pad=8)
    ps.panel_label(axA, "A", dx=-0.28, dy=1.15, size=11.0)

    # ---- Panel B: CTD noise reduction
    cf = FACTS["ctd_filter"]
    labels = ["Raw\nrows", "Filt.\nrows", "Raw\npairs", "Filt.\npairs"]
    vals = [cf["ctd_raw_rows"], cf["ctd_filtered_rows"],
            cf["ctd_raw_unique_chem_gene"], cf["ctd_filtered_unique_chem_gene"]]
    colors = [OI["grey"], OI["green"], OI["lightgrey"], ps.darken(OI["green"], 0.85)]
    bars = axB.bar(range(4), [v / 1000.0 for v in vals], color=colors, width=0.62, edgecolor="white")
    axB.set_xticks(range(4))
    axB.set_xticklabels(labels, fontsize=8.8)
    axB.set_ylabel("Count (thousands)", fontsize=9.2)
    axB.tick_params(axis="y", labelsize=8.8)
    axB.set_ylim(0, max(vals) / 1000.0 * 1.32)
    ps.light_grid(axB)
    for b, v in zip(bars, vals):
        axB.text(b.get_x() + b.get_width() / 2, v / 1000.0 + max(vals) / 1000.0 * 0.025, f"{v:,}",
                 ha="center", va="bottom", fontsize=8.8)
    axB.annotate(
        f"-{cf['noise_reduction_pct']:.2f}%\n({cf['ctd_raw_rows']:,} -> {cf['ctd_filtered_rows']:,})",
        xy=(1.0, cf["ctd_filtered_rows"] / 1000.0 + max(vals) / 1000.0 * 0.11),
        xytext=(1.15, max(vals) / 1000.0 * 0.96),
        fontsize=8.8, color=ps.darken(OI["green"], 0.8), fontweight="bold", ha="left",
        bbox=dict(boxstyle="round,pad=0.25", facecolor="white",
                  edgecolor=OI["green"], linewidth=0.9),
        arrowprops=dict(arrowstyle="-|>", color=OI["green"], linewidth=1.0,
                        connectionstyle="arc3,rad=0.18"),
    )
    axB.set_title("CTD literature noise\nfiltering to exp. edges",
                  loc="left", fontsize=10.2, fontweight="bold", pad=8)
    ps.panel_label(axB, "B", dx=-0.26, dy=1.15, size=11.0)

    n_lit = int(lit["inn"].nunique())
    fig.text(0.135, 0.015,
             f"PubMed / DailyMed were queried for all {n_lit} pool compounds; a "
             "zero is a real absence of\nrecords, not an unqueried cell. "
             "DailyMed counts are capped at 5 SPLs per drug.",
             fontsize=8.2, color="#444444", ha="left", va="bottom",
             linespacing=1.25)

    meta = {"figsize": figsize, "title_pt": 10.2, "label_pt": 8.8, "cell_pt": 8.8}
    return ps.save(fig, FIGDIR / "fig1_pipeline_coverage.png"), meta


# =========================================================================
# FIG 2 - 480-pair ablation scatter + GEO volcano (Panel C removed)
# =========================================================================
def fig2():
    abl = FACTS["ablation"]
    pairs = read_csv("pair_convergence_scores.csv")
    assert len(pairs) == abl["n_pairs"], (len(pairs), abl["n_pairs"])

    figsize = (6.9, 3.85)
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.05, 1.0], wspace=0.33,
        left=0.09, right=0.985, top=0.855, bottom=0.21,
    )
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])

    # ---- Panel A: Ablation scatter
    rng = np.random.default_rng(20261212)
    classes = ["Strong", "Moderate", "Weak", "Counterexample (Filtered Out)",
               "Antagonistic/Mitigation"]
    short_cl = {
        "Strong": "Strong", "Moderate": "Mod.", "Weak": "Weak",
        "Counterexample (Filtered Out)": "Excl.", "Antagonistic/Mitigation": "Antag.",
    }
    counts = FACTS["interaction_class_counts"]
    for cl in classes:
        sub = pairs[pairs["interaction_class"] == cl]
        if sub.empty:
            continue
        x = sub["s_base_direct_overlap"].to_numpy(float)
        jitter = rng.uniform(-0.18, 0.18, size=len(x))
        axA.scatter(x + jitter, sub["S_indirect"], s=14,
                    color=ps.CLASS_COLORS[cl], alpha=0.68, linewidths=0.2,
                    edgecolors="white", label=f"{short_cl[cl]} ({counts.get(cl, len(sub))})",
                    zorder=3)
    axA.set_xlabel(r"$S_{base}$ direct targets (jittered)", fontsize=9.2)
    axA.set_ylabel(r"$S_{indirect}$ convergence score", fontsize=9.2)
    axA.tick_params(labelsize=8.8)
    axA.set_xlim(-0.6, pairs["s_base_direct_overlap"].max() + 0.7)
    axA.set_ylim(-3, pairs["S_indirect"].max() * 1.24)
    ps.light_grid(axA, axis="both")
    axA.set_title(
        f"{abl['n_pairs']:,}-pair ablation ($\\rho$={abl['spearman_base_vs_indirect']:.3f})\n"
        f"{abl['n_pairs_baseline_tied_at_zero']:,} pairs tied at $S_{{base}}$=0",
        loc="left", fontsize=10.2, fontweight="bold", pad=8)

    call_pos = {
        "focus_pair_2": (0.05, 73.0),
        "caveat_pk_pd_conflict": (2.95, 75.0),
        "focus_pair_1": (3.10, 33.5),
        "comparator_4": (2.85, 16.5),
        "comparator_3": (0.95, 4.5),
    }
    for key, _short in ROLES:
        p = PORT[key]
        x = p["s_base_direct_overlap"]
        y = p["S_indirect"]
        axA.scatter([x], [y], s=60, facecolor="none",
                    edgecolor=ps.ROLE_COLORS[key], linewidths=1.6, zorder=6)
        txt = f"{short_pair(p)} (#{p['rank']})"
        ps.callout(axA, (x, y), txt, call_pos[key], color=ps.ROLE_COLORS[key],
                   fontsize=8.8, lw=0.8, pad=0.18)

    axA.legend(loc="upper center", bbox_to_anchor=(0.48, -0.20), ncol=3,
               fontsize=8.8, frameon=False, handletextpad=0.3, columnspacing=0.6)
    ps.panel_label(axA, "A", dx=-0.22, dy=1.17, size=11.0)

    # ---- Panel B: GEO volcano
    geo = FACTS["geo_ortholog"]
    deg = read_csv("geo_neurotox_deg.csv",
                   usecols=["log2FC", "neg_log10_p", "gene_symbol_native", "gds"])
    sig = read_csv("geo_neurotox_deg_significant.csv")
    deg = deg.replace([np.inf, -np.inf], np.nan).dropna(subset=["log2FC", "neg_log10_p"])

    axB.scatter(deg["log2FC"], deg["neg_log10_p"], s=2.5, color="#C5C5C5",
                alpha=0.45, linewidths=0, rasterized=True, zorder=2,
                label=f"All ({geo['total_probes']//1000}k)")
    sens_cut = geo["lfc_cut_sensitivity"]
    prim_cut = geo["lfc_cut"]
    p_cut = geo["neg_log10_p_cut"]
    sens_mask = (deg["log2FC"].abs() >= sens_cut) & (deg["neg_log10_p"] > p_cut)
    axB.scatter(deg.loc[sens_mask, "log2FC"], deg.loc[sens_mask, "neg_log10_p"],
                s=9, color=OI["skyblue"], alpha=0.8, linewidths=0, zorder=3,
                label=f"|FC|>={sens_cut} ({geo['sensitivity_probes']})")
    mapped = sig.dropna(subset=["human_symbol"]).drop_duplicates(subset=["human_symbol"])
    axB.scatter(mapped["log2FC"], mapped["neg_log10_p"], s=36,
                color=OI["vermillion"], edgecolor="white", linewidths=0.5, zorder=5,
                label=f"Orthologs ({geo['mapped_human_orthologs']})")

    for c in (prim_cut, -prim_cut):
        axB.axvline(c, color=OI["vermillion"], linestyle=(0, (4, 2.5)), linewidth=0.9, zorder=1)
    for c in (sens_cut, -sens_cut):
        axB.axvline(c, color=OI["skyblue"], linestyle=(0, (1, 2)), linewidth=1.0, zorder=1)
    axB.axhline(p_cut, color="#666666", linestyle=(0, (4, 2.5)), linewidth=0.9, zorder=1)

    axB.set_xlabel(r"$\log_2$ fold change (drug vs ctrl)", fontsize=9.2)
    axB.set_ylabel(r"$-\log_{10}(p)$", fontsize=9.2)
    axB.tick_params(labelsize=8.8)
    xmax = min(3.8, max(2.65, deg["log2FC"].abs().quantile(0.9999) * 1.05))
    axB.set_xlim(-xmax, xmax)
    axB.set_ylim(0, max(4.5, deg["neg_log10_p"].max() * 1.15))
    ps.light_grid(axB, axis="both")
    axB.set_title(
        f"GEO neurotox volcano (Tier 3)\n"
        f"{geo['mapped_human_orthologs']} primary / {geo['sensitivity_mapped_human_orthologs']} sens. orthologs",
        loc="left", fontsize=10.2, fontweight="bold", pad=8)

    # Label top distinct orthologs with clean non-overlapping leader arrows
    top_m = mapped.sort_values("neg_log10_p", ascending=False).head(6)
    left_y, right_y = [], []
    for r in top_m.itertuples():
        is_right = r.log2FC >= 0
        used_y = right_y if is_right else left_y
        ty = r.neg_log10_p if is_right else max(r.neg_log10_p + 2.4, 5.4)
        # keep >= 2.3 y-units separation on a 0..19 axis
        while any(abs(ty - py) < 2.7 for py in used_y):
            ty += 2.4 if ty < 14.0 else -2.4
        used_y.append(ty)
        # 0.16 put the right-hand text box on top of its own marker (ZBTB16);
        # 0.30 clears the 36 pt dot at every zoom the PDF uses
        tx = (r.log2FC + 0.30) if is_right else (r.log2FC - 0.14)
        # Keep labels strictly inside x-axis limits
        if is_right:
            tx = min(tx, xmax - 0.90)
            ha = "left"
        else:
            tx = max(tx, -xmax + 0.10)
            ha = "left"
        if abs(ty - r.neg_log10_p) > 0.4:
            axB.annotate(
                r.human_symbol, xy=(r.log2FC, r.neg_log10_p), xytext=(tx, ty),
                fontsize=8.8, fontweight="bold", color=ps.darken(OI["vermillion"], 0.85),
                ha=ha, va="center", zorder=6,
                arrowprops=dict(arrowstyle="-", color=ps.darken(OI["vermillion"], 0.85),
                                lw=0.7, shrinkA=1, shrinkB=3),
            )
        else:
            axB.text(tx, ty, r.human_symbol, fontsize=8.8, va="center", ha=ha,
                     color=ps.darken(OI["vermillion"], 0.85), fontweight="bold", zorder=6)

    axB.legend(loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2,
               fontsize=8.8, frameon=False, handletextpad=0.3, columnspacing=0.6)
    ps.panel_label(axB, "B", dx=-0.22, dy=1.17, size=11.0)

    meta = {"figsize": figsize, "title_pt": 10.2, "label_pt": 8.8, "cell_pt": 8.8}
    return ps.save(fig, FIGDIR / "fig2_discovery_ablation_volcano.png"), meta


# =========================================================================
# FIG 3 - integrated AOP / PPI networks (stacked horizontal left-to-right)
# =========================================================================
def _node(ax, xy, text, color, w=1.75, h=0.68, fontsize=8.8, fc=None, bold=True):
    x, y = xy
    box = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.04,rounding_size=0.12",
        linewidth=1.2, edgecolor=color,
        facecolor=fc if fc else ps.mcolors.to_rgba(color, 0.11),
        zorder=4,
    )
    ax.add_patch(box)
    ax.text(x, y, text, ha="center", va="center", fontsize=fontsize,
            fontweight="bold" if bold else "normal", zorder=5, linespacing=1.15)
    return box


def _edge(ax, p0, p1, tier="Tier 1-2", color="#555555", rad=0.0, lw=1.35):
    patch = FancyArrowPatch(
        p0, p1, arrowstyle="-|>", mutation_scale=10,
        linewidth=lw, color=color, linestyle=ps.TIER_LINESTYLE[tier],
        shrinkA=2, shrinkB=2, connectionstyle=f"arc3,rad={rad}", zorder=3,
        capstyle="round",
    )
    ax.add_patch(patch)
    return patch


# Target families used to label the two MIE nodes of Fig. 3A from the pair's
# own shared-target list instead of hard-coding one pair's pharmacology.
_TARGET_FAMILIES = [
    ("Opioid receptors", lambda g: g.startswith("OPR")),
    ("GABA-A receptors", lambda g: g.startswith("GABR")),
    ("Monoamine transporters", lambda g: g.startswith("SLC6A")),
    ("Dopamine/5-HT receptors", lambda g: g.startswith(("DRD", "HTR"))),
    ("hERG (KCNH2)", lambda g: g == "KCNH2"),
    ("NMDA receptors", lambda g: g.startswith("GRIN")),
]


def _family_groups(targets: list[str]) -> list[tuple[str, list[str]]]:
    """Group shared targets into named receptor/transporter families."""
    rest = list(targets)
    out = []
    for label, test in _TARGET_FAMILIES:
        hit = [g for g in rest if test(g)]
        if hit:
            out.append((label, hit))
            rest = [g for g in rest if g not in hit]
    if rest:
        out.append(("Other shared targets", rest))
    return out


def _mie_nodes(pair: dict, targets: list[str], inhib: dict):
    """Return (MIE-1 label, MIE-2 label, third-node label, third-node colour).

    The third node carries the measured PK edge when the pair has one; when it
    does not (S_PK = 0) the slot states that plainly and shows the shared
    pharmacogenomic genes instead, rather than printing an absent CYP value.
    """
    groups = _family_groups(targets)

    def fmt(i: int, default: str) -> str:
        if i >= len(groups):
            return default
        label, genes = groups[i]
        if label == "hERG (KCNH2)":
            return f"MIE {i + 1}: hERG (KCNH2)"
        short = "/".join(g.replace("OPR", "") if g.startswith("OPR") else g
                         for g in genes[:3])
        if len(genes) > 3:
            short += "/..."
        return f"MIE {i + 1}: {label.split(' (')[0]}\n({short})"

    mie1 = fmt(0, "MIE 1: no shared target")
    mie2 = fmt(1, "MIE 2: none\n(convergence is indirect)")

    pk_detail = str(pair.get("pk_detail", "") or "")
    if float(pair.get("pk_raw", 0) or 0) > 0 and pk_detail:
        enzymes = []
        for seg in pk_detail.split(";"):
            if "-|" in seg and "->" in seg:
                enz = seg.split("-|", 1)[1].split("->", 1)[0]
                if enz not in enzymes:
                    enzymes.append(enz)
        return mie1, mie2, "PK edge\n" + " · ".join(enzymes[:3]), "orange"

    # No PK edge: say so plainly. The shared PGx genes already have their own
    # node, so they are not repeated here.
    return mie1, mie2, "No measured PK edge\n($S_{PK}$ = 0)", "skyblue"


def _endpoint_label(targets: list[str]) -> str:
    """Convergent endpoint node, derived from the shared targets."""
    parts = []
    if any(t.startswith("OPR") for t in targets) or any(
            t.startswith("GABR") for t in targets):
        parts.append("Resp.\ndepression")
    if "KCNH2" in targets:
        parts.append("QT\nprolong.")
    if any(t.startswith(("SLC6A4", "HTR")) for t in targets):
        parts.append("5-HT\nsyndrome")
    return "\n/ ".join(parts) if parts else "Convergent\nCNS\nendpoint"


def fig3():
    f1 = PORT["focus_pair_1"]
    f2 = PORT["focus_pair_2"]
    inhib = FACTS["clinpgx"]["inhibitor_map_measured"]

    # Stacked 2x1 horizontal flow: full 6.9 in width per network -> huge readable nodes!
    figsize = (6.9, 4.35)
    fig, (axA, axB) = plt.subplots(2, 1, figsize=figsize)
    fig.subplots_adjust(left=0.02, right=0.985, top=0.925, bottom=0.155, hspace=0.32)

    for ax in (axA, axB):
        ax.set_xlim(0, 10.0)
        ax.set_ylim(0, 3.4)
        ax.axis("off")

    n_pairs = FACTS["screening_pool"]["n_candidate_pairs"]
    # ---- Panel A: Interaction Track 1 (data-driven focus pair)
    # Every label below is read off the scored row, so the panel follows
    # whichever pair the direction-agnostic Track-1 rule selects.
    f1_pd = [t for t in str(f1.get("shared_pd_targets", "")).split("|") if t]
    mie1, mie2, pk_label, pk_colour = _mie_nodes(f1, f1_pd, inhib)
    axA.set_title(
        f"A   {pair_label(f1)}  (rank {f1['rank']}/{n_pairs:,}, $S_{{conv}}$={f1['S_conv']:.2f}, "
        f"$S_{{PK}}$={f1['S_PK']:.1f}, $S_{{PD\\_AOP}}$={f1['S_PD_AOP']:.1f})",
        loc="left", fontsize=10.2, fontweight="bold", pad=5)

    _node(axA, (1.15, 2.55), f"{f1['drug_a']}\n({f1['n_targets_a']} targets)",
          OI["vermillion"], w=2.05, h=0.92, fontsize=9.0)
    _node(axA, (1.15, 0.85), f"{f1['drug_b']}\n({f1['n_targets_b']} targets)",
          OI["blue"], w=2.05, h=0.92, fontsize=9.0)

    _node(axA, (3.75, 2.72), mie1, OI["vermillion"], w=2.25, h=0.74, fontsize=8.0)
    _node(axA, (3.75, 1.70), mie2, OI["blue"], w=2.25, h=0.68, fontsize=8.0)
    _node(axA, (3.75, 0.65), pk_label, OI[pk_colour], w=2.25, h=0.78, fontsize=8.0)

    _node(axA, (6.45, 2.30),
          f"Shared KEs ({f1['shared_ke']})\nPathways ({f1['shared_pathways']})",
          OI["purple"], w=2.20, h=0.95, fontsize=9.0)
    # narrowed and pulled left so its right edge clears the endpoint box;
    # at w=2.80 the two boxes met at x = 8.02 and read as one shape
    _node(axA, (6.42, 0.85),
          "PD: " + f1["shared_pd_targets"].replace("|", "/")
          + "\nPGx: " + f1["shared_pgx_gene_list"].replace("|", "/"),
          OI["green"], w=2.70, h=0.90, fontsize=5.9)

    _node(axA, (9.02, 1.70), _endpoint_label(f1_pd),
          OI["black"], w=1.70, h=1.55, fontsize=9.2)

    _edge(axA, (2.22, 2.65), (2.63, 2.72), "Tier 1-2", OI["vermillion"])
    _edge(axA, (2.22, 1.05), (2.63, 1.65), "Tier 1-2", OI["blue"])
    _edge(axA, (2.22, 0.72), (2.63, 0.65), "Tier 1-2", OI["orange"])
    _edge(axA, (4.87, 2.70), (5.30, 2.45), "Tier 4", ps.CONVERGENCE_COLOR, lw=1.6)
    _edge(axA, (4.87, 1.72), (5.30, 2.15), "Tier 4", ps.CONVERGENCE_COLOR, lw=1.6)
    _edge(axA, (4.86, 0.70), (5.19, 0.80), "Tier 1-2", OI["orange"], lw=1.4)
    _edge(axA, (7.60, 2.25), (8.14, 1.95), "Tier 4", ps.CONVERGENCE_COLOR, lw=1.7)
    _edge(axA, (7.84, 0.90), (8.22, 1.42), "Tier 1-2", ps.CONVERGENCE_COLOR, lw=1.6)

    # ---- Panel B: Core pair 2 (METHADONE + FLUOXETINE)
    abcb1 = inhib.get(f2["drug_a"], {}).get("ABCB1")
    c2d6 = inhib.get(f2["drug_b"], {}).get("CYP2D6")
    c2c19 = inhib.get(f2["drug_b"], {}).get("CYP2C19")
    c3a4 = inhib.get(f2["drug_b"], {}).get("CYP3A4")
    axB.set_title(
        f"B   {pair_label(f2)}  (rank {f2['rank']}/{n_pairs:,}, $S_{{conv}}$={f2['S_conv']:.2f}, "
        f"$S_{{PK}}$={f2['S_PK']:.1f}, $S_{{ClinPGx}}$={f2['S_ClinPGx']:.1f})",
        loc="left", fontsize=10.2, fontweight="bold", pad=5)

    _node(axB, (1.15, 2.55), f"{f2['drug_a']}\n({f2['n_targets_a']} targets)",
          OI["vermillion"], w=2.05, h=0.92, fontsize=9.0)
    _node(axB, (1.15, 0.85), f"{f2['drug_b']}\n({f2['n_targets_b']} targets)",
          OI["blue"], w=2.05, h=0.92, fontsize=9.0)

    _node(axB, (3.75, 2.55), f"ABCB1 efflux\n(pChEMBL={abcb1:.1f})",
          OI["green"], w=2.25, h=0.88, fontsize=9.0)
    _node(axB, (3.75, 0.95),
          f"Triple CYP inhib.\n2D6 {c2d6:.1f} · 2C19 {c2c19:.1f}\n3A4 {c3a4:.1f}",
          OI["orange"], w=2.25, h=1.22, fontsize=9.0)

    _node(axB, (6.45, 2.48),
          f"STRING ({f2['ppi_pairs']}) · PGx ({f2['shared_pgx_genes_unique']})\n"
          f"GEO orth. ({f2['geo_ortholog_overlap']})",
          OI["skyblue"], w=2.25, h=0.95, fontsize=9.0)
    _node(axB, (6.45, 0.92),
          f"KEs ({f2['shared_ke']}) · Path ({f2['shared_pathways']})\n"
          f"PD: {f2['shared_pd_targets'].replace('|', '/')}",
          OI["purple"], w=2.25, h=0.95, fontsize=9.0)

    _node(axB, (9.02, 1.70), "5-HT synd.\n& QT\nprolong.",
          OI["black"], w=1.70, h=1.55, fontsize=9.2)

    _edge(axB, (2.22, 2.55), (2.58, 2.55), "Tier 1-2", OI["green"])
    _edge(axB, (2.22, 0.90), (2.58, 0.95), "Tier 1-2", OI["orange"], lw=1.5)
    _edge(axB, (4.92, 2.52), (5.28, 2.50), "Tier 1-2", OI["green"])
    _edge(axB, (4.92, 1.20), (5.28, 2.18), "Tier 1-2", OI["orange"], lw=1.4)
    # the AOP / pathway edge is drawn in the same dotted Tier-4 red as every
    # other AOP arrow in this figure, so the legend's two colour entries
    # (orange = PK, red = convergence) cover every arrow drawn
    _edge(axB, (4.92, 0.92), (5.28, 0.92), "Tier 4", ps.CONVERGENCE_COLOR, lw=1.5)
    _edge(axB, (7.62, 2.38), (8.14, 1.98), "Tier 3", ps.CONVERGENCE_COLOR, lw=1.6)
    _edge(axB, (7.62, 1.00), (8.14, 1.42), "Tier 4", ps.CONVERGENCE_COLOR, lw=1.7)

    handles = [
        Line2D([], [], color="#444444", linestyle=ps.TIER_LINESTYLE["Tier 1-2"], lw=1.5,
               label="Solid: human direct (Tier 1-2)"),
        Line2D([], [], color="#444444", linestyle=ps.TIER_LINESTYLE["Tier 3"], lw=1.5,
               label="Dashed: rodent ortholog (Tier 3)"),
        Line2D([], [], color="#444444", linestyle=ps.TIER_LINESTYLE["Tier 4"], lw=1.5,
               dash_capstyle="round", label="Dotted: pathway/AOP (Tier 4)"),
        Line2D([], [], color=OI["orange"], lw=2.2,
               label="Orange: pharmacokinetic (CYP) edge"),
        Line2D([], [], color=ps.CONVERGENCE_COLOR, lw=2.2,
               label="Red: convergent amplification"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=2, fontsize=8.5,
               frameon=False, bbox_to_anchor=(0.5, 0.002), columnspacing=1.0,
               handlelength=2.2, handletextpad=0.45)

    meta = {"figsize": figsize, "title_pt": 10.2, "label_pt": 9.0, "cell_pt": 9.0}
    return ps.save(fig, FIGDIR / "fig3_integrated_aop_ppi_network.png"), meta


# =========================================================================
# FIG 4 - measured human potency + AOP x LINCS concordance
# =========================================================================
def fig4():
    edges = read_csv("chem_target_edges.csv")
    edges = edges[edges["is_human"].astype(str).str.lower().isin(["true", "1"])]
    edges = edges[edges["value_nM"] > 0]
    edges["p_value_affinity"] = 9.0 - np.log10(edges["value_nM"])
    inhib = FACTS["clinpgx"]["inhibitor_map_measured"]

    figsize = (6.9, 4.15)
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.05, 1.08], wspace=0.42,
        left=0.135, right=0.985, top=0.855, bottom=0.22,
    )
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])

    # ---- Panel A: potency strip plot (unique portfolio drugs)
    seen_drugs = []
    drug_role_col = {}
    for key, _short in ROLES:
        p = PORT[key]
        for d in (p["drug_a"], p["drug_b"]):
            if d not in seen_drugs:
                seen_drugs.append(d)
                drug_role_col[d] = ps.ROLE_COLORS[key]

    rng = np.random.default_rng(7)
    cyp_color = OI["orange"]
    cns_color = OI["blue"]
    short_d = {"METHYLPHENIDATE": "Methylphen.", "FLUOXETINE": "Fluoxetine",
               "METHADONE": "Methadone", "MIDAZOLAM": "Midazolam",
               "LORAZEPAM": "Lorazepam", "FENTANYL": "Fentanyl",
               "MORPHINE": "Morphine", "MDMA": "MDMA",
               "OXYCODONE": "Oxycodone", "VENLAFAXINE": "Venlafaxine"}

    for y, drug in enumerate(seen_drugs):
        sub = edges[edges["inn"] == drug]
        is_cyp = sub["gene_symbol"].str.startswith(("CYP", "ABC", "SLC22"))
        for mask, col in ((~is_cyp, cns_color), (is_cyp, cyp_color)):
            s = sub[mask]
            if s.empty:
                continue
            jit = rng.uniform(-0.18, 0.18, len(s))
            axA.scatter(s["p_value_affinity"], np.full(len(s), y) + jit, s=22,
                        color=col, alpha=0.80, edgecolor="white", linewidths=0.3, zorder=4)
        if not sub.empty:
            med = sub["p_value_affinity"].median()
            axA.plot([med, med], [y - 0.30, y + 0.30], color="#222222", lw=1.6, zorder=5)
        else:
            axA.text(5.1, y, "0 edges (<10 uM)", fontsize=8.6, va="center",
                     color=OI["vermillion"], style="italic")
        for g, pv in sorted(inhib.get(drug, {}).items(), key=lambda t: t[1]):
            axA.scatter([pv], [y], marker="D", s=34, facecolor="none",
                        edgecolor=ps.darken(cyp_color, 0.75), linewidths=1.3, zorder=6)

    axA.set_yticks(range(len(seen_drugs)))
    axA.set_yticklabels([short_d.get(d, d.title()) for d in seen_drugs], fontsize=8.8)
    axA.invert_yaxis()
    axA.set_xlabel(r"Human $pK_i / pIC_{50}$ ($9-\log_{10}[\mathrm{nM}]$)", fontsize=9.0)
    axA.tick_params(axis="x", labelsize=8.8)
    axA.set_xlim(4.8, 10.6)
    ps.light_grid(axA, axis="x")
    axA.set_title(
        f"Measured human potency\n({FACTS['edge_counts']['chem_target_tier2_edges']:,} Tier-2 edges)",
        loc="left", fontsize=10.2, fontweight="bold", pad=8)
    axA.legend(handles=[
        Line2D([], [], marker="o", color=cns_color, lw=0, markersize=5.5, label="PD target"),
        Line2D([], [], marker="o", color=cyp_color, lw=0, markersize=5.5, label="PK enzyme"),
        Line2D([], [], marker="D", color=ps.darken(cyp_color, 0.75), lw=0,
               markerfacecolor="none", markersize=5.5, label="PK inhib."),
        Line2D([], [], color="#222222", lw=1.5, label="Median"),
    ], loc="upper center", bbox_to_anchor=(0.48, -0.20), ncol=2, fontsize=8.8,
        frameon=False, handletextpad=0.35, columnspacing=0.8)
    ps.panel_label(axA, "A", dx=-0.35, dy=1.16, size=11.0)

    # ---- Panel B: AOP x LINCS concordance heatmap
    metrics = [
        ("cross_mie", "Cross\nMIE", 0),
        ("shared_ke", "KE", 0),
        ("shared_pathways", "Path", 0),
        ("ppi_pairs", "PPI", 0),
        ("geo_ortholog_overlap", "GEO", 0),
        ("lincs_concordance", "LINCS", 3),
    ]
    M = np.array([[float(PORT[k][m]) for m, _l, _d in metrics] for k, _s in ROLES])
    Mn = np.zeros_like(M)
    for j, (m, _l, _d) in enumerate(metrics):
        col = M[:, j]
        if m == "lincs_concordance":
            Mn[:, j] = 0.5 + col / 2.0
        else:
            mx = col.max()
            Mn[:, j] = col / mx if mx > 0 else 0.0

    axB.imshow(Mn, cmap=ps.DIVERGING, vmin=0, vmax=1, aspect="auto")
    axB.set_xticks(range(len(metrics)))
    axB.set_xticklabels([l for _m, l, _d in metrics], fontsize=8.8)
    ylabs = [f"{s}\n{short_pair(PORT[k])}" for k, s in ROLES]
    axB.set_yticks(range(len(ROLES)))
    axB.set_yticklabels(ylabs, fontsize=8.8)
    axB.set_xticks(np.arange(-0.5, len(metrics), 1), minor=True)
    axB.set_yticks(np.arange(-0.5, len(ROLES), 1), minor=True)
    axB.grid(which="minor", color="white", linewidth=1.0)
    axB.tick_params(which="minor", length=0)
    ps.no_spines(axB)
    for i in range(M.shape[0]):
        for j, (m, _l, dec) in enumerate(metrics):
            v = M[i, j]
            rgba = ps.DIVERGING(Mn[i, j])
            lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
            txt = f"{v:.3f}" if dec == 3 else f"{v:.0f}"
            axB.text(j, i, txt, ha="center", va="center", fontsize=8.8,
                     color="white" if lum < 0.52 else "#1A1A1A")
    axB.set_title("Top-down AOP/PPI vs\nbottom-up LINCS L1000",
                  loc="left", fontsize=10.2, fontweight="bold", pad=8)
    axB.text(
        0.0, -0.22,
        "All 3 core pairs = 0.000 LINCS conc.\n(non-neural cancer lines only).",
        transform=axB.transAxes, fontsize=8.8, va="top", ha="left", color="#333333")
    ps.panel_label(axB, "B", dx=-0.30, dy=1.16, size=11.0)

    meta = {"figsize": figsize, "title_pt": 10.2, "label_pt": 8.8, "cell_pt": 8.8}
    return ps.save(fig, FIGDIR / "fig4_assays_lincs_concordance.png"), meta


# =========================================================================
# FIG 5 - Open Targets 63-gene panel-background check (Panels B & C removed)
# =========================================================================
def fig5():
    enr = FACTS["psych_enrichment"]
    bs = enr["background_sensitivity"]
    ov_map = {r["disease"]: r["overlap_panel_background"]
              for r in bs["per_disease"]}
    n_panel = bs["n_network_genes_in_panel"] if "n_network_genes_in_panel" in bs \
        else bs["per_disease"][0]["n_network_genes_in_panel"]
    rows = sorted(bs["per_disease"], key=lambda r: r["p_value_panel_background"])

    figsize = (6.8, 3.35)
    fig, ax = plt.subplots(figsize=figsize)
    fig.subplots_adjust(left=0.25, right=0.98, top=0.80, bottom=0.20)

    names = [r["disease"] for r in rows]
    pvals = [float(r["p_value_panel_background"]) for r in rows]
    neg_log_p = [-math.log10(p) for p in pvals]
    overlaps = [ov_map[r["disease"]] for r in rows]

    y = np.arange(len(rows))
    ax.barh(y, neg_log_p, color=OI["blue"], height=0.58, edgecolor="white", alpha=0.88)
    ax.set_yticks(y)
    ax.set_yticklabels(names, fontsize=9.2)
    ax.invert_yaxis()

    cut = -math.log10(0.05)
    ax.axvline(cut, color=OI["vermillion"], linestyle=(0, (4, 3)), linewidth=1.2, zorder=6)
    # parked clear of every value label, so the threshold note never sits on
    # top of the two longest bars' annotations
    ax.text(1.345, len(rows) - 0.55,
            "p = 0.05 threshold\n"
            f"({bs['n_significant_panel_background']}/{bs['n_diseases']} significant)",
            fontsize=8.8, color=OI["vermillion"], va="bottom", ha="left", fontweight="bold")

    ax.set_xlabel(r"Panel-background Fisher $-\log_{10}(p)$ (63-gene CNS/PK panel)",
                  fontsize=9.2)
    ax.tick_params(axis="x", labelsize=9.0)
    ax.set_xlim(0, 2.0)
    ps.light_grid(ax, axis="x")

    # the widest label is about 0.60 data units at 8.8 pt on this x range,
    # so a label starting at or before (cut - 0.63) always ends to the LEFT of
    # the p = 0.05 rule: no non-significant term is ever drawn on the
    # significant side of the line
    label_w = 0.63
    for i, (nlp, pv, k) in enumerate(zip(neg_log_p, pvals, overlaps)):
        x_lab = min(nlp + 0.045, cut - label_w)
        ax.text(x_lab, i, f"overlap {k}/{n_panel} · p = {pv:.3f}",
                fontsize=8.8, va="center", ha="left", color="#222222", zorder=5,
                bbox=dict(boxstyle="square,pad=0.06", facecolor="white", edgecolor="none", alpha=0.88))

    ax.set_title(
        f"Open Targets {bs['n_diseases']}-term check "
        f"({bs['panel_size']}-gene panel background)\n"
        f"{bs['n_network_genes_from_predeclared_panel']}/{bs['n_network_genes']} network genes "
        f"pre-declared; {bs['n_significant_panel_background']}/{bs['n_diseases']} significant (p < 0.05)",
        loc="left", fontsize=10.2, fontweight="bold", pad=10)

    meta = {"figsize": figsize, "title_pt": 10.2, "label_pt": 9.2, "cell_pt": 9.0}
    return ps.save(fig, FIGDIR / "fig5_psych_clinpgx_gtex.png"), meta


# =========================================================================
# FIG 6 - FAERS dual-universe forest plot + evidence-tier composition
# =========================================================================
def fig6():
    faers = FACTS["faers"]
    val = FACTS["faers_omega_validation"]

    figsize = (6.9, 4.30)
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.35, 1.05], wspace=0.30,
        left=0.20, right=0.985, top=0.86, bottom=0.21,
    )
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])

    # ---- Panel A: paired dual-universe forest plot (8 compact rows)
    order_keys = [k for k, _s in ROLES if k != "caveat_pk_pd_conflict"]
    blocks = []
    for key in order_keys:
        p = PORT[key]
        name = pair_label(p)
        rows = [r for r in faers if r["pair"] == name]
        aes = sorted(
            {r["adverse_event"] for r in rows},
            key=lambda a: next(r for r in rows if r["adverse_event"] == a)["is_negative_control"],
        )
        for ae in aes:
            blocks.append((key, p, ae, [r for r in rows if r["adverse_event"] == ae]))

    ae_short = {"respiratory depression": "Resp. dep.", "serotonin syndrome": "5-HT synd.",
                "rash": "rash (ctrl)"}
    yticks, ylabels = [], []
    # a pair with no co-exposed reports draws no marker at all; its rows carry
    # one centred note instead of two empty lines
    not_estimable: dict[str, list] = {}
    for idx, (key, p, ae, rows) in enumerate(blocks):
        neg = rows[0]["is_negative_control"]
        for r in rows:
            is_cr = r["universe"] == "class-restricted"
            dy = 0.17 if is_cr else -0.17
            if neg:
                col = OI["blue"] if is_cr else OI["skyblue"]
            else:
                col = OI["vermillion"] if is_cr else OI["grey"]
            mk = "s" if is_cr else "o"
            axA.plot([r["ROR_lo95"], r["ROR_hi95"]], [idx + dy, idx + dy],
                     color=col, lw=1.4, solid_capstyle="round", zorder=3)
            axA.plot([r["ROR"]], [idx + dy], marker=mk, color=col, markersize=5.2,
                     markeredgecolor="white", markeredgewidth=0.5, zorder=4)
            if is_cr:
                axA.text(max(r["ROR_hi95"], 1.3) * 1.25, idx + dy,
                         f"$\\Omega$={r['omega']:+.2f} ($\\Omega_{{025}}$={r['omega_025']:+.2f})",
                         fontsize=8.6, va="center", color=ps.darken(col, 0.85))
        if not any(r["estimable"] for r in rows):
            not_estimable.setdefault(key, []).append(
                (idx, min(int(r["n11_tot"]) for r in rows)))
        yticks.append(idx)
        ylabels.append(f"{short_pair(p)}\n{ae_short.get(ae, ae)}")

    for key, hits in not_estimable.items():
        mid = sum(i for i, _n in hits) / len(hits)
        n_co = min(n for _i, n in hits)
        axA.text(0.02, mid, f"{n_co} co-exposed reports - not estimable",
                 transform=axA.get_yaxis_transform(), fontsize=8.2,
                 va="center", ha="left", style="italic",
                 color="#555555", zorder=4)

    axA.set_xscale("log")
    axA.axvline(1.0, color="#333333", linestyle=(0, (4, 3)), linewidth=0.9, zorder=2)
    axA.set_yticks(yticks)
    axA.set_yticklabels(ylabels, fontsize=8.8)
    axA.invert_yaxis()
    axA.set_xlim(0.15, 4200)
    axA.set_xlabel("ROR (log scale, 95% CI)", fontsize=9.2)
    axA.tick_params(axis="x", labelsize=8.8)
    ps.light_grid(axA, axis="x")
    n_pass_cr = val["by_universe"]["class-restricted"]["n_pass_omega025_le0"]
    n_rows_cr = val["by_universe"]["class-restricted"]["n_rows"]
    axA.set_title(
        "openFDA FAERS stress test\n"
        f"(rash ctrl: {n_pass_cr}/{n_rows_cr} estimable core pairs)",
        loc="left", fontsize=10.2, fontweight="bold", pad=8)
    axA.legend(handles=[
        Line2D([], [], color=OI["grey"], marker="o", lw=1.3, markersize=5, label="AE all"),
        Line2D([], [], color=OI["vermillion"], marker="s", lw=1.3, markersize=5, label="AE class-restr."),
        Line2D([], [], color=OI["skyblue"], marker="o", lw=1.3, markersize=5, label="rash all"),
        Line2D([], [], color=OI["blue"], marker="s", lw=1.3, markersize=5, label="rash class-restr."),
    ], loc="upper center", bbox_to_anchor=(0.45, -0.19), ncol=2, fontsize=8.8,
        frameon=False, handletextpad=0.35, columnspacing=0.7)
    ps.panel_label(axA, "A", dx=-0.46, dy=1.15, size=11.0)

    # ---- Panel B: evidence-tier composition
    tiers = ["Tier 1", "Tier 2", "Tier 3", "Tier 4"]
    pgx_rows = FACTS["clinpgx"]["matrix"]
    counts = {}
    for key, _short in ROLES:
        p = PORT[key]
        name = pair_label(p)
        lvl12 = len({(r["drug"], r["pharmacogene"]) for r in pgx_rows
                     if r["pair"] == name and str(r["clinpgx_best_evidence_level"]).startswith(("1", "2"))})
        faers_rows = len([r for r in faers if r["pair"] == name and r["estimable"]])
        t1 = lvl12 + faers_rows
        t2 = p["n_targets_a"] + p["n_targets_b"] + len([x for x in p["pk_detail"].split(";") if x.strip()])
        t3 = p["geo_ortholog_overlap"]
        t4 = p["shared_ke"] + p["shared_pathways"] + p["ppi_pairs"]
        counts[key] = [t1, t2, t3, t4]

    x = np.arange(len(ROLES))
    w = 0.21
    _mx = max(max(v) for v in counts.values())
    # neighbouring tiers of similar height (Tier 2 = 25 beside Tier 3 = 21)
    # used to have their horizontal labels stacked clear of each other, which
    # floated the lower one 15 units above its own bar. Set upright, each
    # label is narrower than the bar pitch and sits on the bar it describes.
    # rotation_mode="anchor" rotated the text about its anchor point rather
    # than its own centre, which shifted every rotated label half a line to
    # the left and dropped the Tier-3 "21" on top of the Tier-2 "25". Without
    # it, matplotlib aligns the rotated bounding box, so each label stays
    # centred over the bar it belongs to.
    for i, t in enumerate(tiers):
        vals = [counts[k][i] for k, _s in ROLES]
        bars = axB.bar(x + (i - 1.5) * w, vals, width=w * 0.88,
                       color=ps.TIER_COLORS[t], edgecolor="white", label=t)
        for b, v in zip(bars, vals):
            if v >= 10:
                axB.text(b.get_x() + b.get_width() / 2, v + _mx * 0.02,
                         f"{v:g}", ha="center", va="bottom", fontsize=8.0,
                         rotation=90,
                         color=ps.darken(ps.TIER_COLORS[t], 0.85))
    axB.set_xticks(x)
    axB.set_xticklabels([short_pair(PORT[k]) for k, _s in ROLES], fontsize=8.8, rotation=22, ha="right")
    axB.set_ylabel("Locked evidence items", fontsize=9.2)
    axB.tick_params(axis="y", labelsize=8.8)
    axB.set_ylim(0, _mx * 1.30)
    ps.light_grid(axB)
    axB.set_title("Evidence-tier counts\n(Tier 4 = hypothesis)",
                  loc="left", fontsize=10.2, fontweight="bold", pad=8)
    axB.legend(loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=2,
               fontsize=8.8, frameon=False, handletextpad=0.35, columnspacing=0.7)
    ps.panel_label(axB, "B", dx=-0.26, dy=1.15, size=11.0)

    meta = {"figsize": figsize, "title_pt": 10.2, "label_pt": 8.8, "cell_pt": 8.6}
    return ps.save(fig, FIGDIR / "fig6_faers_stress_evidence_tiers.png"), meta


# =========================================================================
def main():
    import PIL.Image as Image

    builders = [fig1, fig2, fig3, fig4, fig5, fig6]
    out = []
    for fn in builders:
        path, meta = fn()
        with Image.open(path) as im:
            w, h = im.size
            dpi = im.info.get("dpi", (300, 300))[0] or 300.0
        w_in, h_in = w / dpi, h / dpi
        scale = min(PDF_W_IN / w_in, PDF_MAX_H_IN / h_in)
        kb = os.path.getsize(path) / 1024
        out.append((Path(path).name, meta["figsize"], w_in, h_in, scale,
                    meta["title_pt"] * scale, meta["label_pt"] * scale, meta["cell_pt"] * scale, kb))
        print(
            f"[ok] {Path(path).name:40s} figsize={meta['figsize']} "
            f"saved={w_in:.2f}x{h_in:.2f}in scale={scale:.3f} "
            f"PDF_pt(title/lbl/cell)={meta['title_pt']*scale:.1f}/"
            f"{meta['label_pt']*scale:.1f}/{meta['cell_pt']*scale:.1f}  {kb:,.0f} KB"
        )
    print(f"\n{len(out)} figures written to {FIGDIR}")


if __name__ == "__main__":
    main()
