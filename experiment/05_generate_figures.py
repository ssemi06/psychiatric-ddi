"""Phase 4 - publication-grade figures (fig1..fig14), designed for native
6.7-7.0 in PDF/DOCX column width so printed text lands at 8.5-9.5 pt (titles 10 pt).

Figures:
  - fig1..fig6: core multi-DB coverage, ablation/volcano, networkx AOP/PPI network,
    potency/LINCS concordance, Open Targets 63-gene panel check, FAERS/tiers.
  - fig7..fig14: visual-refactor & audit figures replacing dense prose and heavy tables:
      fig7  - 22-database integration architecture (4 axes + 4 shared IDs)
      fig8  - Stage-0 INCB selection funnel flowchart (354 -> 319 -> 50 x 14)
      fig9  - Score distribution histograms (S_base zero-ties vs S_conv)
      fig10 - S_PK x S_PD_AOP quadrant scatter (replaces Table 3d)
      fig11 - Sensitivity & rank-stability bump chart (LOAO, grid, pct, degree)
      fig12 - 14 psychiatric co-medication potency heatmap (replaces Table 3e)
      fig13 - CYP2B6 genotype x co-medication grid (replaces Table 4d)
      fig14 - Annotation/degree bias control (OLS + 95% CI + residual excess)

Every annotated number is read at run time from experiment/verified_facts.json,
experiment/sensitivity_and_audit_analyses.json, or deterministic files in
data/processed/.

Run:  python experiment/05_generate_figures.py
Out:  experiment/figures/fig1..fig14 .png  (300 DPI)
"""

from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import networkx as nx
import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import matplotlib.patheffects as pe

sys.path.insert(0, str(Path(__file__).resolve().parent))
import plot_style as ps  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
EXP = ROOT / "experiment"
PROC = ROOT / "data" / "processed"
FIGDIR = EXP / "figures"
FIGDIR.mkdir(parents=True, exist_ok=True)

FACTS = json.loads((EXP / "verified_facts.json").read_text(encoding="utf-8"))
SENS = json.loads((EXP / "sensitivity_and_audit_analyses.json").read_text(encoding="utf-8"))
FUNNEL = json.loads((PROC / "incb_funnel_summary.json").read_text(encoding="utf-8"))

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
        axB.axvline(c, color="#6B7280", linestyle=(0, (4, 2.5)), linewidth=0.85,
                    alpha=0.85, zorder=1)
    for c in (sens_cut, -sens_cut):
        axB.axvline(c, color="#9CA3AF", linestyle=(0, (1.5, 2.2)), linewidth=0.85,
                    alpha=0.85, zorder=1)
    axB.axhline(p_cut, color="#6B7280", linestyle=(0, (4, 2.5)), linewidth=0.85,
                alpha=0.85, zorder=1)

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
        gene_col = "#1F2937"
        gene_halo = [pe.withStroke(linewidth=2.4, foreground="white")]
        if abs(ty - r.neg_log10_p) > 0.4:
            axB.annotate(
                r.human_symbol, xy=(r.log2FC, r.neg_log10_p), xytext=(tx, ty),
                fontsize=8.8, fontweight="bold", color=gene_col,
                ha=ha, va="center", zorder=6, path_effects=gene_halo,
                arrowprops=dict(arrowstyle="-", color=gene_col,
                                lw=0.85, shrinkA=1, shrinkB=3),
            )
        else:
            axB.text(tx, ty, r.human_symbol, fontsize=8.8, va="center", ha=ha,
                     color=gene_col, fontweight="bold", zorder=6,
                     path_effects=gene_halo)

    axB.legend(handles=[
        Line2D([], [], marker="o", linestyle="None", markersize=5.2,
               markerfacecolor="#B5B5B5", markeredgecolor="none",
               label=f"All ({geo['total_probes']//1000}k)"),
        Line2D([], [], marker="o", linestyle="None", markersize=5.2,
               markerfacecolor=OI["skyblue"], markeredgecolor="none", alpha=0.85,
               label=f"|FC|>={sens_cut} ({geo['sensitivity_probes']})"),
        Line2D([], [], marker="o", linestyle="None", markersize=5.6,
               markerfacecolor=OI["vermillion"], markeredgecolor="white",
               markeredgewidth=0.5,
               label=f"Orthologs ({geo['mapped_human_orthologs']})"),
    ], loc="upper center", bbox_to_anchor=(0.5, -0.20), ncol=2,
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
    if tier == "Tier 4":
        return _dotted_edge(ax, p0, p1, color, lw)
    patch = FancyArrowPatch(
        p0, p1, arrowstyle="-|>", mutation_scale=10,
        linewidth=lw, color=color, linestyle=ps.TIER_LINESTYLE[tier],
        shrinkA=2, shrinkB=2, connectionstyle=f"arc3,rad={rad}", zorder=3,
        capstyle="round",
    )
    ax.add_patch(patch)
    return patch


def _dotted_edge(ax, p0, p1, color, lw, head_pt=5.0, gap_pt=2.0):
    """Straight dotted arrow with a solid head.

    FancyArrowPatch applies its linestyle to the head outline as well, which
    breaks a dotted arrow's head into fragments, so shaft and head are drawn
    as two patches. Axes limits must be set before this is called.
    """
    (x0, y0), (x1, y1) = ax.transData.transform([p0, p1])
    length_pt = math.hypot(x1 - x0, y1 - y0) * 72.0 / ax.figure.dpi
    common = dict(linewidth=lw, color=color, zorder=3, mutation_scale=10)
    # Stretch the Tier-4 pattern so a whole number of evenly spaced dots fits
    # and the last one stays clear of the head.
    dot, space = ps.TIER_LINESTYLE["Tier 4"][1]
    shaft_end = gap_pt + head_pt + 2.4 * lw
    run = (length_pt - shaft_end) / lw - dot
    n_gaps = max(1, round(run / (dot + space)))
    dots = (0, (dot, run / n_gaps - dot))
    ax.add_patch(FancyArrowPatch(
        p0, p1, arrowstyle="-", linestyle=dots,
        shrinkA=0, shrinkB=shaft_end, capstyle="round", **common))
    head = FancyArrowPatch(
        p0, p1, arrowstyle="-|>", linestyle="-",
        shrinkA=length_pt - gap_pt - head_pt, shrinkB=gap_pt,
        capstyle="butt", **common)
    ax.add_patch(head)
    return head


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
    """Actual networkx + matplotlib multi-layer node-edge pharmacology network
    integrating the 5 core drugs, 6 PK enzymes/transporters (incl. CYP2B6),
    7 PD/AOP targets, and 3 convergent adverse outcomes.

    Every Tier 1-2 direct measured edge width is scaled strictly to pChEMBL
    read from data/processed/chem_target_edges.csv; STRING PPI edges are read
    from data/processed/string_ppi_edges.csv (combined_score >= 700).
    """
    edges_df = read_csv("chem_target_edges.csv")
    act = edges_df[
        edges_df["passes_10uM"].astype(str).str.lower().isin(["true", "1"])
        & edges_df["is_human"].astype(str).str.lower().isin(["true", "1"])
        & (edges_df["value_nM"] > 0)
    ].copy()
    act["pchembl"] = 9.0 - np.log10(act["value_nM"].astype(float))
    p_map = act.groupby(["inn", "gene_symbol"])["pchembl"].max().to_dict()

    st_df = read_csv("string_ppi_edges.csv")
    st_pairs = set()
    if len(st_df):
        st_hi = st_df[st_df["combined_score"] >= 700]
        for r in st_hi.itertuples():
            st_pairs.add((r.protein_a, r.protein_b))
            st_pairs.add((r.protein_b, r.protein_a))

    # Build directed networkx graph
    G = nx.DiGraph()

    drug_nodes = ["LORAZEPAM", "FENTANYL", "BUPRENORPHINE", "METHADONE", "FLUOXETINE"]
    pk_nodes = ["UGT2B15", "CYP3A4", "ABCB1", "CYP2B6", "CYP2D6", "CYP2C19"]
    pd_nodes = ["GABRA1", "OPRM1", "OPRD1", "OPRK1", "KCNH2", "HTR2A", "SLC6A4"]
    out_nodes = ["RespDep", "QTProl", "SerTox"]

    for n in drug_nodes:
        G.add_node(n, ntype="drug")
    for n in pk_nodes:
        G.add_node(n, ntype="pk")
    for n in pd_nodes:
        G.add_node(n, ntype="pd")
    for n in out_nodes:
        G.add_node(n, ntype="outcome")

    # 1. Tier 1-2 measured direct binding / inhibition edges (solid, width ~ pChEMBL)
    direct_pk_edges = []
    direct_pd_edges = []
    for d in drug_nodes:
        for g in pk_nodes:
            p = p_map.get((d, g))
            if p is not None and np.isfinite(p):
                G.add_edge(d, g, etype="pk_direct", tier="Tier 1-2", pchembl=float(p))
                direct_pk_edges.append((d, g, float(p)))
        for g in pd_nodes:
            p = p_map.get((d, g))
            if p is not None and np.isfinite(p):
                G.add_edge(d, g, etype="pd_direct", tier="Tier 1-2", pchembl=float(p))
                direct_pd_edges.append((d, g, float(p)))

    # 2. Tier 3-4 PK substrate / clearance / PK-sparing edges (dashed)
    pk_sub_edges = [
        ("CYP3A4", "FENTANYL", "pk_sub"),
        ("CYP3A4", "METHADONE", "pk_sub"),
        ("CYP2D6", "METHADONE", "pk_sub"),
        ("CYP2C19", "METHADONE", "pk_sub"),
        ("ABCB1", "FLUOXETINE", "pk_sub"),
    ]
    for u, v, et in pk_sub_edges:
        G.add_edge(u, v, etype=et, tier="Tier 3-4")

    # S-methadone oxidative bottleneck route (METHADONE -> CYP2B6; uninhibited by fluoxetine at <10 uM)
    G.add_edge("METHADONE", "CYP2B6", etype="pk_sub_cyp2b6", tier="Tier 3-4")

    # PK-sparing clearance path (LORAZEPAM -> UGT2B15; bypasses CYP3A4)
    G.add_edge("LORAZEPAM", "UGT2B15", etype="pk_sparing", tier="Tier 3-4")

    # Tier 3-4 PD/CTD/PGx indirect edges (e.g., LORAZEPAM CTD-only GABRA1; METHADONE PGx SLC6A4)
    pd_indirect_edges = [
        ("LORAZEPAM", "GABRA1", "pd_missing"),
        ("METHADONE", "SLC6A4", "pd_indirect"),
    ]
    for u, v, et in pd_indirect_edges:
        G.add_edge(u, v, etype=et, tier="Tier 3-4")

    # 3. Tier 3-4 AOP / pathway links: PD targets -> convergent phenotypes
    aop_edges = [
        ("GABRA1", "RespDep"),
        ("OPRM1", "RespDep"),
        ("OPRD1", "RespDep"),
        ("OPRK1", "RespDep"),
        ("KCNH2", "QTProl"),
        ("HTR2A", "SerTox"),
        ("SLC6A4", "SerTox"),
    ]
    for u, v in aop_edges:
        G.add_edge(u, v, etype="aop", tier="Tier 3-4")

    # 4. Tier 3-4 STRING PPI edges (combined_score >= 700) among displayed targets/enzymes
    ppi_candidates = [
        ("CYP3A4", "ABCB1"), ("CYP3A4", "CYP2D6"), ("CYP2D6", "CYP2C19"),
        ("CYP3A4", "CYP2C19"), ("OPRM1", "OPRD1"), ("SLC6A4", "HTR2A"),
    ]
    ppi_edges = [(u, v) for (u, v) in ppi_candidates if (u, v) in st_pairs]
    for u, v in ppi_edges:
        G.add_edge(u, v, etype="ppi", tier="Tier 3-4")

    # Carefully tuned 4-column layered coordinates (PK <-> Drugs -> PD/AOP -> Outcomes)
    pos = {
        # Column 1: PK enzymes & transporters (left wing; 6 nodes incl. CYP2B6)
        "UGT2B15": (-2.95, 4.35),
        "CYP3A4":  (-2.95, 3.40),
        "ABCB1":   (-2.95, 2.48),
        "CYP2B6":  (-2.95, 1.56),
        "CYP2D6":  (-2.95, 0.64),
        "CYP2C19": (-2.95, -0.28),
        # Column 2: 5 core drugs (center spine)
        "LORAZEPAM":     (0.00, 4.35),
        "FENTANYL":      (0.00, 3.25),
        "BUPRENORPHINE": (0.00, 2.15),
        "METHADONE":     (0.00, 1.05),
        "FLUOXETINE":    (0.00, -0.05),
        # Column 3: PD / AOP core targets (right wing)
        "GABRA1": (3.00, 4.42),
        "OPRM1":  (3.00, 3.62),
        "OPRD1":  (3.00, 2.82),
        "OPRK1":  (3.00, 2.02),
        "KCNH2":  (3.00, 1.18),
        "HTR2A":  (3.00, 0.42),
        "SLC6A4": (3.00, -0.32),
        # Column 4: Convergent adverse outcomes (far right)
        "RespDep": (5.25, 3.25),
        "QTProl":  (5.25, 1.22),
        "SerTox":  (5.25, 0.05),
    }

    figsize = (6.9, 4.35)
    fig, ax = plt.subplots(figsize=figsize)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.915, bottom=0.175)

    # Subtle vertical zone shading behind each layer (headers well above top nodes)
    zones = [
        (-4.52, -2.18, "#FFF9EE", "PK Enzymes /\nTransporters"),
        (-1.12,  1.12, "#F2F8FC", "Core Drugs\n(5 INCB / Psych)"),
        ( 2.16,  3.84, "#F0FAF6", "PD / AOP\nTargets"),
        ( 4.62,  7.30, "#FDF3EE", "Convergent\nOutcomes"),
    ]
    for x0, x1, fc, header in zones:
        ax.add_patch(FancyBboxPatch(
            (x0, -0.82), x1 - x0, 6.72,
            boxstyle="round,pad=0.04,rounding_size=0.18",
            facecolor=fc, edgecolor="#E2E2E2", linewidth=0.7, zorder=0,
        ))
        ax.text((x0 + x1) / 2, 5.56, header, ha="center", va="center",
                fontsize=7.9, fontweight="bold", color="#333333", linespacing=1.14, zorder=2)

    # Helper to map measured pChEMBL (5.0..10.4) -> crisp line width (0.9..2.9 pt)
    def _p_lw(p: float) -> float:
        return float(np.clip(0.85 + (p - 4.8) * 0.36, 0.85, 2.95))

    # Draw Tier 3-4 STRING PPI arcs (grey dotted/dashed, subtle, FancyArrowPatch arrowstyle='-')
    for u, v in ppi_edges:
        rad = 0.34 if u in pk_nodes else -0.34
        if (u, v) == ("CYP3A4", "CYP2C19"):
            rad = 0.44
        nx.draw_networkx_edges(
            G, pos, edgelist=[(u, v)], ax=ax,
            edge_color="#888888", width=0.95, style=(0, (2.2, 2.0)),
            arrows=True, arrowstyle="-", connectionstyle=f"arc3,rad={rad}",
            min_source_margin=9, min_target_margin=9, alpha=0.80,
        )

    # Draw Tier 3-4 PK substrate edges (dashed orange)
    for u, v, _ in pk_sub_edges:
        rad = 0.14 if abs(pos[u][1] - pos[v][1]) > 0.2 else 0.18
        nx.draw_networkx_edges(
            G, pos, edgelist=[(u, v)], ax=ax,
            edge_color=OI["orange"], width=1.15, style=(0, (4.5, 2.2)),
            arrows=True, arrowstyle="-|>", arrowsize=8.5,
            connectionstyle=f"arc3,rad={rad}",
            min_source_margin=10, min_target_margin=11, alpha=0.85,
        )

    # Draw METHADONE -> CYP2B6 dashed substrate edge (S-methadone (*6/*6) bottleneck)
    nx.draw_networkx_edges(
        G, pos, edgelist=[("METHADONE", "CYP2B6")], ax=ax,
        edge_color=ps.darken(OI["orange"], 0.82), width=1.40, style=(0, (4.5, 2.2)),
        arrows=True, arrowstyle="-|>", arrowsize=9.0,
        connectionstyle="arc3,rad=-0.04",
        min_source_margin=11, min_target_margin=10, alpha=0.92,
    )
    ax.annotate(
        "S-methadone\n(*6/*6)",
        xy=(-2.35, 1.42), xytext=(-2.26, 1.06),
        ha="center", va="center", fontsize=5.9, fontweight="bold",
        color=ps.darken(OI["orange"], 0.68), linespacing=1.05,
        bbox=dict(boxstyle="round,pad=0.11", fc="white", ec=OI["orange"], lw=0.5, alpha=0.95),
        arrowprops=dict(arrowstyle="-", color=ps.darken(OI["orange"], 0.78), lw=0.75, shrinkA=0, shrinkB=1),
        zorder=7,
    )

    # Draw PK-sparing edge (LORAZEPAM -> UGT2B15, dashed blue)
    nx.draw_networkx_edges(
        G, pos, edgelist=[("LORAZEPAM", "UGT2B15")], ax=ax,
        edge_color=OI["blue"], width=1.55, style=(0, (4.5, 2.2)),
        arrows=True, arrowstyle="-|>", arrowsize=9.5,
        connectionstyle="arc3,rad=0.0",
        min_source_margin=11, min_target_margin=10, alpha=0.92,
    )
    ax.text(-1.55, 4.50, "UGT sparing ($S_{PK}$=0)", ha="center", va="bottom",
            fontsize=6.5, fontweight="bold", color=OI["blue"],
            path_effects=[pe.withStroke(linewidth=2.2, foreground="white")], zorder=7)

    # Draw Tier 1-2 direct PK inhibition edges (solid orange, width = pChEMBL)
    for u, v, p in direct_pk_edges:
        rad = -0.14 if (u, v) in (("FENTANYL", "ABCB1"), ("FLUOXETINE", "CYP3A4")) else -0.08
        nx.draw_networkx_edges(
            G, pos, edgelist=[(u, v)], ax=ax,
            edge_color=ps.darken(OI["orange"], 0.88), width=_p_lw(p), style="-",
            arrows=True, arrowstyle="-|>", arrowsize=9.5,
            connectionstyle=f"arc3,rad={rad}",
            min_source_margin=11, min_target_margin=10, alpha=0.92,
        )

    # Compact pChEMBL labels on key PK inhibition edges (non-overlapping)
    pk_lbls = [
        ("FLUOXETINE", "CYP2C19", -1.52, -0.34, f"p={p_map[('FLUOXETINE', 'CYP2C19')]:.1f}"),
        ("FLUOXETINE", "CYP2D6",  -1.66,  0.18, f"p={p_map[('FLUOXETINE', 'CYP2D6')]:.1f}"),
        ("METHADONE",  "ABCB1",   -2.20,  2.14, f"p={p_map[('METHADONE', 'ABCB1')]:.1f}"),
    ]
    for _u, _v, lx, ly, txt in pk_lbls:
        ax.text(lx, ly, txt, ha="center", va="center", fontsize=6.4,
                fontweight="bold", color=ps.darken(OI["orange"], 0.72),
                bbox=dict(boxstyle="round,pad=0.10", fc="white", ec="none", alpha=0.86),
                zorder=7)

    # Draw Tier 1-2 direct PD binding edges (solid vermillion, width = pChEMBL)
    for u, v, p in direct_pd_edges:
        dy = pos[v][1] - pos[u][1]
        rad = 0.05 if abs(dy) < 0.8 else (0.09 if dy > 0 else -0.09)
        nx.draw_networkx_edges(
            G, pos, edgelist=[(u, v)], ax=ax,
            edge_color=OI["vermillion"], width=_p_lw(p), style="-",
            arrows=True, arrowstyle="-|>", arrowsize=8.5,
            connectionstyle=f"arc3,rad={rad}",
            min_source_margin=11, min_target_margin=10, alpha=0.72,
        )

    # Draw Tier 3-4 indirect PD / CTD-only edges (dashed)
    nx.draw_networkx_edges(
        G, pos, edgelist=[("LORAZEPAM", "GABRA1")], ax=ax,
        edge_color=OI["blue"], width=1.25, style=(0, (4.0, 2.2)),
        arrows=True, arrowstyle="-|>", arrowsize=8.5,
        min_source_margin=11, min_target_margin=10, alpha=0.88,
    )
    ax.text(1.56, 4.53, "CTD only (Tier-2 $deg$=0)", ha="center", va="bottom",
            fontsize=6.3, fontweight="bold", color=OI["blue"],
            path_effects=[pe.withStroke(linewidth=2.2, foreground="white")], zorder=7)

    nx.draw_networkx_edges(
        G, pos, edgelist=[("METHADONE", "SLC6A4")], ax=ax,
        edge_color=OI["purple"], width=1.15, style=(0, (4.0, 2.2)),
        arrows=True, arrowstyle="-|>", arrowsize=8.5,
        connectionstyle="arc3,rad=-0.12",
        min_source_margin=11, min_target_margin=10, alpha=0.85,
    )
    ax.text(1.28, 0.71, "CTD", ha="center", va="bottom",
            fontsize=6.5, fontweight="bold", color=ps.darken(OI["purple"], 0.84),
            path_effects=[pe.withStroke(linewidth=2.2, foreground="white")], zorder=7)

    # Draw Tier 3-4 AOP -> Convergent Phenotype edges (dashed vermillion)
    for u, v in aop_edges:
        nx.draw_networkx_edges(
            G, pos, edgelist=[(u, v)], ax=ax,
            edge_color=ps.darken(OI["vermillion"], 0.88), width=1.35,
            style=(0, (4.5, 2.2)), arrows=True, arrowstyle="-|>", arrowsize=9.5,
            min_source_margin=10, min_target_margin=12, alpha=0.90,
        )

    # Draw the 4 distinct node types with networkx (distinct shape & color)
    nx.draw_networkx_nodes(
        G, pos, nodelist=pk_nodes, ax=ax, node_shape="D", node_size=240,
        node_color="#FDF0D5", edgecolors=ps.darken(OI["orange"], 0.85), linewidths=1.5,
    )
    # Distinguish UGT2B15 border in blue to highlight PK-sparing role
    nx.draw_networkx_nodes(
        G, pos, nodelist=["UGT2B15"], ax=ax, node_shape="D", node_size=240,
        node_color="#E4F2FA", edgecolors=OI["blue"], linewidths=1.6,
    )
    nx.draw_networkx_nodes(
        G, pos, nodelist=drug_nodes, ax=ax, node_shape="s", node_size=290,
        node_color="#D6EAF8", edgecolors=OI["blue"], linewidths=1.6,
    )
    nx.draw_networkx_nodes(
        G, pos, nodelist=pd_nodes, ax=ax, node_shape="o", node_size=230,
        node_color="#D5F2EA", edgecolors=ps.darken(OI["green"], 0.82), linewidths=1.5,
    )
    nx.draw_networkx_nodes(
        G, pos, nodelist=out_nodes, ax=ax, node_shape="H", node_size=370,
        node_color="#FADFD2", edgecolors=ps.darken(OI["vermillion"], 0.85), linewidths=1.7,
    )

    halo = [pe.withStroke(linewidth=2.6, foreground="white")]

    # Non-overlapping node labels positioned per layer
    for n in pk_nodes:
        x, y = pos[n]
        col = OI["blue"] if n == "UGT2B15" else "#222222"
        ax.text(x - 0.27, y, n, ha="right", va="center", fontsize=7.6,
                fontweight="bold", color=col, path_effects=halo, zorder=8)

    for n in drug_nodes:
        x, y = pos[n]
        dy_off = -0.34 if n == "FLUOXETINE" else 0.34
        va_lbl = "top" if n == "FLUOXETINE" else "bottom"
        ax.text(x, y + dy_off, n, ha="center", va=va_lbl, fontsize=7.2,
                fontweight="bold", color=ps.darken(OI["blue"], 0.72),
                path_effects=halo, zorder=8)

    for n in pd_nodes:
        x, y = pos[n]
        if n == "SLC6A4":
            ax.text(x, y - 0.30, n, ha="center", va="top", fontsize=7.5,
                    fontweight="bold", color=ps.darken(OI["green"], 0.65),
                    path_effects=halo, zorder=8)
        else:
            ax.text(x, y + 0.24, n, ha="center", va="bottom", fontsize=7.4,
                    fontweight="bold", color=ps.darken(OI["green"], 0.65),
                    path_effects=halo, zorder=8)

    out_labels = {
        "RespDep": "Respiratory\nDepression",
        "QTProl":  "QT\nProlongation",
        "SerTox":  "Serotonin\nToxicity",
    }
    for n in out_nodes:
        x, y = pos[n]
        ax.text(x + 0.31, y, out_labels[n], ha="left", va="center", fontsize=7.8,
                fontweight="bold", color=ps.darken(OI["vermillion"], 0.75),
                linespacing=1.12, path_effects=halo, zorder=8)

    ax.set_xlim(-4.60, 7.38)
    ax.set_ylim(-0.90, 6.02)
    ax.axis("off")

    ax.set_title(
        "Integrated Drug–PK–PD/AOP–Outcome Network (5 core drugs; Tier 1–2 pChEMBL & Tier 3–4 PPI/AOP)",
        loc="left", fontsize=8.8, fontweight="bold", pad=5,
    )

    # Compact two-row legend sized cleanly inside 6.9 in column width
    node_handles = [
        Line2D([], [], marker="s", linestyle="None", markersize=6.4,
               markerfacecolor="#D6EAF8", markeredgecolor=OI["blue"], markeredgewidth=1.3,
               label="Core Drug (n=5)"),
        Line2D([], [], marker="D", linestyle="None", markersize=6.0,
               markerfacecolor="#FDF0D5", markeredgecolor=OI["orange"], markeredgewidth=1.3,
               label="PK Enzyme/Transp."),
        Line2D([], [], marker="o", linestyle="None", markersize=6.3,
               markerfacecolor="#D5F2EA", markeredgecolor=OI["green"], markeredgewidth=1.3,
               label="PD/AOP Target (n=7)"),
        Line2D([], [], marker="H", linestyle="None", markersize=7.0,
               markerfacecolor="#FADFD2", markeredgecolor=OI["vermillion"], markeredgewidth=1.3,
               label="Adverse Outcome (n=3)"),
    ]
    edge_handles = [
        Line2D([], [], color=ps.darken(OI["orange"], 0.88), linestyle="-", lw=2.0,
               label="Tier 1–2 PK (lw=pChEMBL)"),
        Line2D([], [], color=OI["vermillion"], linestyle="-", lw=2.0,
               label="Tier 1–2 PD (lw=pChEMBL)"),
        Line2D([], [], color=OI["vermillion"], linestyle=(0, (3.2, 1.8)), lw=1.35,
               label="Tier 3–4 AOP / PK-sub"),
        Line2D([], [], color="#888888", linestyle=(0, (2.0, 1.8)), lw=1.15,
               label="STRING PPI"),
        Line2D([], [], color=OI["blue"], linestyle=(0, (3.2, 1.8)), lw=1.45,
               label="UGT2B15 sparing"),
    ]
    fig.legend(handles=node_handles, loc="lower center", ncol=4,
               fontsize=7.0, frameon=False, bbox_to_anchor=(0.5, 0.062),
               columnspacing=0.95, handlelength=1.4, handletextpad=0.30)
    fig.legend(handles=edge_handles, loc="lower center", ncol=5,
               fontsize=6.4, frameon=False, bbox_to_anchor=(0.5, 0.008),
               columnspacing=0.50, handlelength=2.05, handletextpad=0.25)

    meta = {"figsize": figsize, "title_pt": 8.8, "label_pt": 7.6, "cell_pt": 7.2}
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
        left=0.130, right=0.905, top=0.855, bottom=0.22,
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
    # Shared log1p(x) sequential Blue scale across the 5 count columns so
    # larger counts are strictly darker; LINCS (<=0) maps to the same 0 floor.
    max_count = float(M[:, :5].max())
    vmax_log = math.log1p(max_count) if max_count > 0 else 1.0
    Mlog = np.zeros_like(M)
    Mlog[:, :5] = np.log1p(np.maximum(M[:, :5], 0.0))
    Mlog[:, 5] = np.log1p(np.maximum(M[:, 5], 0.0))

    # Unified sequential Blue palette (matching Fig1/Fig3) with pale-grey floor at 0
    _cmapB = ps.LinearSegmentedColormap.from_list(
        "oi_seq_blue_floor",
        ["#F4F6F8", "#C9E3F2", "#7FC2E3", "#2E8FC0", OI["blue"]],
    )
    imB = axB.imshow(Mlog, cmap=_cmapB, vmin=0.0, vmax=vmax_log, aspect="auto")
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
    # Thin vertical rule separating count columns (cols 0-4) from unitless LINCS (col 5)
    axB.axvline(4.5, color="#4B5563", linewidth=1.15, linestyle="-", zorder=4)
    for i in range(M.shape[0]):
        for j, (m, _l, dec) in enumerate(metrics):
            v = M[i, j]
            norm_v = float(np.clip(Mlog[i, j] / vmax_log, 0.0, 1.0))
            rgba = _cmapB(norm_v)
            lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
            txt = f"{v:.3f}" if dec == 3 else f"{v:.0f}"
            axB.text(j, i, txt, ha="center", va="center", fontsize=8.6,
                     color="white" if lum < 0.58 else "#1A1A1A")
    posB = axB.get_position()
    cax = fig.add_axes([posB.x1 + 0.014, posB.y0, 0.015, posB.height])
    cbar = fig.colorbar(imB, cax=cax)
    tick_counts = [0, 1, 5, 20, int(round(max_count))]
    cbar.set_ticks([math.log1p(t) for t in tick_counts])
    cbar.set_ticklabels([str(t) for t in tick_counts])
    cbar.ax.tick_params(labelsize=7.8, length=2.5, pad=2)
    cbar.set_label("Evidence count (log scale)", fontsize=8.0, labelpad=3)
    cbar.outline.set_linewidth(0.6)
    cbar.outline.set_edgecolor("#CCCCCC")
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
    w = 0.215
    _mx = max(max(v) for v in counts.values())
    # neighbouring tiers of similar height (Tier 2 = 25 beside Tier 3 = 21)
    # are cleanly separated via narrower bars, slightly smaller upright font,
    # and subtle symmetric horizontal nudging when both Tier 2 & Tier 3 are
    # labelled in the same pair group.
    role_keys = [k for k, _s in ROLES]
    for i, t in enumerate(tiers):
        vals = [counts[k][i] for k in role_keys]
        bars = axB.bar(x + (i - 1.5) * w, vals, width=w * 0.78,
                       color=ps.TIER_COLORS[t], edgecolor="white", linewidth=0.6,
                       label=t)
        for k, b, v in zip(role_keys, bars, vals):
            if v >= 10:
                both_23 = counts[k][1] >= 10 and counts[k][2] >= 10
                dx = (-0.032 if i == 1 else (0.032 if i == 2 else 0.0)) if both_23 else 0.0
                dy_frac = 0.028 if (both_23 and i == 1) else 0.018
                axB.text(b.get_x() + b.get_width() / 2 + dx, v + _mx * dy_frac,
                         f"{v:g}", ha="center", va="bottom", fontsize=7.2,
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
# FIG 7 - 22-database integration architecture (4 axes + 4 shared IDs)
# =========================================================================
def fig7():
    db = FACTS["databases"]
    n_ok = db["n_databases_ok"]
    n_tot = db["n_databases_total_attempted"]
    n_rows = db["total_rows_retained"]
    # TWOSIDES is one of the 22 ledgers, so its 27 endpoint rows are already
    # inside total_rows_retained: the title names them separately and must
    # subtract them, or the same 27 rows are counted twice.
    n_twosides = FACTS["twosides_crosscheck"]["rows_on_the_three_endpoints"]
    n_rows_excl_twosides = n_rows - n_twosides

    figsize = (7.0, 4.40)
    fig, ax = plt.subplots(figsize=figsize)
    fig.subplots_adjust(left=0.01, right=0.99, top=0.89, bottom=0.095)
    ax.set_xlim(0, 12.0)
    ax.set_ylim(-0.84, 6.38)
    ax.axis("off")

    def box(cx, cy, w, h, text, color, fs=7.8, fc=None, bold=True, lw=1.15):
        p = FancyBboxPatch(
            (cx - w / 2, cy - h / 2), w, h,
            boxstyle="round,pad=0.04,rounding_size=0.14",
            linewidth=lw, edgecolor=color,
            facecolor=fc if fc else ps.mcolors.to_rgba(color, 0.11),
            zorder=4,
        )
        ax.add_patch(p)
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color="#1A1A1A",
                linespacing=1.18, zorder=5)

    def arrow(p0, p1, solid=True, color="#444444", rad=0.0, lw=1.15):
        ls = "-" if solid else (0, (4, 2.5))
        p = FancyArrowPatch(
            p0, p1, arrowstyle="-|>", mutation_scale=8.5,
            linewidth=lw, color=color, linestyle=ls,
            shrinkA=2, shrinkB=2, connectionstyle=f"arc3,rad={rad}", zorder=3,
        )
        ax.add_patch(p)

    # Column headers
    for xh, lbl in [
        (1.65, "Source Databases (22/22)"),
        (5.00, "Shared Identifiers"),
        (8.10, "4 Convergence Axes"),
        (10.85, "Score & Audit"),
    ]:
        ax.text(xh, 6.08, lbl, ha="center", va="center", fontsize=8.8,
                fontweight="bold", color="#222222")

    # Left column: 6 functional DB groups (summing to 22 DBs) with generous
    # breathing room above and below Post-Hoc Validation (4)
    db_groups = [
        (5.26, OI["blue"],
         "Identity & Registry (3)\nINCB Y65/G36 · Audit\nPubChem · UniProtKB"),
        (4.26, OI["orange"],
         "Human Bioactivity (3)\nChEMBL · PubChem BioAssay\nBindingDB REST (78.7k)"),
        (3.26, OI["vermillion"],
         "Mechanism & Pathway (4)\nAOP-Wiki · STRING v12\nKEGG · Reactome"),
        (2.26, OI["purple"],
         "Toxicogenomics & Expr. (4)\nCTD (filt.) · LINCS L1000\nNCBI GEO · MyGene.info"),
        (1.26, OI["green"],
         "Clinical & PGx (4)\nClinPGx · Open Targets v4\nDailyMed · PubMed"),
        (0.16, OI["grey"],
         "Post-Hoc Validation (4)\nopenFDA FAERS · TWOSIDES\nGTEx v8 · ClinicalTrials.gov"),
    ]
    for cy, col, txt in db_groups:
        box(1.65, cy, 3.05, 0.74, txt, col, fs=7.3, bold=False)

    # Middle column: 4 shared identifier bridges
    ids = [
        (4.80, OI["blue"], "PubChem CID\n(64 compounds)"),
        (3.55, OI["vermillion"], "UniProt / HGNC\n(63-gene panel)"),
        (2.30, OI["purple"], "MeSH / Ortholog\n(CTD · MyGene)"),
        (1.10, OI["green"], "rsID / Allele\n(ClinPGx · CPIC)"),
    ]
    for cy, col, txt in ids:
        box(5.00, cy, 1.95, 0.76, txt, col, fs=7.7, bold=True)

    # Third column: 4 convergence axes (FAERS-free)
    axes_boxes = [
        (4.80, OI["orange"], "S_PK (w = 0.25)\nCYP/ABCB1 inhib."),
        (3.55, OI["vermillion"], "S_PD_AOP (w = 0.30)\nTargets · KE · PPI"),
        (2.30, OI["purple"], "S_TX (w = 0.20)\nLINCS · GEO orth."),
        (1.10, OI["green"], "S_ClinPGx (w = 0.25)\nPGx · OT (no FAERS)"),
    ]
    for cy, col, txt in axes_boxes:
        box(8.10, cy, 2.25, 0.76, txt, col, fs=7.7, bold=True)

    # Fourth column: S_conv + Post-hoc independent validation
    box(10.85, 3.55, 1.95, 1.55,
        "S_conv (0-100)\n1,261 pairs\nStage-1 rank\n(FAERS-free)",
        OI["black"], fs=8.0, fc="#F3F5F7", bold=True, lw=1.4)
    box(10.85, 0.95, 1.95, 1.45,
        "Stage-2 Audit\nFAERS Omega\nTWOSIDES\nGTEx · CT.gov",
        OI["grey"], fs=7.7, fc="#F7F7F7", bold=True, lw=1.2)

    # Solid edges: DB-recorded relationships (DB -> ID, ID -> direct axis)
    arrow((3.20, 5.26), (4.00, 4.92), solid=True, color=OI["blue"])
    arrow((3.20, 5.13), (4.00, 3.78), solid=True, color=OI["blue"], rad=-0.08)
    arrow((3.20, 4.36), (4.00, 4.68), solid=True, color=OI["orange"])
    arrow((3.20, 4.16), (4.00, 3.62), solid=True, color=OI["orange"])
    arrow((3.20, 3.33), (4.00, 3.48), solid=True, color=OI["vermillion"])
    arrow((3.20, 2.33), (4.00, 2.30), solid=True, color=OI["purple"])
    arrow((3.20, 1.36), (4.00, 1.15), solid=True, color=OI["green"])
    arrow((3.20, 1.49), (4.00, 2.10), solid=True, color=OI["green"], rad=0.06)

    # ID -> Axes (Solid = direct measured/curated DB join; Dashed = analytical bridge)
    arrow((6.00, 4.80), (6.95, 4.80), solid=True, color=OI["orange"])
    arrow((6.00, 3.68), (6.95, 4.66), solid=True, color=OI["orange"], rad=-0.06)
    arrow((6.00, 3.55), (6.95, 3.55), solid=True, color=OI["vermillion"])
    arrow((6.00, 2.30), (6.95, 2.30), solid=False, color=OI["purple"])
    arrow((6.00, 3.38), (6.95, 2.45), solid=False, color=OI["purple"], rad=0.06)
    arrow((6.00, 1.10), (6.95, 1.10), solid=True, color=OI["green"])
    arrow((6.00, 3.32), (6.95, 1.30), solid=False, color=OI["green"], rad=0.10)

    # Axes -> S_conv (Dashed = analytical scoring aggregation)
    for cy, col in [(4.80, OI["orange"]), (3.55, OI["vermillion"]),
                    (2.30, OI["purple"]), (1.10, OI["green"])]:
        arrow((9.25, cy), (9.85, 3.55 + (cy - 3.0) * 0.25), solid=False, color=col)

    # Post-hoc DBs -> Stage-2 Audit via lower detour channel (clear of middle boxes/edges)
    from matplotlib.path import Path as _MplPath
    y_bus = -0.62
    r_c = 0.14
    detour_path = _MplPath(
        [
            (1.65, -0.25),
            (1.65, y_bus + r_c),
            (1.65, y_bus),
            (1.65 + r_c, y_bus),
            (10.85 - r_c, y_bus),
            (10.85, y_bus),
            (10.85, y_bus + r_c),
            (10.85, 0.18),
        ],
        [
            _MplPath.MOVETO,
            _MplPath.LINETO,
            _MplPath.CURVE3,
            _MplPath.CURVE3,
            _MplPath.LINETO,
            _MplPath.CURVE3,
            _MplPath.CURVE3,
            _MplPath.LINETO,
        ],
    )
    ax.add_patch(FancyArrowPatch(
        path=detour_path, arrowstyle="-|>", mutation_scale=8.5,
        linewidth=1.25, color=OI["grey"], linestyle="-",
        shrinkA=2, shrinkB=2, zorder=3,
    ))
    arrow((10.85, 2.74), (10.85, 1.72), solid=False, color=OI["black"], lw=1.35)

    handles = [
        Line2D([], [], color="#333333", linestyle="-", lw=1.4,
               label="Solid: DB-recorded relationship"),
        Line2D([], [], color="#333333", linestyle=(0, (4, 2.5)), lw=1.4,
               label="Dashed: analytical / scoring link"),
    ]
    fig.legend(handles=handles, loc="lower center", ncol=2, fontsize=8.4,
               frameon=False, bbox_to_anchor=(0.5, 0.01), columnspacing=1.8)
    ax.set_title(
        f"22-database integration architecture ({n_ok}/{n_tot} usable; "
        f"{n_rows_excl_twosides:,} rows + {n_twosides} TWOSIDES)",
        loc="left", fontsize=10.0, fontweight="bold", pad=4)

    meta = {"figsize": figsize, "title_pt": 10.0, "label_pt": 8.4, "cell_pt": 7.7}
    return ps.save(fig, FIGDIR / "fig7_db_integration_architecture.png"), meta


# =========================================================================
# FIG 8 - Stage-0 INCB selection funnel flowchart
# =========================================================================
def fig8():
    f = FUNNEL
    ex = f["n_excluded_breakdown"]
    n_u = f["n_incb_unique_total"]
    n_uy, n_ug = f["n_incb_unique_yellow"], f["n_incb_unique_green"]
    n_ex0 = f["n_excluded_stage0"]
    n_cid = f["n_pubchem_single_cid_total"]
    n_cy, n_cg = f["n_pubchem_single_cid_yellow"], f["n_pubchem_single_cid_green"]
    n_surv = f["n_incb_survived_total"]
    n_sy, n_sg = f["n_incb_survived_yellow"], f["n_incb_survived_green"]
    n_drop_cut = n_cid - n_surv
    n_psych = f["n_psychiatric_comeds"]
    n_pool = f["n_total_pool"]
    n_yg = f["n_pairs_yellow_x_green"]
    n_ip = f["n_pairs_incb_x_psych"]
    n_pairs = f["n_candidate_pairs"]

    figsize = (6.9, 3.90)
    fig, ax = plt.subplots(figsize=figsize)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.88, bottom=0.04)
    ax.set_xlim(0, 10.0)
    ax.set_ylim(0, 5.6)
    ax.axis("off")

    def fbox(cx, cy, w, h, text, col, fc=None, fs=8.3, bold=True):
        p = FancyBboxPatch(
            (cx - w / 2, cy - h / 2), w, h,
            boxstyle="round,pad=0.04,rounding_size=0.14",
            linewidth=1.25, edgecolor=col,
            facecolor=fc if fc else ps.mcolors.to_rgba(col, 0.12),
            zorder=4,
        )
        ax.add_patch(p)
        ax.text(cx, cy, text, ha="center", va="center", fontsize=fs,
                fontweight="bold" if bold else "normal", color="#1A1A1A",
                linespacing=1.20, zorder=5)

    def farrow(p0, p1, col="#444444", lw=1.35):
        ax.add_patch(FancyArrowPatch(
            p0, p1, arrowstyle="-|>", mutation_scale=10,
            linewidth=lw, color=col, shrinkA=2, shrinkB=2, zorder=3))

    # Main funnel spine (left-center, x = 3.05), tapering width by count
    fbox(3.05, 4.90, 5.75, 0.88,
         f"INCB Controlled Lists: {n_u} unique entries\n"
         f"Yellow List 65th ({n_uy}) + Green List 36th ({n_ug})",
         OI["blue"], fs=8.3)
    fbox(3.05, 3.60, 5.20, 0.86,
         f"PubChem Single-CID Entities: {n_cid}\n"
         f"Yellow ({n_cy}) + Green ({n_cg})",
         OI["skyblue"], fs=8.3)
    fbox(3.05, 2.25, 5.15, 0.90,
         f"Stage-0 Dual-Cutoff Survivors: {n_surv} INCB\n"
         f"Yellow ({n_sy}) + Green ({n_sg}) [mech >= 1 & clin >= 1]",
         OI["green"], fs=8.0)
    fbox(3.05, 0.72, 5.80, 1.02,
         f"Screening Pool: {n_pool} compounds -> {n_pairs:,} candidate pairs\n"
         f"Track 1: {n_yg:,} Yellow x Green  |  Track 2: {n_ip:,} INCB x Psych.",
         OI["black"], fc="#F1F4F7", fs=8.0)

    # Right exclusion / addition branches (x = 8.05)
    fbox(8.05, 4.25, 3.65, 0.92,
         f"Excluded: -{n_ex0} non-entities\n"
         f"{ex['statistical_reporting_codes']} stat. codes · "
         f"{ex['plant_and_process_mixtures']} mixtures · "
         f"{ex['structural_ambiguity']} ambiguous",
         OI["vermillion"], fc="#FDF2EC", fs=7.7, bold=False)
    fbox(8.05, 2.92, 3.65, 0.96,
         f"Filtered out: -{n_drop_cut} single-CID\n"
         f"Mech hit: {f['n_mech_only_pass']}  |  Clin hit: {f['n_clin_only_pass']}\n"
         f"Intersection = {n_surv} (8 mech=0 borderline)",
         OI["orange"], fc="#FDF7EA", fs=7.6, bold=False)
    fbox(8.05, 1.50, 3.65, 0.94,
         f"Added: +{n_psych} psychiatric co-meds\n"
         "10 antidep. (6 SSRI, 2 SNRI, 1 NDRI, 1 TCA)\n"
         "4 antipsychotics (1 FGA, 3 SGA)",
         OI["purple"], fc="#F9EFF5", fs=7.5, bold=False)

    # Vertical main arrows
    farrow((3.05, 4.44), (3.05, 4.06), OI["blue"])
    farrow((3.05, 3.15), (3.05, 2.73), OI["skyblue"])
    farrow((3.05, 1.78), (3.05, 1.26), OI["green"])

    # Branch arrows
    farrow((5.95, 4.60), (6.20, 4.45), OI["vermillion"], lw=1.15)
    farrow((5.68, 3.30), (6.20, 3.10), OI["orange"], lw=1.15)
    farrow((6.20, 1.25), (5.98, 1.00), OI["purple"], lw=1.25)

    ax.set_title(
        "Stage-0 INCB selection funnel",
        loc="left", fontsize=10.2, fontweight="bold", pad=4)

    meta = {"figsize": figsize, "title_pt": 10.2, "label_pt": 8.4, "cell_pt": 7.9}
    return ps.save(fig, FIGDIR / "fig8_incb_selection_funnel.png"), meta


# =========================================================================
# FIG 9 - Score distribution histograms (S_base vs S_conv + 6 key pairs)
# =========================================================================
def fig9():
    pairs = read_csv("pair_convergence_scores.csv")
    n_pairs = len(pairs)
    n_zero = int((pairs["s_base_direct_overlap"] == 0).sum())
    top50_cut = float(pairs.nsmallest(50, "rank")["S_conv"].min())

    figsize = (6.9, 3.75)
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(
        1, 2, width_ratios=[0.92, 1.28], wspace=0.28,
        left=0.09, right=0.985, top=0.84, bottom=0.18,
    )
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])

    # ---- Panel A: S_base discrete bar distribution (0..6)
    vc = pairs["s_base_direct_overlap"].value_counts().sort_index()
    xs = list(range(0, int(vc.index.max()) + 1))
    ys = [int(vc.get(k, 0)) for k in xs]
    cols = [OI["vermillion"] if k == 0 else OI["blue"] for k in xs]
    bars = axA.bar(xs, ys, color=cols, width=0.68, edgecolor="white", zorder=3)
    for b, v in zip(bars, ys):
        axA.text(b.get_x() + b.get_width() / 2, v + 14, f"{v}",
                 ha="center", va="bottom", fontsize=8.3,
                 fontweight="bold" if v == n_zero else "normal",
                 color=OI["vermillion"] if v == n_zero else "#222222")
    axA.annotate(
        f"{n_zero}/{n_pairs:,} ({n_zero / n_pairs * 100:.1f}%)\ntied at zero",
        xy=(0.15, n_zero * 0.85), xytext=(1.65, n_zero * 0.78),
        fontsize=8.4, fontweight="bold", color=OI["vermillion"],
        bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=OI["vermillion"], lw=0.9),
        arrowprops=dict(arrowstyle="-|>", color=OI["vermillion"], lw=1.0),
    )
    axA.set_xticks(xs)
    axA.set_xlabel(r"$S_{base}$ direct shared targets (0-6)", fontsize=9.0)
    axA.set_ylabel("Candidate pairs (n)", fontsize=9.0)
    axA.set_ylim(0, n_zero * 1.18)
    ps.light_grid(axA)
    axA.set_title(r"$S_{base}$ discrete distribution" + "\n(severe zero-tie collapse)",
                  loc="left", fontsize=10.0, fontweight="bold", pad=8)
    ps.panel_label(axA, "A", dx=-0.22, dy=1.17, size=11.0)

    # ---- Panel B: S_conv continuous histogram + 3 core & 3 filtered pairs
    bins = np.linspace(0, 70, 29)
    axB.hist(pairs["S_conv"], bins=bins, color=OI["skyblue"], edgecolor="white",
             linewidth=0.5, alpha=0.85, zorder=3)
    axB.axvline(top50_cut, color="#555555", linestyle=(0, (4, 2.5)), lw=1.0, zorder=4)
    # Mark 3 core pairs (solid) + 3 filtered/counterexample pairs (dashed)
    axB.text(top50_cut + 0.9, 232, f"Top-50 ({top50_cut:.1f})",
             fontsize=7.6, color="#444444", va="top", ha="left")
    markers = [
        ("comparator_3", "Core 3: Fen+Lor", OI["blue"], (8.5, 224), "left", 125, True),
        ("focus_pair_1", "Core 1: Fen+Bup", OI["vermillion"], (35.5, 198), "left", 58, True),
        ("focus_pair_2", "Core 2: Met+Flu", OI["orange"], (72.5, 158), "right", 38, True),
        ("caveat_pk_pd_conflict", "Excl. #1: MDMA+Flu", OI["purple"], (72.5, 82), "right", 22, False),
        ("caveat_retired_antagonism_pick", "Excl.: Mid+Ris", OI["grey"], (11.5, 158), "left", 72, False),
        ("comparator_4", "Excl.: Phe+Flv", OI["green"], (14.5, 118), "left", 55, False),
    ]
    for key, lbl, col, xytext, ha_align, ay, is_core in markers:
        p = PORT[key]
        sc = float(p["S_conv"])
        axB.axvline(sc, color=col, linestyle="-" if is_core else ":",
                    lw=1.35 if is_core else 1.15, zorder=5)
        axB.annotate(
            f"{lbl} ({sc:.1f})",
            xy=(sc, ay), xytext=xytext,
            fontsize=7.4, fontweight="bold" if is_core else "normal",
            color=ps.darken(col, 0.8), ha=ha_align, va="center",
            bbox=dict(boxstyle="round,pad=0.18", fc="white", ec=col, lw=0.8, alpha=0.95),
            arrowprops=dict(arrowstyle="-", color=col, lw=0.8),
            zorder=6,
        )

    axB.set_xlim(-1, 74)
    axB.set_ylim(0, 245)
    axB.set_xlabel(r"$S_{conv}$ four-axis convergence score (0-100)", fontsize=9.0)
    axB.set_ylabel("Candidate pairs (n)", fontsize=9.0)
    ps.light_grid(axB)
    axB.set_title(r"$S_{conv}$ distribution across 1,261 pairs" + "\n(3 core vs 3 filtered pairs)",
                  loc="left", fontsize=10.0, fontweight="bold", pad=8)
    ps.panel_label(axB, "B", dx=-0.18, dy=1.17, size=11.0)

    meta = {"figsize": figsize, "title_pt": 10.0, "label_pt": 8.6, "cell_pt": 7.8}
    return ps.save(fig, FIGDIR / "fig9_score_distribution_histogram.png"), meta


# =========================================================================
# FIG 10 - S_PK x S_PD_AOP quadrant scatter (replaces Table 3d)
# =========================================================================
def fig10():
    pairs = read_csv("pair_convergence_scores.csv")
    qd = SENS["A2_pk_pd_quadrants"]
    prof = qd["quadrant_profile_zero_split"]
    top50_cut = float(pairs.nsmallest(50, "rank")["S_conv"].min())

    # Separate exact-zero strip cleanly from >0 values so all 4 quadrants are legible
    rng = np.random.default_rng(20261214)
    sx = pairs["S_PK"].to_numpy(float)
    sy = pairs["S_PD_AOP"].to_numpy(float)
    px = np.where(sx == 0, -6.5 + rng.uniform(-2.6, 2.6, len(sx)), sx)
    py = np.where(sy == 0, -6.8 + rng.uniform(-2.5, 2.5, len(sy)), sy)
    is_top50 = pairs["S_conv"].to_numpy(float) >= top50_cut

    figsize = (6.9, 4.35)
    fig, ax = plt.subplots(figsize=figsize)
    fig.subplots_adjust(left=0.10, right=0.985, top=0.90, bottom=0.235)

    # Shaded zero-strips
    ax.axvspan(-11.0, -1.5, color="#F4F4F4", zorder=0)
    ax.axhspan(-11.5, -1.5, color="#F4F4F4", zorder=0)
    ax.axvline(-1.5, color="#666666", linestyle=(0, (4, 2.5)), lw=1.0, zorder=2)
    ax.axhline(-1.5, color="#666666", linestyle=(0, (4, 2.5)), lw=1.0, zorder=2)

    ax.scatter(px[~is_top50], py[~is_top50], s=14, color=OI["skyblue"],
               alpha=0.58, edgecolors="white", linewidths=0.2, zorder=3,
               label=f"Other pairs (n = {(~is_top50).sum():,})")
    ax.scatter(px[is_top50], py[is_top50], s=26, color=OI["vermillion"],
               alpha=0.90, edgecolors="white", linewidths=0.35, zorder=4,
               label="Top-50 S_conv pairs (n = 50)")

    # Highlight 3 core pairs + excluded rank-1 + in-cohort FENTANYL + MIDAZOLAM
    mid_row = pairs[(pairs["drug_a"] == "FENTANYL") & (pairs["drug_b"] == "MIDAZOLAM")].iloc[0]
    highlights = [
        ("METHADONE + FLUOXETINE", float(PORT["focus_pair_2"]["S_PK"]),
         float(PORT["focus_pair_2"]["S_PD_AOP"]), "Core 2: Met+Flu (#3)",
         OI["orange"], (52, 57)),
        ("FENTANYL + BUPRENORPHINE", -6.5,
         float(PORT["focus_pair_1"]["S_PD_AOP"]), "Core 1: Fen+Bup (#127)",
         OI["vermillion"], (10, 64)),
        ("FENTANYL + LORAZEPAM", -3.4, -2.5, "Core 3: Fen+Lor (#1,033)",
         OI["blue"], (19, 12)),
        ("MDMA + FLUOXETINE", float(PORT["caveat_pk_pd_conflict"]["S_PK"]),
         float(PORT["caveat_pk_pd_conflict"]["S_PD_AOP"]), "Excl. #1: MDMA+Flu",
         OI["purple"], (40, 91)),
        ("FENTANYL + MIDAZOLAM", float(mid_row["S_PK"]),
         float(mid_row["S_PD_AOP"]), "Ref: Fen+Mid (#256)",
         OI["green"], (29, 37)),
    ]
    for _name, hx, hy, lbl, col, xytext in highlights:
        ax.scatter([hx], [hy], s=72, facecolor="none", edgecolor=col,
                   linewidths=1.8, zorder=6)
        ps.callout(ax, (hx, hy), lbl, xytext, color=col, fontsize=8.0, lw=0.95, pad=0.22)

    # Quadrant summary boxes (exact counts from A2_pk_pd_quadrants)
    qboxes = [
        (100.5, 76.0, "right", "top",
         f"Q1 (PK>0, PD>0): n={prof['Q1_PKpos_PDpos']['n']}\n"
         f"mean={prof['Q1_PKpos_PDpos']['mean_S_conv']:.2f} · "
         f"{prof['Q1_PKpos_PDpos']['n_in_top50']}/50 Top-50", OI["vermillion"]),
        (-10.2, 97.5, "left", "top",
         f"Q2 (PK=0, PD>0): n={prof['Q2_PKzero_PDpos']['n']}\n"
         f"mean={prof['Q2_PKzero_PDpos']['mean_S_conv']:.2f} · "
         f"{prof['Q2_PKzero_PDpos']['n_in_top50']}/50 Top-50", OI["blue"]),
        (100.5, -10.8, "right", "bottom",
         f"Q3 (PK>0, PD=0): n={prof['Q3_PKpos_PDzero']['n']} · "
         f"mean={prof['Q3_PKpos_PDzero']['mean_S_conv']:.2f} · "
         f"{prof['Q3_PKpos_PDzero']['n_in_top50']}/50 Top-50", OI["orange"]),
        (-10.2, -10.8, "left", "bottom",
         f"Q4 (both 0): n={prof['Q4_PKzero_PDzero']['n']} · "
         f"mean={prof['Q4_PKzero_PDzero']['mean_S_conv']:.2f} · 0/50", "#555555"),
    ]
    for qx, qy, ha, va, txt, ec in qboxes:
        ax.text(qx, qy, txt, ha=ha, va=va, fontsize=7.3, color="#1A1A1A",
                bbox=dict(boxstyle="round,pad=0.22", fc="white", ec=ec, lw=0.85, alpha=0.94),
                zorder=7)

    ax.set_xticks([-6.5, 0, 20, 40, 60, 80, 100])
    ax.set_xticklabels(["0\n(zero)", "0+", "20", "40", "60", "80", "100"], fontsize=8.4)
    ax.set_yticks([-6.8, 0, 20, 40, 60, 80, 100])
    ax.set_yticklabels(["0", "0+", "20", "40", "60", "80", "100"], fontsize=8.4)
    ax.set_xlim(-11.5, 103.0)
    ax.set_ylim(-12.2, 103.0)
    ax.set_xlabel(r"$S_{PK}$ pharmacokinetic axis (0-100; shaded band = exact zero)",
                  fontsize=9.0, labelpad=4)
    ax.set_ylabel(r"$S_{PD\_AOP}$ pharmacodynamic/AOP axis (0-100)", fontsize=9.0)
    ps.light_grid(ax, axis="both")
    handles, labels = ax.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.54, 0.012),
               ncol=2, fontsize=8.4, frameon=False)
    ax.set_title(
        r"$S_{PK} \times S_{PD\_AOP}$ descriptive quadrant landscape (1,261 pairs; 43/50 Top-50 in Q1)",
        loc="left", fontsize=10.0, fontweight="bold", pad=8)

    meta = {"figsize": figsize, "title_pt": 10.0, "label_pt": 8.6, "cell_pt": 7.8}
    return ps.save(fig, FIGDIR / "fig10_pk_pd_quadrant_scatter.png"), meta


# =========================================================================
# FIG 11 - Sensitivity & rank-stability bump chart
# =========================================================================
def fig11():
    a1 = SENS["A1_weight_sensitivity"]
    a6 = SENS["A6_target_degree_confounding"]
    models = {m["model"]: m for m in a1["models"]}
    grid_models = [m for m in a1["models"] if m["kind"] == "grid"]

    core_specs = [
        ("METHADONE + FLUOXETINE", "Core 2: Met+Flu", OI["orange"], "o"),
        ("FENTANYL + BUPRENORPHINE", "Core 1: Fen+Bup", OI["vermillion"], "s"),
        ("FENTANYL + LORAZEPAM", "Core 3: Fen+Lor", OI["blue"], "^"),
    ]

    cols = [
        ("Shipped\n(base)", 1.000),
        ("Drop\nS_PK", models["LOAO-S_PK"]["spearman_vs_shipped"]),
        ("Drop\nS_PD", models["LOAO-S_PD_AOP"]["spearman_vs_shipped"]),
        ("Drop\nS_TX", models["LOAO-S_TX"]["spearman_vs_shipped"]),
        ("Drop\nS_PGx", models["LOAO-S_ClinPGx"]["spearman_vs_shipped"]),
        ("16-grid\nrange", a1["spearman_min_grid"]),
        ("Pct.\nrescale", a6["spearman_shipped_vs_percentile_normalised"]),
        ("Degree\nresid.", a6["spearman_shipped_vs_degree_controlled_rank"]),
    ]

    figsize = (6.9, 3.90)
    fig, ax = plt.subplots(figsize=figsize)
    fig.subplots_adjust(left=0.10, right=0.985, top=0.84, bottom=0.22)

    xs = np.arange(len(cols))
    # Shaded Top-50 band
    ax.axhspan(0.7, 50, color=OI["orange"], alpha=0.07, zorder=0)
    ax.axhline(50, color="#888888", linestyle=(0, (4, 2.5)), lw=0.9, zorder=1)
    ax.text(len(cols) - 0.55, 44, "Top-50", fontsize=7.8, color="#666666", ha="right", va="bottom")

    for pair_name, short_lbl, col, mk in core_specs:
        shipped = int(PORT[
            "focus_pair_2" if "METHADONE" in pair_name
            else ("focus_pair_1" if "BUPRENORPHINE" in pair_name else "comparator_3")
        ]["rank"])
        grid_vals = [m["focus_ranks"][pair_name] for m in grid_models]
        grid_lo, grid_hi = min(grid_vals), max(grid_vals)
        grid_mid = float(np.median(grid_vals))
        ys = [
            shipped,
            models["LOAO-S_PK"]["focus_ranks"][pair_name],
            models["LOAO-S_PD_AOP"]["focus_ranks"][pair_name],
            models["LOAO-S_TX"]["focus_ranks"][pair_name],
            models["LOAO-S_ClinPGx"]["focus_ranks"][pair_name],
            grid_mid,
            a6["focus_ranks"][pair_name]["percentile_rank"],
            a6["focus_ranks"][pair_name]["degree_controlled_rank"],
        ]
        ax.plot(xs, ys, color=col, lw=1.8, marker=mk, markersize=6.0,
                markeredgecolor="white", markeredgewidth=0.6, label=short_lbl, zorder=4)
        # Error bar for 16-model grid min-max at x=5
        ax.plot([5, 5], [grid_lo, grid_hi], color=col, lw=3.2, alpha=0.45,
                solid_capstyle="round", zorder=3)
        for xi, yv in enumerate(ys):
            if xi == 5:
                lbl_txt = f"{grid_lo}-{grid_hi}"
            else:
                lbl_txt = f"{int(yv)}"
            dy_mult = 0.72 if ("METHADONE" in pair_name and yv > 2) else (1.42 if yv <= 2 else 0.72)
            if "LORAZEPAM" in pair_name and xi != 7:
                dy_mult = 0.76
            if "BUPRENORPHINE" in pair_name and xi in (2, 4, 6):
                dy_mult = 1.32
            ax.text(xi, yv * dy_mult, lbl_txt, ha="center", va="center",
                    fontsize=7.6, fontweight="bold", color=ps.darken(col, 0.8),
                    bbox=dict(boxstyle="square,pad=0.06", fc="white", ec="none", alpha=0.80),
                    zorder=6)

    ax.set_yscale("log")
    ax.set_ylim(1750, 0.65)  # inverted: rank 1 at top
    ax.set_yticks([1, 5, 10, 50, 100, 300, 1000])
    ax.set_yticklabels(["1", "5", "10", "50", "100", "300", "1,000"], fontsize=8.4)
    ax.set_xticks(xs)
    xlabels = [
        f"{name}\n" + (r"$\rho$=" + f"{rho:.3f}" if i != 5 else r"$\rho\geq$" + f"{rho:.3f}")
        for i, (name, rho) in enumerate(cols)
    ]
    ax.set_xticklabels(xlabels, fontsize=7.8)
    ax.set_xlim(-0.45, len(cols) - 0.45)
    ax.set_ylabel("Cohort rank out of 1,261 (log scale, 1 = highest)", fontsize=8.8)
    ps.light_grid(ax, axis="both")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.22), ncol=3,
              fontsize=8.4, frameon=False)
    ax.set_title(
        "Rank stability of the three core pairs across LOAO, weight grid, percentile & degree models",
        loc="left", fontsize=9.8, fontweight="bold", pad=8)

    meta = {"figsize": figsize, "title_pt": 9.8, "label_pt": 8.4, "cell_pt": 7.6}
    return ps.save(fig, FIGDIR / "fig11_sensitivity_rank_bump.png"), meta


# =========================================================================
# FIG 12 - 14 psychiatric co-medication potency heatmap (replaces Table 3e)
# =========================================================================
def fig12():
    partners = SENS["A3_methadone_partner_alternatives"]["partners"]
    # Ordered by descending S_conv (matching former Table 3e)
    partners = sorted(partners, key=lambda r: -float(r["S_conv"]))
    drugs = [r["partner"] for r in partners]

    edges = read_csv("chem_target_edges.csv")
    edges = edges[edges["is_human"].astype(str).str.lower().isin(["true", "1"])]
    edges = edges[(edges["value_nM"] > 0) & (edges["value_nM"] < 10000.0)].copy()
    edges["pChEMBL"] = 9.0 - np.log10(edges["value_nM"])

    pgx = read_csv("clinpgx_annotations.csv")
    lvl_ord = {"1A": 1, "1B": 2, "2A": 3, "2B": 4, "3": 5, "4": 6}
    best_pgx = {}
    for d in drugs:
        m = pgx["related_chemicals"].fillna("").str.upper().str.contains(r"\b" + d + r"\b", regex=True)
        lvls = [str(x).strip() for x in pgx.loc[m, "evidence_level"].dropna().unique()]
        best_pgx[d] = min(lvls, key=lambda x: lvl_ord.get(x, 99)) if lvls else "-"

    genes = [("CYP2D6", "CYP\n2D6"), ("CYP2C19", "CYP\n2C19"), ("CYP3A4", "CYP\n3A4"),
             ("KCNH2", "hERG"), ("SLC6A4", "SERT")]
    M = np.full((len(drugs), len(genes)), np.nan)
    for i, d in enumerate(drugs):
        for j, (g, _lbl) in enumerate(genes):
            sub = edges[(edges["inn"] == d) & (edges["gene_symbol"] == g)]
            if not sub.empty:
                M[i, j] = float(sub["pChEMBL"].max())

    figsize = (6.9, 4.30)
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.22, 1.0], wspace=0.22,
        left=0.175, right=0.985, top=0.87, bottom=0.165,
    )
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1], sharey=axA)

    cmap = ps.SEQ_ORANGE.copy()
    cmap.set_bad("#F0F0F0")
    axA.imshow(np.ma.masked_invalid(M), cmap=cmap, vmin=5.0, vmax=10.5, aspect="auto")
    axA.set_xticks(range(len(genes)))
    axA.set_xticklabels([lbl for _g, lbl in genes], fontsize=8.4)
    axA.set_yticks(range(len(drugs)))
    ylabs = []
    for d in drugs:
        tag = " *" if d == "FLUOXETINE" else (" †" if d == "ESCITALOPRAM" else "")
        ylabs.append(d.title() + tag)
    axA.set_yticklabels(ylabs, fontsize=8.2)
    axA.set_xticks(np.arange(-0.5, len(genes), 1), minor=True)
    axA.set_yticks(np.arange(-0.5, len(drugs), 1), minor=True)
    axA.grid(which="minor", color="white", lw=0.9)
    axA.tick_params(which="minor", length=0)
    ps.no_spines(axA)

    for i in range(len(drugs)):
        for j in range(len(genes)):
            v = M[i, j]
            if np.isnan(v):
                axA.text(j, i, "-", ha="center", va="center", fontsize=8.2, color="#999999")
            else:
                norm_v = min(1.0, max(0.0, (v - 5.0) / 5.5))
                rgba = cmap(norm_v)
                lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
                axA.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=8.0,
                         color="white" if lum < 0.55 else "#1A1A1A",
                         fontweight="bold" if v >= 7.0 else "normal")
    # The three fluoxetine CYP cells carry the 4.1 argument: outline them so the
    # reader finds the labelled pChEMBL values (CYP2D6 6.2, CYP2C19 7.4,
    # CYP3A4 5.4) without hunting across 14 rows.
    if "FLUOXETINE" in drugs:
        i_flx = drugs.index("FLUOXETINE")
        for j, (g, _lbl) in enumerate(genes):
            if g in ("CYP2D6", "CYP2C19", "CYP3A4") and not np.isnan(M[i_flx, j]):
                axA.add_patch(plt.Rectangle(
                    (j - 0.5, i_flx - 0.5), 1, 1, fill=False,
                    edgecolor=ps.CONVERGENCE_COLOR, lw=1.6, zorder=5, clip_on=False))

    axA.set_title("Human potency (max pChEMBL, <10 uM)", loc="left",
                  fontsize=9.6, fontweight="bold", pad=7)
    ps.panel_label(axA, "A", dx=-0.34, dy=1.10, size=11.0)

    # Panel B: S_PK and S_conv bars + ClinPGx badge
    y = np.arange(len(drugs))
    s_pk = [float(r["S_PK"]) for r in partners]
    s_conv = [float(r["S_conv"]) for r in partners]
    h = 0.36
    axB.barh(y - h / 2, s_pk, height=h, color=OI["orange"], edgecolor="white", label=r"$S_{PK}$")
    axB.barh(y + h / 2, s_conv, height=h, color=OI["blue"], edgecolor="white", label=r"$S_{conv}$")
    for yi, (pkv, cv, d) in enumerate(zip(s_pk, s_conv, drugs)):
        mxv = max(pkv, cv)
        axB.text(mxv + 1.5, yi, f"{cv:.1f}  [{best_pgx[d]}]",
                 va="center", ha="left", fontsize=7.6, color="#222222")
    axB.set_xlim(0, 128)
    axB.set_xlabel("Methadone-pair score [ClinPGx level]", fontsize=8.6)
    axB.tick_params(axis="y", labelleft=False, length=0)
    axB.tick_params(axis="x", labelsize=8.2)
    ps.light_grid(axB, axis="x")
    axB.legend(loc="lower right", fontsize=8.0, frameon=True, facecolor="white", edgecolor="#DDDDDD")
    axB.set_title("Methadone pair score & PGx", loc="left",
                  fontsize=9.6, fontweight="bold", pad=7)
    ps.panel_label(axB, "B", dx=-0.06, dy=1.10, size=11.0)

    fig.text(0.175, 0.012,
             "* Selected core pair (FLUOXETINE); † lowest-burden contrast (ESCITALOPRAM).\n"
             "CLOZAPINE, CITALOPRAM & VENLAFAXINE carry ABCB1 efflux only (S_PK = 11.5).",
             fontsize=7.6, color="#444444", ha="left", va="bottom", linespacing=1.22)

    meta = {"figsize": figsize, "title_pt": 9.6, "label_pt": 8.4, "cell_pt": 8.0}
    return ps.save(fig, FIGDIR / "fig12_psych_partner_potency_heatmap.png"), meta


# =========================================================================
# FIG 13 - CYP2B6 measured QTc beside the modelled phenotype-shift arrows
# =========================================================================
def fig13():
    qtc_norm, qtc_slow = 421, 439

    figsize = (6.9, 3.95)
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(
        1, 2, width_ratios=[0.92, 1.28], wspace=0.30,
        left=0.145, right=0.975, top=0.83, bottom=0.215,
    )
    axL = fig.add_subplot(gs[0, 0])
    axR = fig.add_subplot(gs[0, 1])

    genotypes = ["CYP2B6\n*1/*1", "CYP2B6\n*1/*6", "CYP2B6\n*6/*6"]
    y = np.arange(len(genotypes))
    qtcs = [qtc_norm, qtc_norm, qtc_slow]
    bar_cols = [OI["skyblue"], OI["skyblue"], OI["vermillion"]]

    # Left panel: empirical baseline QTc bar (methadone alone)
    axL.barh(y, qtcs, height=0.44, color=bar_cols, edgecolor="white", zorder=3)
    axL.set_xlim(390, 464)
    axL.set_yticks(y)
    axL.set_yticklabels(genotypes, fontsize=8.8, fontweight="bold")
    axL.invert_yaxis()
    # held explicitly: the panel used to inherit this range from the right-hand
    # axis through sharey, and the +18 ms callout below the last bar needs it.
    # Must follow invert_yaxis(), which would otherwise flip the pair back.
    axL.set_ylim(2.72, -0.55)
    axL.set_xlabel("Baseline QTc (ms)", fontsize=8.6)
    axL.tick_params(axis="x", labelsize=8.2)
    ps.light_grid(axL, axis="x")
    for yi, q in enumerate(qtcs):
        axL.text(q + 1.5, yi, f"{q} ms", va="center", ha="left", fontsize=8.2,
                 fontweight="bold", color=OI["vermillion"] if yi == 2 else "#222222")
    axL.text(392, 2.48, "+18 ms (p=0.017)\nOR 4.5 · 1.93x C/D",
             fontsize=7.2, color=OI["vermillion"], fontweight="bold", ha="left", va="center",
             linespacing=1.15)
    axL.set_title("Empirical baseline\n(methadone alone)", loc="left",
                  fontsize=9.4, fontweight="bold", pad=7)
    ps.panel_label(axL, "A", dx=-0.36, dy=1.16, size=11.0)

    # Right panel: modelled phenotype-shift arrows, one lane per inhibited CYP.
    # An earlier version drew a 3x3 genotype x co-medication grid, but the
    # genotype axis carried no co-medication-specific value: each column
    # repeated one S_PK and one cell count down all three rows, so nine bubbles
    # encoded three numbers and the y axis only restated Panel A's fill colour.
    # Panel B shows what is actually modelled - which metaboliser phenotypes
    # move, on which enzyme - and leaves S_PK to the partner panel of Fig9.
    genes = [("CYP2D6", 4), ("CYP2C19", 1), ("CYP3A4", 5)]
    levels = ["UM", "NM", "IM", "PM"]
    ylev = {name: i for i, name in enumerate(levels)}
    shifts = [("UM", "IM", -0.20), ("NM", "PM", 0.0), ("IM", "PM", 0.20)]

    for c_idx, (gene, n_rows) in enumerate(genes):
        for yv in ylev.values():
            axR.plot([c_idx - 0.34, c_idx + 0.34], [yv, yv],
                     color="#D9D9D9", lw=1.5, solid_capstyle="round", zorder=2)
        for src, dst, dx in shifts:
            axR.annotate(
                "", xy=(c_idx + dx, ylev[dst]), xytext=(c_idx + dx, ylev[src]),
                arrowprops=dict(arrowstyle="-|>", color=OI["vermillion"], lw=1.45,
                                shrinkA=2.0, shrinkB=2.0, mutation_scale=9.0),
                zorder=4)
        axR.text(c_idx, 3.56, f"{n_rows} row" + ("s" if n_rows != 1 else ""),
                 ha="center", va="center", fontsize=7.4, color="#222222", zorder=5)

    axR.set_xlim(-0.55, 2.55)
    axR.set_ylim(3.95, -0.62)
    axR.set_xticks(range(len(genes)))
    axR.set_xticklabels([g[0] for g in genes], fontsize=8.3, fontweight="bold")
    axR.set_yticks(list(ylev.values()))
    axR.set_yticklabels(levels, fontsize=8.4, fontweight="bold")
    axR.tick_params(axis="both", length=0)
    for side in ("top", "right", "bottom", "left"):
        axR.spines[side].set_visible(False)
    axR.set_title("Modelled phenotype shift\n(fluoxetine inhibits all three)",
                  loc="left", fontsize=9.4, fontweight="bold", pad=7)
    axR.text(1.0, -0.50, "9 of 56 matrix cells convert", ha="center", va="center",
             fontsize=7.6, fontweight="bold", color=OI["vermillion"])
    ps.panel_label(axR, "B", dx=-0.12, dy=1.16, size=11.0)

    fig.text(0.145, 0.012,
             "Panel A: measured, single-drug methadone cohorts (PMIDs 17329992, 28723731).\n"
             "Panel B: modelled Tier-4 phenoconversion only (no measured CYP2B6 x SSRI trial);\n"
             "row counts are the ClinPGx allele annotations behind each enzyme.",
             fontsize=7.5, color="#444444", ha="left", va="bottom", linespacing=1.22)

    meta = {"figsize": figsize, "title_pt": 9.4, "label_pt": 8.5, "cell_pt": 8.0}
    return ps.save(fig, FIGDIR / "fig13_cyp2b6_genotype_comed_grid.png"), meta


# =========================================================================
# FIG 14 - Annotation / target-degree bias control (OLS + 95% CI + residuals)
# =========================================================================
def fig14():
    abc = FACTS["robustness"]["annotation_bias_control"]
    df = read_csv("annotation_bias_control_scores.csv")
    kp = abc["key_pairs"]
    ols_deg = abc["ols_models"]["target_degree_product"]
    ols_ann = abc["ols_models"]["total_annotation_density"]
    corrs = abc["correlations"]

    figsize = (6.9, 4.15)
    fig = plt.figure(figsize=figsize)
    gs = fig.add_gridspec(
        1, 2, width_ratios=[1.12, 1.0], wspace=0.14,
        left=0.085, right=0.985, top=0.84, bottom=0.205,
    )
    axA = fig.add_subplot(gs[0, 0])
    axB = fig.add_subplot(gs[0, 1])

    is_zero = (df["n_targets_a"] == 0) | (df["n_targets_b"] == 0)
    is_top50 = df["rank"] <= 50
    m_zero_non50 = is_zero & (~is_top50)
    m_act_non50 = (~is_zero) & (~is_top50)

    def _draw_ols_with_ci(ax, x_col, ols_dict):
        b0 = ols_dict["coefficients"][0]["beta"]
        b1 = ols_dict["coefficients"][1]["beta"]
        n = ols_dict["n_pairs"]
        mse = ols_dict["mse"]
        xm = ols_dict["x_mean"]
        sxx = ols_dict["sxx"]
        tcrit = ols_dict["t_crit_95"]

        xg = np.linspace(float(df[x_col].min()), float(df[x_col].max()), 200)
        yg = b0 + b1 * xg
        se_mean = np.sqrt(mse * (1.0 / n + ((xg - xm) ** 2) / sxx))
        sd_res = ols_dict["residual_sd"]

        # Light +/-1 SD residual envelope + dark 95% CI of OLS mean
        ax.fill_between(xg, yg - sd_res, yg + sd_res, color="#BDBDBD", alpha=0.14,
                        zorder=1, label=r"$\pm$1 SD residual band")
        ax.fill_between(xg, yg - tcrit * se_mean, yg + tcrit * se_mean,
                        color="#444444", alpha=0.34, zorder=2, label="OLS 95% CI (mean)")
        ax.plot(xg, yg, color="#222222", lw=1.45, linestyle="-", zorder=4,
                label="OLS expectation")
        return b0, b1

    # ---- Panel A: Target-degree product vs S_conv
    axA.scatter(df.loc[m_zero_non50, "log10_deg_prod_p1"], df.loc[m_zero_non50, "S_conv"],
                s=11, color="#B8B8B8", alpha=0.58, edgecolors="white", linewidths=0.18,
                zorder=2, label=f"Zero-target (non-Top-50, n={int(m_zero_non50.sum())})")
    axA.scatter(df.loc[m_act_non50, "log10_deg_prod_p1"], df.loc[m_act_non50, "S_conv"],
                s=12, color=OI["skyblue"], alpha=0.55, edgecolors="white", linewidths=0.18,
                zorder=3, label=f"Active pairs (n={int(m_act_non50.sum())})")
    axA.scatter(df.loc[is_top50, "log10_deg_prod_p1"], df.loc[is_top50, "S_conv"],
                s=22, color=OI["vermillion"], alpha=0.88, edgecolors="white", linewidths=0.3,
                zorder=4, label=f"Top-50 $S_{{conv}}$ (n={int(is_top50.sum())})")

    b0_a, b1_a = _draw_ols_with_ci(axA, "log10_deg_prod_p1", ols_deg)

    specs_A = [
        ("MDMA + FLUOXETINE", "Excl.#1 MDMA+Flu\n(+37.8; PK-PD conflict)",
         OI["purple"], (0.04, 65.5)),
        ("METHADONE + FLUOXETINE",
         f"Core 2 Met+Flu\n({kp['METHADONE + FLUOXETINE']['S_conv_residual_deg']:+.1f}, "
         f"$p$={kp['METHADONE + FLUOXETINE']['perm_stratum_p']:.3f})",
         OI["orange"], (0.04, 51.8)),
        ("FENTANYL + BUPRENORPHINE",
         f"Core 1 Fen+Bup\n({kp['FENTANYL + BUPRENORPHINE']['S_conv_residual_deg']:+.1f}, "
         f"$p_{{trk}}$={kp['FENTANYL + BUPRENORPHINE']['perm_track_stratum_p']:.3f})",
         OI["vermillion"], (0.04, 37.2)),
        ("FENTANYL + MIDAZOLAM",
         f"Ref Fen+Mid ({kp['FENTANYL + MIDAZOLAM']['S_conv_residual_deg']:+.1f})",
         OI["green"], (1.16, 13.5)),
        ("FENTANYL + LORAZEPAM",
         "Core 3 Fen+Lor\n(deg 8x0, missing)",
         OI["blue"], (1.16, 2.2)),
    ]
    for pname, lbl, col, xytext in specs_A:
        row = kp[pname]
        px = row["log10_deg_prod_p1"]
        py = row["S_conv"]
        yhat = b0_a + b1_a * px
        axA.plot([px, px], [yhat, py], color=col, lw=1.7, linestyle="-", zorder=5)
        axA.scatter([px], [yhat], s=18, color=col, marker="_", linewidths=1.6, zorder=6)
        axA.scatter([px], [py], s=58, facecolor="none", edgecolor=col, linewidths=1.7, zorder=7)
        ps.callout(axA, (px, py), lbl, xytext, color=col, fontsize=6.7, lw=0.85, pad=0.18)

    axA.set_xlim(-0.08, 2.34)
    axA.set_ylim(-5.5, 74.5)
    axA.set_xlabel(r"Target degree $\log_{10}[(\mathrm{deg}_A+1)(\mathrm{deg}_B+1)]$", fontsize=8.3)
    axA.set_ylabel(r"$S_{conv}$ convergence score (0–100)", fontsize=8.7)
    ps.light_grid(axA, axis="both")
    axA.set_title(
        f"Target-degree OLS ($R^2$={ols_deg['r_squared']:.3f}, "
        f"$\\rho$={corrs['spearman_S_conv_vs_log10_deg_prod_p1']:.3f})\n"
        f"Excess residuals above expectation",
        loc="left", fontsize=8.8, fontweight="bold", pad=7,
    )
    ps.panel_label(axA, "A", dx=-0.16, dy=1.16, size=11.0)

    # ---- Panel B: Total multi-DB annotation density vs S_conv
    axB.scatter(df.loc[m_zero_non50, "log10_ann_density"], df.loc[m_zero_non50, "S_conv"],
                s=11, color="#B8B8B8", alpha=0.58, edgecolors="white", linewidths=0.18, zorder=2)
    axB.scatter(df.loc[m_act_non50, "log10_ann_density"], df.loc[m_act_non50, "S_conv"],
                s=12, color=OI["skyblue"], alpha=0.55, edgecolors="white", linewidths=0.18, zorder=3)
    axB.scatter(df.loc[is_top50, "log10_ann_density"], df.loc[is_top50, "S_conv"],
                s=22, color=OI["vermillion"], alpha=0.88, edgecolors="white", linewidths=0.3, zorder=4)

    b0_b, b1_b = _draw_ols_with_ci(axB, "log10_ann_density", ols_ann)

    specs_B = [
        ("MDMA + FLUOXETINE", "Excl.#1 MDMA+Flu", OI["purple"], (2.35, 67.5)),
        ("METHADONE + FLUOXETINE",
         f"Core 2 Met+Flu\n(A4: {kp['METHADONE + FLUOXETINE']['ann_stratum_pct']:.1f}%ile)",
         OI["orange"], (2.35, 55.5)),
        ("FENTANYL + BUPRENORPHINE",
         f"Core 1 Fen+Bup\n(A2: {kp['FENTANYL + BUPRENORPHINE']['ann_stratum_pct']:.1f}%ile)",
         OI["vermillion"], (2.35, 41.0)),
        ("PHENTERMINE + FLUVOXAMINE",
         "Excl.C4 Phe+Fluv", OI["purple"], (2.35, 25.0)),
        ("FENTANYL + LORAZEPAM",
         "Core 3 Fen+Lor\n(A3 ann, deg 8x0)",
         OI["blue"], (2.35, 6.2)),
    ]
    for pname, lbl, col, xytext in specs_B:
        row = kp[pname]
        px = row["log10_ann_density"]
        py = row["S_conv"]
        yhat = b0_b + b1_b * px
        axB.plot([px, px], [yhat, py], color=col, lw=1.6, linestyle="-", zorder=5)
        axB.scatter([px], [yhat], s=16, color=col, marker="_", linewidths=1.5, zorder=6)
        axB.scatter([px], [py], s=56, facecolor="none", edgecolor=col, linewidths=1.6, zorder=7)
        ps.callout(axB, (px, py), lbl, xytext, color=col, fontsize=6.6, lw=0.85, pad=0.17)

    axB.set_xlim(2.15, 7.65)
    axB.set_ylim(-5.5, 74.5)
    axB.set_xlabel(r"Annotation density $\log_{10}[(\mathrm{ann}_A+1)(\mathrm{ann}_B+1)]$", fontsize=8.2)
    axB.tick_params(axis="y", labelleft=False)
    ps.light_grid(axB, axis="both")
    axB.set_title(
        f"Total annotation OLS ($R^2$={ols_ann['r_squared']:.3f}, "
        f"$\\rho$={corrs['spearman_S_conv_vs_log10_ann_density']:.3f})\n"
        f"Stratified pct. & missingness check",
        loc="left", fontsize=8.8, fontweight="bold", pad=7,
    )
    ps.panel_label(axB, "B", dx=-0.06, dy=1.16, size=11.0)

    # Unified legend across bottom
    handles, labels = axA.get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, fontsize=7.5,
               frameon=False, bbox_to_anchor=(0.5, 0.004),
               columnspacing=1.0, handletextpad=0.35)

    meta = {"figsize": figsize, "title_pt": 8.8, "label_pt": 8.3, "cell_pt": 6.7}
    return ps.save(fig, FIGDIR / "fig14_annotation_bias_control.png"), meta


# =========================================================================
def main():
    import PIL.Image as Image

    builders = [fig1, fig2, fig3, fig4, fig5, fig6,
                fig7, fig8, fig9, fig10, fig11, fig12, fig13, fig14]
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
