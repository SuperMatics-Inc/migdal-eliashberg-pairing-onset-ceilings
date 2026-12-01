#!/usr/bin/env python3
"""Build the paper's schematic and certified C(lambda) figure."""

from __future__ import annotations

import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import numpy as np


FIGURES = Path(__file__).resolve().parent
REPO = FIGURES.parent.parent
DATA = REPO / "replay" / "C-LAMBDA" / "clambda_table.csv"
BLUE = "#0072B2"
ORANGE = "#E69F00"
GREEN = "#009E73"
INK = "#263238"
PALE_BLUE = "#EAF4F8"
PALE_ORANGE = "#FCF3E1"
PALE_GREEN = "#E9F4EF"


def make_schematic() -> None:
    fig, ax = plt.subplots(figsize=(6.3, 2.65))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    boxes = [
        (0.02, PALE_BLUE, BLUE, "MODEL", "reciprocal channels\nbounded spectra\nretarded glue"),
        (0.265, PALE_ORANGE, ORANGE, "GLUE MOMENT", "glue moment matrix\noperator norm $\\rho$\none edge inequality"),
        (0.51, PALE_GREEN, GREEN, "CERTIFIED CORE", "analytic reduction\nexact rational core\nindependent replay"),
        (0.755, "#F2F3F4", INK, "PAIRING CEILING", "$k_B T_{\\rm lin}<C\\sqrt{\\rho}$\nclass-specific bound\nnot exact $T_c$"),
    ]
    width, height, y = 0.21, 0.56, 0.31
    for x, face, edge, title, body in boxes:
        patch = FancyBboxPatch(
            (x, y), width, height,
            boxstyle="round,pad=0.012,rounding_size=0.018",
            facecolor=face, edgecolor=edge, linewidth=1.4,
        )
        ax.add_patch(patch)
        ax.text(x + width / 2, y + height - 0.12, title, ha="center", va="center",
                fontsize=7.6, fontweight="bold", color=edge)
        ax.text(x + width / 2, y + 0.16, body, ha="center", va="center",
                fontsize=7.6, color=INK, linespacing=1.3)

    for start, end in ((0.232, 0.263), (0.477, 0.508), (0.722, 0.753)):
        ax.add_patch(FancyArrowPatch((start, 0.64), (end, 0.64), arrowstyle="-|>",
                                     mutation_scale=10, color=INK, linewidth=1.0))
    ax.text(0.5, 0.11,
            "Scope: a linearized-onset bound, not an exact-Hamiltonian transition or measurement.",
            ha="center", va="center", fontsize=7.6, color=INK)
    fig.savefig(FIGURES / "overview-schematic.pdf", bbox_inches="tight")
    fig.savefig(FIGURES / "overview-schematic.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def make_coupling_plot() -> None:
    with DATA.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.DictReader(stream))

    lam = np.array([float(row["lambda"]) for row in rows])
    lo = np.array([float(row["C_lo"]) for row in rows])
    hi = np.array([float(row["C_hi"]) for row in rows])
    is_material = np.array([row["class"] == "material" for row in rows])
    cinf = 0.18272624777232952

    fig, ax = plt.subplots(figsize=(6.2, 3.8))
    for selected, color, label, marker in (
        (~is_material, BLUE, "grid couplings", "o"),
        (is_material, ORANGE, "literature couplings", "s"),
    ):
        center = (lo[selected] + hi[selected]) / 2
        errors = np.vstack((center - lo[selected], hi[selected] - center))
        ax.errorbar(lam[selected], center, yerr=errors, fmt=marker, color=color,
                    markerfacecolor=color, markeredgecolor="white", markeredgewidth=0.6,
                    markersize=5.4, capsize=2.5, elinewidth=1.0, linewidth=0,
                    label=label, zorder=3)
    ax.axhline(cinf, color=INK, linestyle="--", linewidth=1.25,
               label=r"scalar limit $C_\infty$")
    ax.set_xscale("log")
    ax.set_xlim(0.43, 11.5)
    ax.set_ylim(0.045, 0.192)
    ax.set_xlabel(r"coupling $\lambda$", labelpad=5)
    ax.set_ylabel(r"certified ceiling coefficient $C(\lambda)$", labelpad=5)
    ax.grid(True, which="major", axis="both", color="#D9DEE2", linewidth=0.65)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", labelsize=8)
    ax.legend(frameon=False, ncol=1, fontsize=8, loc="lower right")
    fig.tight_layout(pad=0.8)
    fig.savefig(FIGURES / "clambda-bound.pdf", bbox_inches="tight")
    fig.savefig(FIGURES / "clambda-bound.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    make_schematic()
    make_coupling_plot()
