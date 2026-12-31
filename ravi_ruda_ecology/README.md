# A living Ravi inside RUDA

A version of the project that accepts RUDA's channel, barrages and city, and works out how much river life can be kept.

- `A_Living_Ravi_Inside_RUDA.pdf`, `report.md`, `index.html`: the study
- `Objections_to_RUDA_Ravi_Plan.pdf`, `objections.md`, `objections.html`: the objections on their own
- `maps/`: six maps, full size. `images/`: the same maps for the web
- `fig/`: bank section, yearly calendar, habitat chart
- `gis/ruda_ecology.gpkg`: corrected RUDA zoning, river layout, measures, lines (EPSG:32643)
- `data/`: habitat areas, zoning correction, flow and flood screening
- `src/`: scripts. Run order: `ruda_fix`, `design`, `river10`, `links10`, `habitat3`, `river_calc`, `figs3`, `maps3`, `build`. They read source data and shared modules from the Revision 2 working folder, which is only partly in this repository, so they are a record of method and will not run from here alone.

Flood, depth and pond figures are screening estimates, not hydraulic modelling.
