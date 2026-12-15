"""Unified publication figure style for Phase 4 (05_generate_figures.py).

Okabe-Ito colourblind-safe palette, clean sans-serif typography, no top/right
spines, 300 DPI export, bold panel labels (A, B, C) and helpers for direct,
non-overlapping numeric annotation.

Nothing in this module reads or hardcodes experimental numbers; it only styles.
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib import colors as mcolors
from matplotlib.colors import LinearSegmentedColormap

# --------------------------------------------------------------------------
# Okabe-Ito colourblind-safe palette (Okabe & Ito 2008)
# --------------------------------------------------------------------------
OKABE_ITO = {
    "black": "#000000",
    "orange": "#E69F00",
    "skyblue": "#56B4E9",
    "green": "#009E73",
    "yellow": "#F0E442",
    "blue": "#0072B2",
    "vermillion": "#D55E00",
    "purple": "#CC79A7",
    "grey": "#808080",
    "lightgrey": "#D9D9D9",
}

# Ordered cycle for categorical series (black first is reserved for text)
CYCLE = [
    OKABE_ITO["blue"],
    OKABE_ITO["vermillion"],
    OKABE_ITO["green"],
    OKABE_ITO["orange"],
    OKABE_ITO["purple"],
    OKABE_ITO["skyblue"],
    OKABE_ITO["yellow"],
    OKABE_ITO["grey"],
]

# Semantic roles used across figures
CLASS_COLORS = {
    "Strong": OKABE_ITO["vermillion"],
    "Moderate": OKABE_ITO["orange"],
    "Weak": OKABE_ITO["skyblue"],
    "Counterexample (Filtered Out)": OKABE_ITO["purple"],
    "Antagonistic/Mitigation": OKABE_ITO["blue"],
}

ROLE_COLORS = {
    "focus_pair_1": OKABE_ITO["vermillion"],
    "focus_pair_2": OKABE_ITO["orange"],
    "comparator_3": OKABE_ITO["blue"],
    "comparator_4": OKABE_ITO["purple"],
    "caveat_pk_pd_conflict": OKABE_ITO["green"],
}

TIER_COLORS = {
    "Tier 1": OKABE_ITO["black"],
    "Tier 2": OKABE_ITO["blue"],
    "Tier 3": OKABE_ITO["orange"],
    "Tier 4": OKABE_ITO["grey"],
}

# Visual grammar for the network figure (strictly enforced in legends)
TIER_LINESTYLE = {
    "Tier 1-2": "-",      # human direct / measured
    "Tier 3": (0, (5, 2)),   # rodent ortholog, dashed
    # round-capped 0.6-unit dashes read as true dots at lw 1.3-1.7, where the
    # old (1, 2) pattern still printed as a short dash and was confused with
    # the Tier-3 dashed style in Fig3
    "Tier 4": (0, (0.6, 2.6)),   # computational / pathway, dotted
}
CONVERGENCE_COLOR = OKABE_ITO["vermillion"]   # red: synergistic / convergent
MITIGATION_COLOR = OKABE_ITO["blue"]          # blue: antagonism / PK-sparing

# Sequential and diverging maps built from the palette (colourblind safe)
SEQ_BLUE = LinearSegmentedColormap.from_list(
    "oi_seq_blue", ["#FFFFFF", "#C9E3F2", "#7FC2E3", "#2E8FC0", OKABE_ITO["blue"]]
)
SEQ_ORANGE = LinearSegmentedColormap.from_list(
    "oi_seq_orange", ["#FFFFFF", "#FBE6C2", "#F3C170", OKABE_ITO["orange"], "#9C6B00"]
)
DIVERGING = LinearSegmentedColormap.from_list(
    "oi_div", [OKABE_ITO["blue"], "#9CC9E3", "#F7F7F7", "#F1BE86", OKABE_ITO["vermillion"]]
)

DPI = 300

_SANS = [
    "DejaVu Sans",
    "Arial",
    "Helvetica",
    "Liberation Sans",
    "sans-serif",
]


def apply_style() -> None:
    """Install the unified rcParams. Call once at the top of a figure script."""
    plt.rcdefaults()
    plt.rcParams.update(
        {
            # typography calibrated for native 6.7-7.0 in PDF column width (scale ~0.96-1.00)
            "font.family": "sans-serif",
            "font.sans-serif": _SANS,
            "mathtext.fontset": "dejavusans",
            "axes.unicode_minus": False,
            "font.size": 9.0,
            "axes.titlesize": 10.0,
            "axes.labelsize": 9.0,
            "xtick.labelsize": 8.8,
            "ytick.labelsize": 8.8,
            "legend.fontsize": 8.6,
            "figure.titlesize": 10.5,
            # spines / ticks
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.edgecolor": "#333333",
            "axes.linewidth": 0.8,
            "xtick.direction": "out",
            "ytick.direction": "out",
            "xtick.major.width": 0.8,
            "ytick.major.width": 0.8,
            "xtick.color": "#333333",
            "ytick.color": "#333333",
            # grid
            "axes.grid": False,
            "grid.color": "#DDDDDD",
            "grid.linewidth": 0.6,
            "grid.alpha": 1.0,
            # colour cycle
            "axes.prop_cycle": plt.cycler(color=CYCLE),
            # output
            "figure.dpi": 110,
            "savefig.dpi": DPI,
            "savefig.bbox": "standard",
            "savefig.facecolor": "white",
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "legend.frameon": False,
            "lines.linewidth": 1.4,
            "lines.markersize": 5.0,
            "patch.linewidth": 0.8,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
        }
    )


def panel_label(ax, letter: str, dx: float = -0.10, dy: float = 1.08, size: float = 11.0):
    """Bold panel label (A, B, C) in axes coordinates."""
    return ax.text(
        dx,
        dy,
        letter,
        transform=ax.transAxes,
        fontsize=size,
        fontweight="bold",
        va="top",
        ha="left",
        color="black",
        clip_on=False,
    )


def panel_label_fig(fig, x: float, y: float, letter: str, size: float = 11.0):
    """Bold panel label placed in figure coordinates (for gridspec blocks)."""
    return fig.text(x, y, letter, fontsize=size, fontweight="bold", va="top", ha="left")


def light_grid(ax, axis: str = "y"):
    ax.grid(True, axis=axis, color="#DDDDDD", linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)


def no_spines(ax, keep=()):
    for side in ("top", "right", "bottom", "left"):
        ax.spines[side].set_visible(side in keep)


def bar_value_labels(ax, bars, values, fmt="{:.2f}", pad_frac=0.012, inside_frac=0.55,
                     fontsize=7.6, color_inside="white", color_outside="black",
                     horizontal=False):
    """Direct numeric labels on bars.

    Labels go outside the bar end; if the bar is long enough that an outside
    label would leave the axes, the label flips inside the bar. This keeps
    labels from overlapping the axis frame or neighbouring text.
    """
    if horizontal:
        lo, hi = ax.get_xlim()
    else:
        lo, hi = ax.get_ylim()
    span = hi - lo
    out = []
    for bar, val in zip(bars, values):
        if val is None:
            continue
        txt = fmt.format(val)
        if horizontal:
            end = bar.get_width()
            y = bar.get_y() + bar.get_height() / 2
            if end >= lo + inside_frac * span:
                out.append(ax.text(end - pad_frac * span, y, txt, ha="right", va="center",
                                   fontsize=fontsize, color=color_inside, fontweight="normal"))
            else:
                out.append(ax.text(end + pad_frac * span, y, txt, ha="left", va="center",
                                   fontsize=fontsize, color=color_outside))
        else:
            end = bar.get_height()
            x = bar.get_x() + bar.get_width() / 2
            if end >= lo + inside_frac * span:
                out.append(ax.text(x, end - pad_frac * span, txt, ha="center", va="top",
                                   fontsize=fontsize, color=color_inside, fontweight="normal"))
            else:
                out.append(ax.text(x, end + pad_frac * span, txt, ha="center", va="bottom",
                                   fontsize=fontsize, color=color_outside))
    return out


def heatmap_cell_labels(ax, matrix, fmt="{:.0f}", fontsize=7.0, norm=None, cmap=None,
                        skip_nan=True, force_color=None):
    """Write each heatmap value inside its cell, choosing black/white text by
    the luminance of the cell colour so nothing becomes unreadable."""
    texts = []
    for i, row in enumerate(matrix):
        for j, val in enumerate(row):
            if val is None or (skip_nan and val != val):
                continue
            if force_color is not None:
                col = force_color
            elif norm is not None and cmap is not None:
                rgba = cmap(norm(val))
                lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
                col = "white" if lum < 0.55 else "black"
            else:
                col = "black"
            texts.append(
                ax.text(j, i, fmt.format(val), ha="center", va="center",
                        fontsize=fontsize, color=col)
            )
    return texts


def callout(ax, xy, text, xytext, color=None, fontsize=8.0, lw=0.9, pad=0.35):
    """Boxed callout with a thin arrow, used for highlighted data points."""
    color = color or OKABE_ITO["black"]
    return ax.annotate(
        text,
        xy=xy,
        xytext=xytext,
        fontsize=fontsize,
        color="black",
        ha="left",
        va="center",
        bbox=dict(boxstyle=f"round,pad={pad}", facecolor="white", edgecolor=color, linewidth=lw),
        arrowprops=dict(arrowstyle="-", color=color, linewidth=lw,
                        shrinkA=1, shrinkB=2, connectionstyle="arc3,rad=0.12"),
        zorder=6,
    )


def point_labels_no_overlap(ax, xs, ys, labels, fontsize=7.0, dx=0.06, min_dy=None,
                            color="black"):
    """Place short text labels next to scatter points, pushing each label down
    (in data units) until it no longer collides with a label already placed.
    Simple, deterministic, and enough for the handful of labelled genes."""
    ylo, yhi = ax.get_ylim()
    if min_dy is None:
        min_dy = (yhi - ylo) * 0.035
    placed = []
    texts = []
    order = sorted(range(len(xs)), key=lambda i: -ys[i])
    for i in order:
        x, y, lab = xs[i], ys[i], labels[i]
        ty = y
        while any(abs(ty - py) < min_dy and abs(x - px) < dx * 6 for px, py in placed):
            ty -= min_dy
        placed.append((x, ty))
        texts.append(
            ax.text(x + dx, ty, lab, fontsize=fontsize, va="center", ha="left",
                    color=color, zorder=6)
        )
    return texts


def legend_outside(ax, loc="upper center", ncol=4, y=-0.14, **kw):
    return ax.legend(loc=loc, bbox_to_anchor=(0.5, y), ncol=ncol,
                     frameon=False, handletextpad=0.6, columnspacing=1.4, **kw)


def save(fig, path, pad_inches=0.06):
    """Save at 300 DPI with a tight bounding box and minimal outer padding so
    the exported PNG width matches the target 6.7-7.0 in PDF column width."""
    fig.savefig(path, dpi=DPI, bbox_inches="tight", pad_inches=pad_inches,
                facecolor="white")
    plt.close(fig)
    return path


def darken(color, factor=0.75):
    r, g, b = mcolors.to_rgb(color)
    return (r * factor, g * factor, b * factor)
