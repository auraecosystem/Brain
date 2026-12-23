import json
import threading
import unittest
from http.server import ThreadingHTTPServer
from urllib.request import Request, urlopen

from brain.web import BrainRequestHandler


class BrainWebTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), BrainRequestHandler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def post(self, path, payload):
        request = Request(self.base + path, data=json.dumps(payload).encode(),
                          headers={"Content-Type": "application/json"}, method="POST")
        with urlopen(request) as response:
            return json.loads(response.read())

    def test_health_endpoint(self):
        with urlopen(self.base + "/api/health") as response:
            self.assertEqual(json.loads(response.read())["status"], "ok")

    def test_think_endpoint(self):
        result = self.post("/api/think", {"text": "How does ranking work?"})
        self.assertEqual(result["intent"], "question")

    def test_rank_endpoint(self):
        result = self.post("/api/rank", {"query": "semantic retrieval", "candidates": [
            {"id": "a", "text": "semantic retrieval engine"},
            {"id": "b", "text": "unrelated notes"},
        ]})
        self.assertEqual(result["results"][0]["id"], "a")


if __name__ == "__main__":
    unittest.main()
