"""Convert GeoJSON to a portable CSV stream for psql COPY."""
import csv
import json
import sys
from pathlib import Path

doc = json.loads(Path('site/atlas/data/boundaries.geojson').read_text())
writer = csv.writer(sys.stdout)
for feature in doc['features']:
    writer.writerow([feature['properties']['GEOID'],json.dumps(feature['geometry'])])
