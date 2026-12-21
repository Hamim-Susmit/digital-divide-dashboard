# U.S. Digital Divide GIS Dashboard

[![Dashboard checks](https://github.com/Hamim-Susmit/digital-divide-dashboard/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/Hamim-Susmit/digital-divide-dashboard/actions/workflows/check.yml)

Compare household broadband adoption across 50 states and explore how it varies with income, education and poverty. The dashboard includes an interactive map, searchable rankings and side-by-side comparisons across 11 indicators.

**GIS downloads** · [Styled QGIS GeoPackage](https://github.com/Hamim-Susmit/digital-divide-dashboard/raw/refs/heads/main/gis/digital-divide.gpkg) · [GeoJSON map](site/states.geojson) · [Coordinate systems and data sources](gis/README.md)

Pan and zoom the offline Leaflet map, switch to Alaska or Hawaii, or open the inset overview. Select states and choose **Zoom to selection** or **Export GeoJSON**. With no selection, the export includes all 50 states.

**[Download the project](https://github.com/Hamim-Susmit/digital-divide-dashboard/archive/refs/heads/main.zip)** · [View all rankings](site/rankings.csv) · [Read the methodology](docs/methodology.md) · [Inspect the SQL](sql/rankings.sql)

![QGIS map of household broadband shares across 50 states](docs/gis-map.png)

[Compare the highest and lowest state shares](docs/broadband.svg)

## What the data shows

Washington and Mississippi differ by **11.07 percentage points**. Mississippi, New Mexico and West Virginia have the lowest recorded shares. A useful next step is to compare service availability and subscription prices within those states before deciding where to invest.

States with higher median household income tend to have higher broadband adoption (Pearson r = 0.866). These figures describe the repository snapshot. **The survey year and original definitions remain unverified.** The analysis excludes a questionable school enrollment measure and gives every state equal weight.

## Open the dashboard

Extract the ZIP and open **site/index.html** in a browser. Keep the site folder intact. The dashboard runs offline without an installation or API key.

1. Switch indicators to recolor the map and update rankings.
2. Select states on the map or search by name or postal code. Compare two to six states on the chart, or use the table for larger selections.
3. Download the broadband CSV for Excel or another analysis tool. The export covers all 50 states regardless of the active filter.

## Reproduce the analysis

From the repository root, run these commands with Python 3.10 or newer. Python and SQLite handle validation, aggregation and ranking. The dashboard uses HTML, CSS, JavaScript and local TopoJSON geometry.

```sh
python -m src.analysis
python -m unittest discover -s tests -v
python serve.py
```

The optional server binds to [127.0.0.1:8000](http://127.0.0.1:8000) and serves only the site directory. Stop it with Ctrl+C.

| Location | Purpose |
| --- | --- |
| [gis](gis) | Styled QGIS GeoPackage and layer builder |
| [data/raw](data/raw) | Original CSV and state boundaries |
| [src](src) | Data validation, analysis, chart generation and HTML template |
| [sql](sql) | SQLite window functions for ranks and median gaps |
| [site](site) | Offline dashboard, browser assets and CSV export |
| [docs](docs) | Methodology and generated chart |
| [tests](tests) | Data, server and desktop/mobile browser tests |
| [CI workflow](.github/workflows/check.yml) | Rebuild checks, regression tests and screenshots |

## Development

Edit the template in src and the styles or JavaScript in site/assets. Regenerate site/index.html, site/states.geojson, site/rankings.csv and docs/broadband.svg with the analysis command. Commit generated changes alongside the source edits.

For the optional browser tests, run the following in a virtual environment.

```sh
python -m pip install -r requirements-dev.txt
python -m playwright install chromium
python tests/browser.py
```

Use a short-lived branch from main for each change. Open a pull request, review the generated differences and merge after checks pass. Remove the merged branch when its work is complete.
