import json
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    for width in (1280, 375):
        page = browser.new_page(viewport={'width': width, 'height': 940})
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.goto(Path('site/states.html').resolve().as_uri())
        assert not errors, errors
        assert page.locator('#map path').count() == page.locator('#list button').count() == 50
        assert page.locator('#metric option').count() == 11
        assert '11.07 pp' in page.inner_text('#stats')
        page.screenshot(path=f'{width}.png', full_page=True)
        assert page.locator('#gis path.leaflet-interactive').count() == 50
        page.click('#ak')
        page.click('#hi')
        page.click('#home')
        page.click('#overview')
        assert page.locator('#CO').is_visible()
        page.click('#overview')
        page.click('#gis [data-state=CO]')
        page.fill('#search','Mississippi')
        page.click('#list button')
        assert page.locator('#compare tr').count() == 12
        assert 'Colorado' in page.inner_text('#compare')
        assert page.locator('#profiles polyline').count() == 2
        page.click("#zoom")
        with page.expect_download() as geo:
            page.click("#export")
        features = json.loads(geo.value.path().read_text())["features"]
        assert {f["id"] for f in features} == {"08", "28"}
        with page.expect_download() as download:
            page.click('a[download]')
        assert download.value.path().read_bytes() == Path('site/rankings.csv').read_bytes()
        page.select_option('#metric',index=1)
        assert 'Mississippi' in page.inner_text('#compare')
        assert '$' in page.inner_text('#stats')
        page.fill('#search','')
        page.click('#order')
        assert page.locator('#list button').first.inner_text().startswith('1.')
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        page.click('#clear')
        assert page.locator('path.active').count() == 0 and not errors
        print(width,'passed')
    browser.close()
