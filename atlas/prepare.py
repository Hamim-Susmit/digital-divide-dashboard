"""Extract an auditable county panel and topology from Census files."""
import csv
import json
import shutil
from pathlib import Path

import geopandas as gpd
import openpyxl
import pandas as pd
from sources import CACHE, ROOT, YEARS

OUT = ROOT / 'site/atlas/data'


def table(name, fields):
    path = CACHE / (name + '.dat')
    result = {}
    with path.open(encoding='latin1') as f:
        header = next(f).strip().split('|')
        indexes = [header.index(header[1].split('_')[0] + '_' + key) for key in fields]
        for line in f:
            if not line.startswith('0500000US'):
                continue
            cells = line.strip('\r\n').split('|')
            code = cells[0][-5:]
            if int(code[:2]) > 56:
                continue
            if code in result:
                raise ValueError('Repeated geography ' + code)
            result[code] = [int(cells[i]) if cells[i].isdigit() else None for i in indexes]
    print(name, len(result), flush=True)
    return pd.DataFrame.from_dict(result, orient='index', columns=list(fields.values()))


def rural():
    book = openpyxl.load_workbook(CACHE / 'urban.xlsx', read_only=True, data_only=True)
    rows = book.active.iter_rows(values_only=True)
    header = next(rows)
    idx = header.index('POPPCT_RUR')
    values = {str(r[0]).zfill(2)+str(r[1]).zfill(3):r[idx] for r in rows if r[0] is not None}
    return pd.Series(values, name='rural_share', dtype=float) * 100


def prepare():
    OUT.mkdir(exist_ok=True, parents=True)
    geo = gpd.read_file(CACHE / 'counties.zip').to_crs(4326)
    geo = geo[geo.STATEFP.astype(int) <= 56].set_index('GEOID').sort_index()
    print(geo.columns, len(geo), flush=True)
    assert geo.index.is_unique and len(geo) > 3100
    geo.geometry = geo.geometry.make_valid()
    assert geo.geometry.is_valid.all() and not geo.geometry.is_empty.any()
    geo[['geometry']].to_file(OUT / 'boundaries.geojson', driver='GeoJSON', index=True,
                              layer_options={'COORDINATE_PRECISION':'6','RFC7946':'YES'})
    # Both Python and PostGIS must use the same serialized boundary precision.
    published = gpd.read_file(OUT / 'boundaries.geojson').set_index('GEOID').sort_index()
    assert published.index.equals(geo.index) and published.geometry.is_valid.all()
    a, b = published.sindex.query(published.geometry, predicate='touches')
    edges = sorted((geo.index[i],geo.index[j]) for i,j in zip(a,b) if i < j)
    assert len(edges) > 6000
    with (OUT / 'neighbors.csv').open('w') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(['a','b'])
        writer.writerows(edges)
    context = geo[['STUSPS','NAMELSAD']].rename(columns={'STUSPS':'state','NAMELSAD':'county'})
    context = context.join(rural())
    for name, fields in [
        ('b19013', {'E001':'income'}),
        ('b17001', {'E001':'poverty_base','E002':'poor'}),
        ('b15003', {'E001':'adults', 'E022':'ba','E023':'ma','E024':'professional','E025':'phd'}),
        ('b28001', {'E001':'device_base','E011':'no_computer'}),
        ('b28004', {'E002':'hh_under10','E004':'bb_under10','E006':'hh_10_20','E008':'bb_10_20'})]:
        extra = table(name, fields)
        assert set(extra.index) == set(context.index), name
        context = context.join(extra)
    context.index.name = 'fips'
    context.round(5).to_csv(OUT / 'context.csv')
    dfs = []
    for year in YEARS:
        df = table(str(year), {'E001':'households','M001':'hh_moe','E004':'subscribers',
                               'M004':'bb_moe','E013':'no_internet','E006':'cell_only'})
        print('Boundary mismatch', year, sorted(set(df.index)^set(geo.index))[:25])
        assert set(df.index) == set(geo.index)
        df['year'] = year
        df.index.name = 'fips'
        dfs.append(df)
    pd.concat(dfs).sort_index(kind='stable').to_csv(OUT/'survey.csv')
    shutil.copyfile(CACHE/'sources.json', OUT/'sources.json')
    print('Unmatched rural codes', context.index[context.rural_share.isna()].tolist()[:20])
    print(context.isna().sum(), len(edges))


if __name__ == '__main__':
    prepare()
