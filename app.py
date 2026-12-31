"""Run the appointment booking demo on the loopback interface."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from booking import BookingStore, SlotTaken

INDEX = Path(__file__).with_name("index.html").read_bytes()


def handler(store):
    class BookingHandler(BaseHTTPRequestHandler):
        def respond(self, status, body, content_type="application/json"):
            self.send_response(status)
            self.send_header("Content-Type", content_type + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if self.path == "/":
                self.respond(200, INDEX, "text/html")
                return
            self.respond(404, b'{"error":"Not found"}')

        def do_POST(self):
            if self.path != "/api/bookings":
                self.respond(404, b'{"error":"Not found"}')
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 4096:
                    raise ValueError("Request must be between 1 and 4096 bytes")
                data = json.loads(self.rfile.read(length))
                fields = [data[key] for key in ("provider", "starts_at", "customer")]
                if any(not isinstance(value, str) or len(value) > 100 for value in fields):
                    raise ValueError("Invalid field")
                booking_id = store.reserve(*fields)
            except SlotTaken:
                self.respond(409, b'{"error":"That provider is already booked at this time."}')
                return
            except (ValueError, TypeError, KeyError):
                self.respond(400, b'{"error":"Enter a provider, a name, and a valid start time."}')
                return
            self.respond(201, json.dumps({"id": booking_id}).encode())

    return BookingHandler


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--db", type=Path, default=Path("bookings.db"))
    args = parser.parse_args()
    with ThreadingHTTPServer(("127.0.0.1", args.port), handler(BookingStore(args.db))) as server:
        print(f"Open http://127.0.0.1:{server.server_port}", flush=True)
        server.serve_forever()

