"""Serve only the offline dashboard assets on the loopback interface."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from src.analysis import ROOT, build


def create_server(port=8000):
    handler = partial(SimpleHTTPRequestHandler, directory=str(ROOT / 'site'))
    return ThreadingHTTPServer(('127.0.0.1', port), handler)


if __name__ == '__main__':
    build()
    with create_server() as server:
        print('Dashboard available at http://127.0.0.1:8000/atlas/')
        server.serve_forever()
