"""Serve the validated dashboard locally with the Python standard library."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from analysis import ROOT, build

if __name__ == '__main__':
    build()
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT))
    with ThreadingHTTPServer(('127.0.0.1', 8000), handler) as server:
        print('Dashboard available at http://127.0.0.1:8000')
        server.serve_forever()
