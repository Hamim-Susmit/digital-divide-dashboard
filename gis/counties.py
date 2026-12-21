"""Create and style a county GeoPackage with QGIS and GDAL."""
import csv
import json
import os
import subprocess
import tempfile
from pathlib import Path

from qgis.core import (QgsApplication, QgsFillSymbol, QgsGraduatedSymbolRenderer,
                       QgsRendererRange, QgsVectorLayer)

root = Path(__file__).resolve().parents[1]
data = root / 'site/atlas/data'
target = root / 'gis/counties.gpkg'
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
app = QgsApplication([], False)
app.initQgis()
with (data / 'counties.csv').open() as stream:
    rows = {r['fips']:r for r in csv.DictReader(stream)}
geo = json.loads((data / 'boundaries.geojson').read_text())
strings = {'fips','county','state','cluster','group','reliable_screen'}
for feature in geo['features']:
    r = rows.pop(feature['properties']['GEOID'])
    feature['properties'] = {k:v if k in strings else float(v) if v else None for k,v in r.items()}
assert not rows
with tempfile.TemporaryDirectory(dir=target.parent) as folder:
    temp = Path(folder)
    source = temp / 'map.geojson'
    source.write_text(json.dumps(geo))
    path = temp / 'county.gpkg'
    subprocess.run(['ogr2ogr','-f','GPKG',str(path),str(source),'-makevalid','-nlt','MULTIPOLYGON',
                    '-nln','counties','-a_srs','EPSG:4326'],check=True)
    layer = QgsVectorLayer(str(path)+'|layername=counties','Counties','ogr')
    assert layer.featureCount()==3144 and layer.crs().authid()=='EPSG:4326'
    assert all(f.geometry().isGeosValid() and not f.geometry().isEmpty() for f in layer.getFeatures())
    cuts = [0,75,80,85,90,100]
    colors = ['#fee3bc','#f6b26c','#e88858','#45a59e','#00675f']
    ranges = []
    for low, high, color in zip(cuts,cuts[1:],colors):
        symbol = QgsFillSymbol.createSimple({'color':color,'outline_color':'#ffffff','outline_width':'0.045'})
        ranges.append(QgsRendererRange(low,high,symbol,f'>{low} to {high}%' if low else 'Up to 75%'))
    layer.setRenderer(QgsGraduatedSymbolRenderer('rate',ranges))
    layer.saveStyleToDatabase('Broadband','ACS 2020–2024 household subscriptions',True,'')
    del layer
    path.replace(target)
check=QgsVectorLayer(str(target)+'|layername=counties','Verify','ogr')
assert check.renderer().type()=='graduatedSymbol' and len(check.renderer().ranges())==5
assert sum(f['gap'] for f in check.getFeatures())==11654423
print('County geometry, default style and household totals verified.')
