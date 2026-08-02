"""Génère les figures du dépôt à partir des résultats de l'analyse causale."""
import json, pathlib
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

NAVY, BLUE, RED, GREEN, INK, MUTE, LINE = (
    "#1B3A63", "#2E6DA4", "#B03A2E", "#1E7B4F", "#3C4A57", "#7A8A99", "#D6E2EF")


def style(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(LINE)
    ax.tick_params(colors=MUTE, labelsize=10)
    ax.set_axisbelow(True)


# ---------------------------------------------------------------- forest plot
def forest():
    rows = [
        ("Comparaison brute (naïf)",            -2.0,  None,  None, RED),
        ("g-computation — GLM linéaire",       -22.8, -27.2, -17.9, GREEN),
        ("g-computation — quadratique",        -22.8, -27.2, -17.9, BLUE),
        ("IPW — score de propension",          -21.7,  None,  None, BLUE),
    ]
    fig, ax = plt.subplots(figsize=(9, 3.6))
    for i, (lab, est, lo, hi, col) in enumerate(rows):
        y = len(rows) - 1 - i
        if lo is not None:
            ax.plot([lo, hi], [y, y], color=col, lw=2.4, solid_capstyle="round", zorder=2)
            ax.plot([lo, lo], [y - .11, y + .11], color=col, lw=2.0)
            ax.plot([hi, hi], [y - .11, y + .11], color=col, lw=2.0)
        ax.scatter([est], [y], s=95, color=col, zorder=3, edgecolor="white", lw=1.4)
        txt = f"{est:+.1f}" + (f"  [{lo:+.1f} ; {hi:+.1f}]" if lo is not None else "")
        ax.text(1.5, y, txt, va="center", fontsize=10.5, color=INK)
    ax.axvline(0, color=MUTE, lw=1.1, ls="--", zorder=1)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=11, color=INK)
    ax.set_xlim(-31, 14)
    ax.set_xticks([-30, -25, -20, -15, -10, -5, 0])
    ax.set_xlabel("Effet sur la probabilité d'incident (points de pourcentage)",
                  fontsize=11, color=INK)
    ax.grid(axis="x", color="#EEF3F8", lw=.9)
    style(ax)
    fig.tight_layout()
    fig.savefig(FIG / "comparaison_estimateurs.png", dpi=200, facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------ love plot
def love():
    smd = {"Nombre de lits": 0.658, "Âge du bâtiment": 0.630,
           "Zone urbaine": 0.157, "Score de maintenance": -0.484}
    fig, ax = plt.subplots(figsize=(8, 3.1))
    labs = list(smd)[::-1]
    vals = [smd[k] for k in labs]
    ys = range(len(labs))
    ax.hlines(ys, 0, vals, color=NAVY, lw=1.4, alpha=.55)
    ax.scatter(vals, ys, s=90, color=[RED if abs(v) > .25 else "#9C6A12" for v in vals],
               zorder=3, edgecolor="white", lw=1.3)
    for t, c in ((0.1, MUTE), (-0.1, MUTE)):
        ax.axvline(t, color=c, lw=1.0, ls=":")
    ax.axvline(0, color=INK, lw=1.1)
    ax.set_yticks(list(ys)); ax.set_yticklabels(labs, fontsize=11, color=INK)
    ax.set_xlabel("Différence moyenne standardisée (traités − non traités)",
                  fontsize=11, color=INK)
    ax.set_xlim(-0.8, 0.8)
    ax.text(0.1, len(labs) - .35, " seuil ±0,10", fontsize=9.5, color=MUTE)
    ax.grid(axis="x", color="#EEF3F8", lw=.9)
    style(ax)
    fig.tight_layout()
    fig.savefig(FIG / "equilibre_covariables.png", dpi=200, facecolor="white")
    plt.close(fig)


# ------------------------------------------------------------------ waterfall
def waterfall():
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    bars = [("Risque si\naucun protocole", 42.3, RED),
            ("Effet causal\ndu protocole", -22.8, GREEN),
            ("Risque si\ntous équipés", 19.5, NAVY)]
    ax.bar(0, 42.3, color=RED, width=.58)
    ax.bar(1, 22.8, bottom=19.5, color=GREEN, width=.58)
    ax.bar(2, 19.5, color=NAVY, width=.58)
    ax.plot([0.29, 0.71], [42.3, 42.3], color=MUTE, lw=1.1, ls=":")
    ax.plot([1.29, 1.71], [19.5, 19.5], color=MUTE, lw=1.1, ls=":")
    for x, (lab, v, c) in enumerate(bars):
        y = 44.6 if x == 0 else (43.0 if x == 1 else 21.8)
        ax.text(x, y, f"{v:+.1f} pts" if x == 1 else f"{v:.1f} %",
                ha="center", fontsize=12.5, fontweight="bold", color=c)
    ax.set_xticks(range(3))
    ax.set_xticklabels([b[0] for b in bars], fontsize=10.5, color=INK)
    ax.set_ylabel("Probabilité d'incident incendie (%)", fontsize=11, color=INK)
    ax.set_ylim(0, 52)
    ax.grid(axis="y", color="#EEF3F8", lw=.9)
    style(ax)
    fig.tight_layout()
    fig.savefig(FIG / "effet_causal_waterfall.png", dpi=200, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    forest(); love(); waterfall()
    print("Figures écrites dans", FIG)
