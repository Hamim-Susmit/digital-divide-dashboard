"""Run with a QGIS Python interpreter after rebuilding site/states.geojson."""
import os
import subprocess
from pathlib import Path
from qgis.core import (QgsApplication, QgsVectorLayer, QgsFillSymbol, QgsRendererRange,
                       QgsGraduatedSymbolRenderer, QgsPalLayerSettings,
                       QgsVectorLayerSimpleLabeling, QgsTextFormat, QgsTextBufferSettings)
from qgis.PyQt.QtGui import QColor

ROOT = Path(__file__).resolve().parents[1]
target = ROOT / 'gis/digital-divide.gpkg'
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
app = QgsApplication([], False)
app.initQgis()
staging = target.with_name('build.tmp.gpkg')
if staging.exists():
    staging.unlink()
subprocess.run(['ogr2ogr', '-f', 'GPKG', str(staging), str(ROOT / 'site/states.geojson'),
                '-nln', 'states', '-nlt', 'MULTIPOLYGON', '-a_srs', 'EPSG:4326'], check=True)
layer = QgsVectorLayer(str(staging) + '|layername=states', 'Household broadband', 'ogr')
assert layer.featureCount() == 50 and layer.crs().authid() == 'EPSG:4326'
assert all(f.geometry().isGeosValid() and not f.geometry().isEmpty() for f in layer.getFeatures())
cuts = [0, 85, 87, 89, 91, 100]
colors = ['#eff3ff', '#bdd7e7', '#6baed6', '#3182bd', '#08519c']
ranges = []
for low, high, color in zip(cuts, cuts[1:], colors):
    symbol = QgsFillSymbol.createSimple({'color': color, 'outline_color': '#506775',
                                         'outline_width': '0.14'})
    label = f'Over {low}% to {high}%' if low else 'Up to 85%'
    ranges.append(QgsRendererRange(low, high, symbol, label))
layer.setRenderer(QgsGraduatedSymbolRenderer('broadband_pct', ranges))
settings = QgsPalLayerSettings()
settings.fieldName = 'postal'
fmt = QgsTextFormat()
fmt.setSize(9)
fmt.setColor(QColor('#102f40'))
buffer = QgsTextBufferSettings()
buffer.setEnabled(True)
buffer.setSize(0.6)
fmt.setBuffer(buffer)
settings.setFormat(fmt)
layer.setLabeling(QgsVectorLayerSimpleLabeling(settings))
layer.setLabelsEnabled(True)
layer.saveStyleToDatabase('Broadband', 'Households with broadband (%), survey year unverified', True, '')
check = QgsVectorLayer(str(staging) + '|layername=states', 'Verify', 'ogr')
assert check.renderer().type() == 'graduatedSymbol' and check.labelsEnabled()
assert len(check.renderer().ranges()) == 5
del layer, check
staging.replace(target)
print('Verified 50 valid state geometries, EPSG:4326, labels and five classes.')
