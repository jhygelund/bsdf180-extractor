# bsdf180-extractor

Extract transmission and reflection data from Ansys SPEOS `.bsdf180` binary coating files.

The SPEOS BSDF viewer (`BSDF_BRDF_Anisotropic_Viewer.exe`) only shows one angle at a time. These scripts parse the binary format directly and export **full transmission vs. angle** data across all wavelengths to CSV, with optional plotting.

## What's in a .bsdf180 file?

Each `.bsdf180` file contains two coated-surface sections (front 0–90° and back 0–90°) that together cover 0–180° incidence. Each section stores four data blocks as `float64` arrays shaped `[nAngles × nWavelengths]`:

| Block | Description |
|-------|-------------|
| R_s   | Reflection, S-polarization (%) |
| R_p   | Reflection, P-polarization (%) |
| T_s   | Transmission, S-polarization (%) |
| T_p   | Transmission, P-polarization (%) |

The data satisfies `R + T = 100%` for each polarization at every angle/wavelength.

## Requirements

- Python 3.8+
- NumPy
- Matplotlib (for plotting only)

```bash
pip install numpy matplotlib
```

## Usage

### Extract to CSV

```bash
python extract_transmission.py coating.bsdf180
```

This produces two files:
- `coating_transmission_full.csv` — average transmission for all wavelengths
- `coating_transmission_summary.csv` — S-pol, P-pol, and average at selected wavelengths

Specify custom wavelengths:
```bash
python extract_transmission.py coating.bsdf180 --wavelengths 450,550,650
```

### Plot transmission vs. angle

```bash
python plot_transmission.py coating.bsdf180
python plot_transmission.py coating.bsdf180 --wavelengths 450,550,650,800 --show
```

Saves a PNG and optionally opens an interactive plot window.

### Use as a library

```python
from bsdf180_parser import parse_bsdf180, combine_surfaces

surfaces = parse_bsdf180("coating.bsdf180")
angles, wavelengths, T_s, T_p, T_avg = combine_surfaces(surfaces)

# T_avg is a 2-D array [nAngles x nWavelengths] in percent
```

## Example output

**TIR coating — transmission vs. angle at 450, 550, 650 nm:**

![Example plot](examples/TIR2.1_transmission_plot.png)

See [`examples/TIR2.1_transmission_summary.csv`](examples/TIR2.1_transmission_summary.csv) for sample CSV output.

## File format details

The `.bsdf180` binary format (header: `OPTIS - BSDF180 file v1`) uses zlib-compressed blocks:

```
"OPTIS - BSDF180 file v1\n"
<outer header bytes>
For each coated surface (typically 2):
    "OPTIS - Coated surface file v2\n"
    4 × uint32    metadata
    zlib          surface name (ASCII string)
    4 × uint32    nAngles, nWavelengths, wavBlockSize, wavCompressedSize
    zlib          wavelengths array (float64[nWavelengths])
    2 × uint32    angBlockSize, angCompressedSize
    zlib          angles array (float64[nAngles])
    For each of 4 data blocks (R_s, R_p, T_s, T_p):
        2 × uint32    blockSize, compressedSize
        zlib          data array (float64[nAngles × nWavelengths])
```

## License

MIT
