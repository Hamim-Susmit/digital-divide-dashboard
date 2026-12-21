import unittest
from threading import Thread
from urllib.error import HTTPError
from urllib.request import urlopen

from serve import create_server


class ServerTests(unittest.TestCase):
    def test_public_files_only(self):
        with create_server(0) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            url = f'http://127.0.0.1:{server.server_port}'
            try:
                for path in ('/', '/assets/main.js', '/assets/style.css', '/rankings.csv'):
                    with urlopen(url + path, timeout=5) as response:
                        self.assertEqual(response.status, 200)
                        self.assertTrue(response.read())
                with self.assertRaises(HTTPError) as error:
                    urlopen(url + '/data/raw/states.csv', timeout=5)
                self.assertEqual(error.exception.code, 404)
                error.exception.close()
            finally:
                server.shutdown()
                worker.join()
