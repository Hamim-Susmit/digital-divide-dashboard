from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server
from app import app


def test_comparison():
    server = make_server('127.0.0.1', 0, app)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            errors = []
            page.on('pageerror', lambda exc: errors.append(str(exc)))
            page.route('https://d3js.org/**', lambda r: r.fulfill(path=Path('node_modules/d3/dist/d3.min.js')))
            page.route('https://unpkg.com/**', lambda r: r.fulfill(path=Path('node_modules/topojson-client/dist/topojson-client.min.js')))
            page.goto(f'http://127.0.0.1:{server.server_port}/')
            page.wait_for_selector('.state-path', timeout=10000)
            page.get_by_text('Toggle Selection Mode', exact=True).click()
            page.evaluate("""() => document.querySelectorAll('.state-path').forEach(p => {
                if ([1,2].includes(+p.__data__.id)) p.dispatchEvent(new MouseEvent('click',{bubbles:true}));
            })""")
            assert not errors
            assert page.locator('#parallel-coordinates .series').count() == 2
            axes = page.locator('#parallel-coordinates .axis')
            count = axes.count()
            page.locator('#parallel-coordinates button').first.click()
            assert axes.count() == count - 1
            page.get_by_text('Clear Selection', exact=True).click()
            assert page.locator('#parallel-coordinates').is_hidden()
            assert not errors
            browser.close()
    finally:
        server.shutdown()
        worker.join()
