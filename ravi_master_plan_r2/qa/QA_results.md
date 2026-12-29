# Automated checks

43 of 43 pass.

| Group | Check | Result | Value |
|---|---|---|---|
| 1 Geometry | All features valid | pass | {} |
| 1 Geometry | All layers EPSG:32643 | pass | 29 |
| 1 Geometry | Plan layers inside the study frame | pass |  |
| 2 Land budget | Zones do not overlap, m2 | pass | 0.0 |
| 2 Land budget | No gaps inside the plan, m2 | pass | 378 |
| 2 Land budget | Stated acres match geometry | pass | 0.05 |
| 2 Land budget | New town land equals scenario F | pass | 18412.8 |
| 2 Land budget | Park total equals its zones | pass | 32977.1 |
| 2 Land budget | Park core = park less farmland and treatment wetland | pass |  |
| 3 Conflicts | New town land in the confirmed extent, acres | pass | 0.0 |
| 3 Conflicts | New town land in the screening extent, acres | pass | 0.84 |
| 3 Conflicts | New town land in the park, acres | pass |  |
| 3 Conflicts | Strict reserves inside the park, acres outside | pass | 0.0 |
| 3 Conflicts | River works do not cross treatment sites, m | pass | {} |
| 3 Conflicts | Trails do not cross treatment sites, m | pass | 15 |
| 3 Conflicts | Setbacks through settlement disclosed (limit L09), km | pass | 7.6 |
| 3 Conflicts | Transit follows mapped roads or track, largest gap m | pass | 1.9 |
| 4 Provenance | Every layer has source, date, status, confidence | pass | [] |
| 4 Provenance | Only five status values used | pass | set() |
| 4 Provenance | No empty provenance fields | pass | [] |
| 4 Provenance | Every layer in the register | pass | set() |
| 5 Workbooks | No formula errors in eight workbooks | pass | [] |
| 5 Workbooks | Live formulas | pass | 30440 |
| 5 Workbooks | Independent recalculation agrees with Python | pass | errors 0 largest relative difference LibreOffice vs Python 4.6629367034256575e-15 |
| 5 Workbooks | Homes agree: workbook and scenarios | pass | 463664 |
| 5 Workbooks | Finance value agrees: workbook and Python | pass | -397.8 |
| 5 Workbooks | Monte Carlo and break-even runs present | pass |  |
| 6 Consistency | Every sheet present | pass | 50 |
| 6 Consistency | All 31 zone areas on sheet_10 | pass | [] |
| 6 Consistency | All 31 zone areas on A0_master_plan | pass | [] |
| 6 Consistency | Same homes (463,700) in 3 documents | pass | [] |
| 6 Consistency | Same RUDA homes (1,489,000) in 3 documents | pass | [] |
| 6 Consistency | Same park acres (32,977) in 2 documents | pass | [] |
| 6 Consistency | Same RUDA screening acres (14,900) in 3 documents | pass | [] |
| 6 Consistency | Same public money, F (398) in 3 documents | pass | [] |
| 6 Consistency | Same capital, F (1,547) in 3 documents | pass | [] |
| 6 Consistency | Every sheet has sources and the no-safety statement | pass | [] |
| 6 Consistency | OpenStreetMap credited where Overture is used | pass |  |
| 6 Consistency | No leftover code text | pass | [] |
| 6 Consistency | No sheet claims flood safety | pass | ['Executive_Summary', 'Technical_Report'] |
| 7 Print | Page sizes A1 and A0 | pass | {} |
| 8 Exports | GeoJSON files open and sit at Lahore | pass | 14 |
| 8 Exports | Drawing and model code needs no internet | pass |  |
