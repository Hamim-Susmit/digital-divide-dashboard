import json
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width in [1400, 375]:
        page = browser.new_page(viewport={'width':width,'height':960})
        errors = []
        page.on('pageerror', lambda error:errors.append(str(error)))
        page.on('console',lambda msg:print(msg.text) if msg.type=='error' else None)
        page.goto(Path('site/atlas/index.html').resolve().as_uri())
        page.wait_for_selector('#list button',timeout=12000)
        assert '11,654,423' in page.inner_text('#stats')
        assert page.locator('#map canvas').is_visible()
        page.screenshot(path=f'atlas-{width}.png',full_page=True)
        page.select_option('#state','NY')
        page.fill('#search','36047')
        page.click('#list button')
        assert 'Kings County' in page.inner_text('#detail')
        page.select_option('#metric','cluster')
        page.select_option('#year','2022')
        assert page.input_value('#metric')=='rate'
        with page.expect_download() as result:
            page.click('#download')
        features=json.loads(result.value.path().read_text())['features']
        assert len(features)==62 and all(f['properties']['year']==2022 for f in features)
        page.click('#reset')
        page.select_option('#group','Majority rural')
        assert '2,008' in page.inner_text('#stats')
        page.locator('#scenarios button').last.click()
        assert page.input_value('#metric')=='reach'
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
        assert not errors, errors
        page.close()
    browser.close()
