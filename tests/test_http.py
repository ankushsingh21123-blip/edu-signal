import http.client
import json
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import unittest

from api.index import handler


class Dashboard(handler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        if self.path != "/":
            return super().do_GET()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(Path("public/index.html").read_bytes())


class ServiceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Dashboard)
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.thread.join()
        cls.server.server_close()

    def test_frontends_match(self):
        self.assertEqual(Path("public/index.html").read_bytes(), Path("index.html").read_bytes())

    def post(self, payload):
        conn = http.client.HTTPConnection(*self.server.server_address, timeout=4)
        try:
            conn.request("POST", "/api/predict", json.dumps(payload))
            response = conn.getresponse()
            return response.status, json.load(response)
        finally:
            conn.close()

    def test_invalid_text(self):
        for payload in [None, [], {}, {"text": 10}, {"text": " "}, {"text": ["cat"]}]:
            with self.subTest(payload=payload):
                code, result = self.post(payload)
                self.assertEqual(code, 400)
                self.assertIn("error", result)

    def test_prediction(self):
        code, result = self.post({"text": "What is the capital city of Japan?"})
        self.assertEqual(code, 200)
        self.assertEqual(result["subject"], "gk")
