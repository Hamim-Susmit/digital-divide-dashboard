# U.S. County Broadband Atlas

**[Explore the live map](https://hamim-susmit.github.io/digital-divide-dashboard/atlas/)** · [Analysis and limitations](docs/county-methods.md) · [County CSV](site/atlas/data/counties.csv) · [QGIS layer](https://github.com/Hamim-Susmit/digital-divide-dashboard/raw/refs/heads/main/gis/counties.gpkg) · [Power BI project](https://github.com/Hamim-Susmit/digital-divide-dashboard/raw/refs/heads/main/powerbi/Broadband.zip)

[![Spatial analysis and PostGIS](https://github.com/Hamim-Susmit/digital-divide-dashboard/actions/workflows/atlas.yml/badge.svg?branch=main)](https://github.com/Hamim-Susmit/digital-divide-dashboard/actions/workflows/atlas.yml)
[![Browser tests](https://github.com/Hamim-Susmit/digital-divide-dashboard/actions/workflows/check.yml/badge.svg?branch=main)](https://github.com/Hamim-Susmit/digital-divide-dashboard/actions/workflows/check.yml)

**Where should a broadband outreach team look first?** The answer changes when the goal shifts from finding the lowest subscription rates to reaching the most households. This project compares 3,144 counties and equivalents across three overlapping Census ACS five-year releases, with 9,432 county-period observations.

[![QGIS county map showing broadband adoption across the United States, including Alaska and Hawaii](docs/county-map.png)](https://hamim-susmit.github.io/digital-divide-dashboard/atlas/)

## What changes the decision

- **Geography.** In 2020–2024, adoption was 85.85% in mostly rural counties and 91.84% in mostly urban counties. Yet mostly urban counties accounted for 8.92 million of the 11.65 million households without a broadband subscription.
- **Income.** Adoption was 75.00% below $20,000 in household income and 93.03% at or above that threshold.
- **Location.** A spatial test identified 216 counties in low-adoption clusters. These counties contained 400,655 households without broadband, so a cluster-only strategy would overlook much of the nationwide gap.

| National screening strategy | Rural counties among 50 | Households without subscriptions in those counties |
| --- | ---: | ---: |
| Emphasize low adoption rates | 40 | 210,600 |
| Balance rates and counts | 30 | 270,192 |
| Emphasize household counts | 15 | 977,565 |

The count-first list includes 4.64 times as many households without broadband as the rate-first list. These are screening scenarios. Actual allocations need local evidence on availability, affordability, program costs and demand. Broadband includes cellular subscriptions. Overlapping survey windows cannot establish annual growth.

## Explore the evidence

1. Open the map and select **Households without broadband**. Compare Los Angeles County, CA with Washington County, MS. Switch to **Broadband subscriptions** to see why the ordering changes.
2. Filter by state and population group. Select a county to see all three estimates and approximate 90% margins. Search narrows the list only. The GeoJSON export follows the geographic filters and active layer.
3. Try **Adoption clusters** and the three priority layers. The [methods report](docs/county-methods.md) explains the 999-permutation Moran test, local Gi* adjustment, regression intervals, excluded counties and ranking sensitivity.

## Project guide

| Area | Implementation |
| --- | --- |
| [Census pipeline](atlas) | Python, GeoPandas, Shapely, weighted estimates, uncertainty, adjacency, SciPy and statsmodels |
| [Data and sources](site/atlas/data) | [Download manifest and hashes](site/atlas/data/sources.json), [three-period panel](site/atlas/data/panel.csv), [model output](site/atlas/data/summary.json) |
| [Spatial SQL](sql/counties.sql) | PostgreSQL, PostGIS, GiST index, adjacency, window functions, neighborhood comparisons and reconciliations |
| [Web atlas](site/atlas) | 16 interactive layers, searchable county profiles, offline map bundle and filtered GeoJSON |
| [QGIS](gis) | Styled GeoPackage, geographic coordinates and projected cartographic preview |
| [Power BI](powerbi) | Four report pages, Power Query imports, related tables and DAX measures. Desktop rendering remains unverified. |
| [Tests](tests) | Data and GIS consistency, Power BI bindings, HTTP routes, browser interactions and downloads |

## Run and reproduce

[Download the repository](https://github.com/Hamim-Susmit/digital-divide-dashboard/archive/refs/heads/main.zip), extract it and open **site/atlas/index.html** in a modern browser. All map data is bundled locally. For local HTTP serving use `python serve.py` and visit [the atlas](http://127.0.0.1:8000/atlas/).

From the repository root with Python 3.12 in a virtual environment, reproduce the county analysis from the included extracts.

```sh
python -m pip install -r atlas/requirements.txt
python atlas/analyze.py
python atlas/bundle.py
python -m unittest discover -s tests -v
```

To regenerate the extracts first, run `python atlas/sources.py` and `python atlas/prepare.py`. The [annual workflow](.github/workflows/refresh.yml) runs February 15 and saves a candidate release for review. Confirm survey definitions, geographic changes, missingness, period labels and benchmark totals before promoting new results. Update the report, tests, QGIS and map together.

To rebuild the database, use a fresh PostgreSQL database with permission to create PostGIS. Set your local PostgreSQL connection variables and run the following commands.

```sh
python atlas/stage.py > boundaries.csv
psql -f sql/counties.sql
```

To test both interfaces, install `requirements-dev.txt`, run `python -m playwright install chromium`, then run `python tests/browser.py` and `python tests/atlas_browser.py`. GitHub Actions also starts an isolated PostGIS service and checks the generated results. GitHub Pages publishes the site directory after the county workflow succeeds on main.

## Historical state archive

The [older state project](docs/methodology.md) remains available at site/states.html. Its survey year is unverified. Its data never feeds the Census county atlas. Run `python -m src.analysis` to rebuild only that archive.
