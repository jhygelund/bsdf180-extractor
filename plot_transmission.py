"""
Plot transmission vs. angle from OPTIS/SPEOS .bsdf180 files.

Usage:
    python plot_transmission.py <file.bsdf180> [--wavelengths 450,550,650] [--show]

Saves: <basename>_transmission_plot.png
"""
import argparse
import os
import sys

import numpy as np
import matplotlib.pyplot as plt

from bsdf180_parser import parse_bsdf180, combine_surfaces

DEFAULT_PLOT_WAVELENGTHS = [450, 550, 650]
COLORS = [
    "#1f77b4", "#2ca02c", "#d62728", "#9467bd", "#ff7f0e",
    "#8c564b", "#e377c2", "#7f7f7f", "#bcbd22", "#17becf",
]


def main():
    parser = argparse.ArgumentParser(
        description="Plot transmission vs. angle from .bsdf180 files."
    )
    parser.add_argument("bsdf_file", help="Path to .bsdf180 file")
    parser.add_argument(
        "--wavelengths",
        type=str,
        default=None,
        help="Comma-separated wavelengths to plot in nm (default: 450,550,650)",
    )
    parser.add_argument(
        "--show", action="store_true", help="Show interactive plot window"
    )
    args = parser.parse_args()

    wl_targets = DEFAULT_PLOT_WAVELENGTHS
    if args.wavelengths:
        wl_targets = [float(w) for w in args.wavelengths.split(",")]

    filepath = os.path.abspath(args.bsdf_file)
    basename = os.path.splitext(os.path.basename(filepath))[0]

    surfaces = parse_bsdf180(filepath)
    full_angles, wavelengths, T_s, T_p, T_avg = combine_surfaces(surfaces)

    fig, ax = plt.subplots(figsize=(10, 6))
    for i, wl_target in enumerate(wl_targets):
        wi = np.argmin(np.abs(wavelengths - wl_target))
        wl_actual = wavelengths[wi]
        color = COLORS[i % len(COLORS)]
        ax.plot(
            full_angles, T_avg[:, wi],
            color=color, linewidth=1.8, label=f"{wl_actual:.0f} nm",
        )

    ax.set_xlabel("Angle of Incidence (deg)", fontsize=12)
    ax.set_ylabel("Transmission (%)", fontsize=12)
    ax.set_title(f"Transmission vs. Angle \u2014 {basename}", fontsize=13)
    ax.set_xlim(0, 180)
    ax.set_ylim(-2, 105)
    ax.set_xticks(range(0, 181, 15))
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()

    out_png = f"{basename}_transmission_plot.png"
    fig.savefig(out_png, dpi=150)
    print(f"Saved {out_png}")

    if args.show:
        plt.show()
    else:
        plt.close(fig)


if __name__ == "__main__":
    main()
