"""Render the README map in QGIS with separate Alaska and Hawaii insets."""
import os
from pathlib import Path
from qgis.core import (QgsApplication, QgsMapSettings, QgsMapRendererSequentialJob,
                       QgsVectorLayer, QgsCoordinateReferenceSystem, QgsRectangle)
from qgis.PyQt.QtCore import QSize
from qgis.PyQt.QtGui import QImage, QPainter, QColor, QFont

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
root = Path(__file__).resolve().parents[1]
app = QgsApplication([], False)
app.initQgis()
image = QImage(1480, 900, QImage.Format_ARGB32)
image.fill(QColor('#f2f6fa'))
pen = QPainter(image)


def text(x, y, label, size, bold=False):
    font = QFont('DejaVu Sans')
    font.setPixelSize(size)
    font.setBold(bold)
    pen.setFont(font)
    pen.setPen(QColor('#122f48'))
    pen.drawText(x, y, label)


def panel(where, crs, rect, x, y, w, h):
    layer = QgsVectorLayer(str(root / 'gis/counties.gpkg') + '|layername=counties', 'States', 'ogr')
    layer.setSubsetString(where)
    settings = QgsMapSettings()
    settings.setDestinationCrs(QgsCoordinateReferenceSystem(crs))
    settings.setLayers([layer])
    settings.setBackgroundColor(QColor('#f2f6fa'))
    settings.setOutputSize(QSize(w, h))
    settings.setOutputDpi(128)
    settings.setExtent(QgsRectangle(*rect))
    job = QgsMapRendererSequentialJob(settings)
    job.start()
    job.waitForFinished()
    assert not job.errors()
    pen.drawImage(x, y, job.renderedImage())


panel("state NOT IN ('AK','HI')", 'EPSG:5070', (-2550000, 90000, 2340000, 3230000),
      12, 89, 1110, 740)
panel("state = 'AK'", 'EPSG:3338', (-2200000, 0, 1600000, 2490000), 1125, 357, 330, 222)
panel("state = 'HI'", 'EPSG:4326', (-161, 18.4, -154, 22.8), 1125, 624, 330, 206)
text(40, 58, 'County broadband subscriptions', 39, True)
text(1150, 72, 'Household share', 23, True)
layer = QgsVectorLayer(str(root / 'gis/counties.gpkg') + '|layername=counties', 'States', 'ogr')
for i, r in enumerate(layer.renderer().ranges()):
    pen.fillRect(1150, 100+i*41, 34, 24, r.symbol().color())
    text(1200, 120+i*41, r.label(), 20)
text(1150, 348, 'Alaska', 20, True)
text(1150, 616, 'Hawaii', 20, True)
text(40, 868, 'ACS 2020–2024  /  U.S. Census Bureau · B28002 · 2024 boundaries  /  Insets use different scales', 20)
pen.end()
assert image.save(str(root / 'docs/county-map.png'))
