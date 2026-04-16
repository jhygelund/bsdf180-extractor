"""
Parser for OPTIS/Ansys SPEOS .bsdf180 binary files.

The BSDF180 format stores two coated-surface sections (front 0-90 deg, back 0-90 deg).
Each section contains 4 data blocks of float64 values shaped [nAngles x nWavelengths]:
  - Reflection  S-polarization (%)
  - Reflection  P-polarization (%)
  - Transmission S-polarization (%)
  - Transmission P-polarization (%)
"""
import struct
import zlib

import numpy as np


def _decompress_at(data, offset):
    """Decompress a zlib stream starting at *offset* and return (bytes, consumed)."""
    d = zlib.decompressobj()
    result = d.decompress(data[offset:])
    consumed = len(data) - offset - len(d.unused_data)
    return result, consumed


def parse_bsdf180(filepath):
    """
    Parse a .bsdf180 file and return a list of surface dicts.

    Each dict contains:
        name         – str
        wavelengths  – 1-D ndarray (nm)
        angles       – 1-D ndarray (deg, 0-90)
        R_s, R_p     – 2-D ndarray [nAngles x nWavelengths] (%)
        T_s, T_p     – 2-D ndarray [nAngles x nWavelengths] (%)
    """
    with open(filepath, "rb") as f:
        data = f.read()

    marker = b"OPTIS - Coated surface file v2\x0a"
    offsets = []
    idx = 0
    while True:
        p = data.find(marker, idx)
        if p < 0:
            break
        offsets.append(p)
        idx = p + 1

    surfaces = []
    for hdr_offset in offsets:
        pos = hdr_offset + len(marker)

        # 4 x uint32 metadata
        pos += 16  # skip metadata

        # Name (zlib-compressed string)
        raw, consumed = _decompress_at(data, pos)
        pos += consumed
        name = raw.decode("ascii")

        # 4 x uint32: nAngles, nWavelengths, wavSize, wavCompressed
        nAngles, nWav, _, _ = struct.unpack_from("<4I", data, pos)
        pos += 16

        # Wavelengths array
        raw, consumed = _decompress_at(data, pos)
        pos += consumed
        wavelengths = np.frombuffer(raw, dtype="<f8").copy()

        # 2 x uint32: angSize, angCompressed  (skip)
        pos += 8

        # Angles array
        raw, consumed = _decompress_at(data, pos)
        pos += consumed
        angles = np.frombuffer(raw, dtype="<f8").copy()

        # 4 data blocks: R_s, R_p, T_s, T_p
        blocks = []
        for _ in range(4):
            pos += 8  # skip size/compressed header
            raw, consumed = _decompress_at(data, pos)
            pos += consumed
            blocks.append(
                np.frombuffer(raw, dtype="<f8").copy().reshape(nAngles, nWav)
            )

        surfaces.append(
            {
                "name": name,
                "wavelengths": wavelengths,
                "angles": angles,
                "R_s": blocks[0],
                "R_p": blocks[1],
                "T_s": blocks[2],
                "T_p": blocks[3],
            }
        )

    return surfaces


def combine_surfaces(surfaces):
    """
    Combine front (0-90 deg) and back (0-90 deg) surfaces into a single
    0-180 deg dataset.

    Returns (full_angles, wavelengths, T_s, T_p, T_avg) where each T array
    has shape [nAngles x nWavelengths].
    """
    front = surfaces[0]
    wavelengths = front["wavelengths"]
    angles_front = front["angles"]

    if len(surfaces) >= 2:
        back = surfaces[1]
        angles_back = 180.0 - back["angles"][::-1]
        full_angles = np.concatenate([angles_front, angles_back[1:]])
        T_s = np.concatenate([front["T_s"], back["T_s"][::-1][1:]], axis=0)
        T_p = np.concatenate([front["T_p"], back["T_p"][::-1][1:]], axis=0)
    else:
        full_angles = angles_front
        T_s = front["T_s"]
        T_p = front["T_p"]

    T_avg = (T_s + T_p) / 2.0
    return full_angles, wavelengths, T_s, T_p, T_avg
