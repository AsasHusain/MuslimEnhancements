# Ravi alternative master plan

A conceptual alternative to the RUDA scheme at Lahore, built around a Ravi National Park. It is not an official document. It makes no claim of hydraulic safety or flood capacity.

| Path | Contents |
|---|---|
| `Ravi_Master_Plan_A0.pdf` | Comprehensive plan, A0, 1:50,000 |
| `Ravi_Planning_Atlas_A1.pdf` | All 17 sheets, A1, bookmarked |
| `Ravi_Technical_Report.pdf` | Rationale, method, sources and limits |
| `sheets_pdf/`, `png_maps/` | Each sheet as PDF and PNG |
| `gis/` | GeoPackage (EPSG:32643), GeoJSON copies (WGS 84), area, water and QA tables |
| `scripts/`, `data/` | Processing code and derived base layers |

In the GeoPackage, layers starting `ref_` are reference data; the rest are proposals. PDF linework and text are vector; satellite backgrounds are embedded images.

## Rebuild

The scripts expect this layout: scripts in `src/`, inputs in `data/`, results in `out/` and `final/`, and a Python environment in `venv/` with `scripts/requirements.txt` installed. The raw downloads (about 2 GB) are not included; the `fetch_*` and `s2_fetch` scripts get them again. RUDA's source PDFs and maps must be downloaded from ruda.gov.pk into `docs/ruda/`.

Order: `fetch_overture`, `fetch_small`, `fetch_rasters`, `s2_fetch`, `flood_date`, `baseline`, `georef`, `chain`, `base2`, `river2026`, `built26`, `names`, `plan`, `eng`, `analysis`, `official_plan`, `render.sh 01 ... 17 A0`, `qa`, `export`, `report`.

`plan` recreates the plan file, so always run `eng`, `analysis` and `official_plan` after it. The full chain has been run step by step during the work, not from an empty folder in one pass.

## Data credits

© OpenStreetMap contributors (ODbL), via Overture Maps. Contains modified Copernicus Sentinel data 2018-2026. Copernicus GLO-30 DEM. ESA WorldCover 2021. EC JRC Global Surface Water. RUDA and ADB documents are cited in the report.
