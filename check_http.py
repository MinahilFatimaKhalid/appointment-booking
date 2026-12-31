"""Smoke-test the actual HTTP entry points."""
import json
import tempfile
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from http.server import ThreadingHTTPServer
from pathlib import Path

from app import handler
from booking import BookingStore

with tempfile.TemporaryDirectory() as temp:
    store = BookingStore(Path(temp) / "test.db")
    with ThreadingHTTPServer(("127.0.0.1", 0), handler(store)) as server:
        with ThreadPoolExecutor(1) as pool:
            pool.submit(server.serve_forever)
            try:
                client = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
                client.request("GET", "/")
                response = client.getresponse()
                assert response.status == 200 and b"Reserve appointment" in response.read()
                payload = json.dumps({
                    "provider": "alex", "customer": "Test User",
                    "starts_at": "2030-01-01T09:00:00Z",
                })
                for expected in (201, 409, 400):
                    client.request("POST", "/api/bookings", payload if expected != 400 else "{}")
                    response = client.getresponse()
                    assert response.status == expected, response.status
                    response.read()
                client.close()
            finally:
                server.shutdown()
print("HTTP checks passed")

