"""Join generalized WGS84 polygons to validated survey rows using state FIPS."""
import json

COLUMNS = ('broadband_pct', 'income_usd', 'poverty_pct', 'bachelors_pct',
           'smartphone_only_pct', 'no_computer_pct', 'home_internet_pct',
           'no_diploma_pct', 'child_no_internet_pct', 'unemployed_pct', 'assistance_pct')


def join_states(boundaries, data):
    remaining = set(data)
    features = []
    for feature in boundaries['features']:
        code = feature['id']
        if code in ('11', '72'):  # DC and Puerto Rico are outside this sample.
            continue
        if code not in remaining or feature['properties']['name'] != data[code]['name']:
            raise ValueError(f'Unmatched or repeated boundary {code}')
        remaining.remove(code)
        state = data[code]
        attributes = dict(zip(COLUMNS, state['values'], strict=True))
        properties = dict(state=state['name'], postal=state['code'], fips=code, **attributes)
        features.append(dict(type='Feature', id=code, properties=properties,
                             geometry=feature['geometry']))
    if remaining:
        raise ValueError(f'Missing boundaries {sorted(remaining)}')
    return dict(type='FeatureCollection', features=features)


def export(root, data):
    boundaries = json.loads((root / 'data/raw/boundaries.geojson').read_text())
    layer = join_states(boundaries, data)
    (root / 'site/states.geojson').write_text(json.dumps(layer, separators=(',', ':')) + '\n')
    return layer
