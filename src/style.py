"""One plotting style for every figure so the report looks consistent."""
import matplotlib.pyplot as plt

# Colour-blind-safe categorical palette (Okabe-Ito order, without yellow on white)
PALETTE = ["#0072B2", "#D55E00", "#009E73", "#CC79A7", "#56B4E9", "#E69F00", "#000000"]


def apply_style():
    plt.rcParams.update({
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "legend.fontsize": 8,
        "savefig.bbox": "tight",
    })
