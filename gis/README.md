# County and state GIS layers

Load [counties.gpkg](counties.gpkg) and choose the counties layer. It contains 3,144 county features in EPSG:4326 with the 2020–2024 survey fields, a five-class subscription style, priority scores and Gi* results. Regenerate with `python gis/counties.py` and `python gis/county_preview.py` in the QGIS environment. The continental preview uses EPSG:5070, Alaska uses EPSG:3338 and Hawaii uses EPSG:4326. County polygons are generalized for display. Values exactly on a class break can be styled differently by QGIS and the web legend.

## Historical state layer

Open [digital-divide.gpkg](digital-divide.gpkg) in QGIS and choose the **states** polygon layer. Its default style labels states by postal code and shades broadband shares using breaks at 85%, 87%, 89% and 91%. The lowest class includes 85%. Zoom to the contiguous states for detail. Alaska’s islands extend across the antimeridian, so the full layer extent spans most longitudes.

For other GIS software, load [states.geojson](../site/states.geojson). Both formats contain WGS 84 geographic coordinates (EPSG:4326). GeoJSON stores longitude first. The browser uses Leaflet’s Web Mercator view and a continuous color scale. The inset overview uses the separate preprojected Albers drawing and must never be used for geographic exports.

## Boundaries and indicators

[Generalized state polygons from PublicaMundi](https://github.com/PublicaMundi/MappingAPI/blob/master/data/geojson/us-states.json) were processed with GDAL to remove the density attribute, wrap the antimeridian, repair geometries and write RFC 7946 GeoJSON. These generalized boundaries support thematic maps only. Do not use them for precise borders, area calculations or address assignment.

The join uses two-character state FIPS codes and checks names. DC and Puerto Rico lack corresponding survey rows and are excluded. Each feature contains state name, postal code, FIPS and [11 measures](../src/geography.py). Fields ending in _pct use a 0–100 scale. income_usd is median household income in dollars. [Survey limitations](../docs/methodology.md) apply to every export.

## Rebuild

Run `python -m src.analysis` from the project root. To update the GeoPackage, run `python gis/build.py` with a QGIS Python interpreter and ogr2ogr on PATH. Tested with QGIS 3.40.6. Close open copies before rebuilding. Run `python -m unittest discover -s tests` to verify the layer attributes against the GeoJSON.

Render the README map with the same QGIS interpreter using `python gis/preview.py`. The contiguous states use EPSG:5070, Alaska uses EPSG:3338, and Hawaii uses EPSG:4326. The insets use independent scales.
