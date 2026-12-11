""" My custom style for figures, plus some helper functions for axes, colour bars, and map frames. """

import math
from pathlib import Path

import matplotlib
import numpy as np
from matplotlib.cm import ScalarMappable
from matplotlib.colors import (BoundaryNorm, LinearSegmentedColormap,
                               ListedColormap)
from shapely.affinity import rotate

BG = "#FFFFFF"
STONE = "#DDD6CA"
NAVY = "#1e3765"
INK = "#162236"
SLATE = "#5A6477"
BODY = "#151516"
COOL = "#33547e"
GREEN = "#4c6a52"
RED = "#9C1F1F"
GOLD = "#A67C24"
RULE = "#bdb6aa"
NODATA = "#ecebe9"

NAVY_CMAP = LinearSegmentedColormap.from_list("paper_navy", ["#e3e7ef", "#b9c2d4", NAVY])
# Red for less walking than predicted, navy for more, near-white around zero
DIVERGING = LinearSegmentedColormap.from_list(
    "paper_diverging", [RED, "#e8a99a", "#ecebe9", "#b9c2d4", NAVY])

ROT_DEG = -18  # squares Toronto's street grid

matplotlib.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Lora", "DejaVu Serif", "Times New Roman"],
    "mathtext.fontset": "custom",
    "mathtext.rm": "Lora",
    "mathtext.it": "Lora:italic",
    "font.size": 8.5,
    "axes.titlesize": 8.5,
    "axes.labelsize": 8.5,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "legend.fontsize": 8,
    "text.color": BODY,
    "axes.labelcolor": BODY,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
    "axes.edgecolor": RULE,
    "axes.linewidth": 0.5,
    "axes.grid": False,
    "axes.spines.top": True,
    "axes.spines.right": True,
    "figure.facecolor": BG,
    "axes.facecolor": BG,
    "savefig.facecolor": BG,
    "savefig.dpi": 600,
    "hatch.linewidth": 0.3,
    "hatch.color": RULE,
})


def chart_axes(ax, grid="y"):
    """Keep only the left and bottom spines and draw a light grid behind the data."""
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=2.5, width=0.5)
    if grid:
        ax.grid(True, axis=grid, color=STONE, lw=0.5, alpha=0.8)
        ax.set_axisbelow(True)


def chart_title(ax, letter, text, pad=6):
    """Write a centred "(a) Title" above a chart."""
    ax.set_title(f"({letter}) {text}", loc="center", pad=pad, fontsize=8.5, color=BODY)


def classed(edges, cmap):
    """Return a colour map with one colour per class between the edges, and its norm. Values outside
    the edges take the colour of the end class."""
    n = len(edges) - 1
    return ListedColormap(cmap(np.linspace(0.0, 1.0, n))), BoundaryNorm(edges, n, clip=True)


def class_bar(fig, rect, cmap, norm, title, fmt="{:g}"):
    """Draw a flat legend bar of equal-width classes, labelled at the inner edges."""
    edges = norm.boundaries
    cax = fig.add_axes(rect)
    cb = fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal",
                      spacing="uniform", ticks=edges[1:-1])
    cb.ax.set_xticklabels([fmt.format(e).replace("-", "−") for e in edges[1:-1]], fontsize=7)
    cb.ax.tick_params(length=2)
    cb.outline.set_visible(False)
    cax.set_title(title, fontsize=7.5, pad=3)
    return cb


def save(fig, out, pad=0.04):
    """Write the figure as a PNG with a margin of pad inches."""
    out = Path(out).with_suffix(".png")
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, bbox_inches="tight", pad_inches=pad)


class CityFrame:
    """Rotate layers by ROT_DEG about the centroid of the zones so that every map stays registered.
    Layers must be in a metric CRS (the TTS zones are in UTM 17N)."""

    def __init__(self, zones):
        self.origin = zones.unary_union.centroid

    def gdf(self, g):
        """Return a copy of g with its geometry rotated into the map frame."""
        g = g.copy()
        g["geometry"] = g.geometry.apply(lambda s: rotate(s, ROT_DEG, origin=self.origin))
        return g

    @staticmethod
    def setup(ax, g, pad=0.01):
        """Fit the axes to g's extent with equal aspect and no axis lines."""
        x0, y0, x1, y1 = g.total_bounds
        px, py = pad * (x1 - x0), pad * (y1 - y0)
        ax.set_xlim(x0 - px, x1 + px)
        ax.set_ylim(y0 - py, y1 + py)
        ax.set_aspect("equal")
        ax.axis("off")


def north_arrow(ax, tip=(0.965, 0.93), size=11):
    """Draw a north arrow and its N tilted with the map, since true north turns by -ROT_DEG."""
    tilt = math.radians(-ROT_DEG)
    dx, dy = math.sin(tilt), math.cos(tilt)
    ax.annotate("", xy=tip, xycoords="axes fraction", xytext=(-size * dx, -size * dy),
                textcoords="offset points",
                arrowprops=dict(arrowstyle="-|>,head_length=0.5,head_width=0.3", color=BODY,
                                lw=1.1, mutation_scale=9, shrinkA=0, shrinkB=0), zorder=20)
    ax.annotate("N", xy=tip, xycoords="axes fraction", xytext=(-(size + 7) * dx, -(size + 7) * dy),
                textcoords="offset points", ha="center", va="center", fontsize=7.5,
                fontstyle="italic", rotation=ROT_DEG, color=BODY, zorder=20)


def scale_bar(ax, km=5, xy=(0.80, 0.07), fontsize=7.5):
    """Draw a scale bar in map metres, placed in axes fraction. Rotation keeps distances."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    bx, by = x0 + xy[0] * (x1 - x0), y0 + xy[1] * (y1 - y0)
    tick = 0.012 * (y1 - y0)
    ax.plot([bx, bx + km * 1000], [by, by], color=BODY, lw=1.4, solid_capstyle="butt", zorder=20)
    for xx in (bx, bx + km * 1000):
        ax.plot([xx, xx], [by - tick, by + tick], color=BODY, lw=0.9, zorder=20)
    ax.text(bx + km * 500, by + 2.2 * tick, f"{km:g} km", ha="center", va="bottom",
            fontsize=fontsize, color=BODY, zorder=20)
