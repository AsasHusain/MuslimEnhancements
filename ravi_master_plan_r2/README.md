# Ravi master plan, Revision 2

An independent alternative to the RUDA scheme at Lahore. Five compact towns on higher ground, a national park along the river, and wastewater treatment first. It is not an official plan. **It makes no claim of flood safety.**

Revision 1 is unchanged in `../ravi_master_plan/`.

## Where things are

| Folder | Contents |
|---|---|
| `final/` | A0 plan, 35-sheet A1 atlas, nine-sheet comparison with RUDA, JPG of every sheet |
| `reports/` | Technical report, executive summary, conservation strategy, sanitation plan, registers |
| `models/` | Eight Excel workbooks with live formulas |
| `gis/` | GeoPackage (29 layers, EPSG:32643), GeoJSON copies (WGS 84), layer register |
| `config/` | Every threshold, price and assumption, with its source |
| `src/` | Fetching, analysis, drawing, reports, checks. Map styles are in `carto.py` and `palette.py` |
| `data/processed/` | Small result tables |
| `docs/` | Checksums and origin of every input file |
| `qa/` | Check results |

Raw and large processed data are not stored here. `docs/data_manifest.csv` lists each file.

## Rebuild

Needs Python 3.11 or later, LibreOffice, pandoc, poppler, and Node with Playwright. Use a work folder that holds this folder as `r2/`, the Revision 1 inputs as `data/` and `out/`, and a Python environment as `venv/`.

```
venv/bin/pip install -r r2/requirements.txt
venv/bin/python r2/src/fetch_buildings.py    # and the other fetch_*.py; the only steps that need internet
bash r2/run_analysis.sh all                  # flood, buildings, suitability, network, plan, models
venv/bin/python r2/src/neighbourhood.py
venv/bin/python r2/src/nbh_context.py
venv/bin/python r2/src/river_options.py
venv/bin/python r2/src/database.py
bash r2/run_atlas.sh                         # all sheets; or name some: run_atlas.sh 05 25A C3
venv/bin/python r2/src/sources.py
venv/bin/python r2/src/reports.py
venv/bin/python r2/src/package.py            # add a3 for half-size copies
venv/bin/python r2/src/qa.py                 # exits with an error if any check fails
```

Random draws use fixed seeds. The chain was run step by step from cached inputs. It has not been run from an empty folder, and Overture releases expire, so a fresh download may differ slightly.

To change an assumption, edit `config/*.yaml` and run again. In Excel, change a blue cell. The Monte Carlo rows are fixed values from Python and do not update in Excel.

## Data credits

© OpenStreetMap contributors (ODbL), via Overture Maps. Building footprints: OpenStreetMap, Google, Microsoft. Contains modified Copernicus Sentinel data 2018 to 2026. Copernicus GLO-30. ESA WorldCover 2021. EC JRC Global Surface Water. Landsat: USGS. Meta and CIESIN population grid. ISRIC SoilGrids. NASA POWER. RUDA documents are used for reference and comparison.
