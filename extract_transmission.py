"""
Extract transmission vs. angle from OPTIS/SPEOS .bsdf180 files to CSV.

Usage:
    python extract_transmission.py <file.bsdf180> [--wavelengths 450,550,650]

Outputs:
    <basename>_transmission_full.csv    – T_avg for all wavelengths
    <basename>_transmission_summary.csv – T_s, T_p, T_avg at selected wavelengths
"""
import argparse
import os
import sys

import numpy as np

from bsdf180_parser import parse_bsdf180, combine_surfaces

DEFAULT_WAVELENGTHS = [420, 450, 500, 532, 550, 589, 632, 700, 800, 1000, 1550]


def main():
    parser = argparse.ArgumentParser(
        description="Extract transmission vs. angle from .bsdf180 files to CSV."
    )
    parser.add_argument("bsdf_file", help="Path to .bsdf180 file")
    parser.add_argument(
        "--wavelengths",
        type=str,
        default=None,
        help="Comma-separated wavelengths of interest in nm (default: common set)",
    )
    args = parser.parse_args()

    wl_interest = DEFAULT_WAVELENGTHS
    if args.wavelengths:
        wl_interest = [float(w) for w in args.wavelengths.split(",")]

    filepath = os.path.abspath(args.bsdf_file)
    basename = os.path.splitext(os.path.basename(filepath))[0]

    print(f"Parsing {os.path.basename(filepath)} ...")
    surfaces = parse_bsdf180(filepath)
    print(f"  Found {len(surfaces)} surface section(s)")

    full_angles, wavelengths, T_s, T_p, T_avg = combine_surfaces(surfaces)
    nA, nW = T_avg.shape
    print(f"  Angles: {full_angles[0]:.1f} - {full_angles[-1]:.1f} deg ({nA} points)")
    print(f"  Wavelengths: {wavelengths[0]:.1f} - {wavelengths[-1]:.1f} nm ({nW} points)")

    # ── Full data CSV ──────────────────────────────────────────────────────────
    full_csv = f"{basename}_transmission_full.csv"
    print(f"\nWriting {full_csv} ...")
    with open(full_csv, "w") as f:
        f.write("Angle(deg)")
        for w in wavelengths:
            f.write(f",T_avg_{w:.2f}nm(%)")
        f.write("\n")
        for ai in range(nA):
            f.write(f"{full_angles[ai]:.1f}")
            for wi in range(nW):
                f.write(f",{T_avg[ai, wi]:.6f}")
            f.write("\n")
    print(f"  -> {nA} angles x {nW} wavelengths")

    # ── Summary CSV ────────────────────────────────────────────────────────────
    sel_indices = []
    sel_wavelengths = []
    for target in wl_interest:
        if target < wavelengths[0] or target > wavelengths[-1]:
            continue
        idx = np.argmin(np.abs(wavelengths - target))
        sel_indices.append(idx)
        sel_wavelengths.append(wavelengths[idx])

    summary_csv = f"{basename}_transmission_summary.csv"
    print(f"Writing {summary_csv} ...")
    with open(summary_csv, "w") as f:
        f.write("Angle(deg)")
        for w in sel_wavelengths:
            f.write(f",T_s_{w:.1f}nm(%),T_p_{w:.1f}nm(%),T_avg_{w:.1f}nm(%)")
        f.write("\n")
        for ai in range(nA):
            f.write(f"{full_angles[ai]:.1f}")
            for wi in sel_indices:
                f.write(f",{T_s[ai, wi]:.6f},{T_p[ai, wi]:.6f},{T_avg[ai, wi]:.6f}")
            f.write("\n")
    print(f"  -> {nA} angles x {len(sel_wavelengths)} wavelengths (S, P, avg)")

    # ── Console preview ────────────────────────────────────────────────────────
    print(f'\n{"Angle":>8s}', end="")
    for w in sel_wavelengths:
        print(f"  {w:7.1f}nm", end="")
    print()
    print("-" * (8 + len(sel_wavelengths) * 10))
    for ai in range(0, nA, max(1, nA // 36)):
        print(f"{full_angles[ai]:8.1f}", end="")
        for wi in sel_indices:
            print(f"  {T_avg[ai, wi]:8.3f}", end="")
        print()

    print(f"\nDone. Created: {full_csv}, {summary_csv}")


if __name__ == "__main__":
    main()
