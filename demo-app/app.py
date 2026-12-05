"""Tiny HTTP service that exposes the metrics the SLO rules expect.

ERROR_RATE (0.0-1.0) and EXTRA_LATENCY_MS let you burn error budget on purpose
to see the alerts and dashboard react.
"""
import os
import random
import time
from http.server import BaseHTTPRequestHandler, HTTPServer

from prometheus_client import Counter, Histogram, start_http_server

SERVICE = os.getenv("SERVICE_NAME", "demo")
REQUESTS = Counter("http_requests_total", "HTTP requests", ["service", "code"])
LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request latency",
    ["service"],
    buckets=(0.025, 0.05, 0.1, 0.2, 0.3, 0.5, 1, 2.5),
)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path in ("/healthz", "/readyz"):
            self._reply(200, b"ok")
            return
        start = time.perf_counter()
        error_rate = float(os.getenv("ERROR_RATE", "0.001"))
        extra_ms = float(os.getenv("EXTRA_LATENCY_MS", "0"))
        time.sleep(random.uniform(0.01, 0.12) + extra_ms / 1000)
        code = 500 if random.random() < error_rate else 200
        self._reply(code, b"error\n" if code == 500 else b"hello\n")
        REQUESTS.labels(SERVICE, str(code)).inc()
        LATENCY.labels(SERVICE).observe(time.perf_counter() - start)

    def _reply(self, code, body):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    start_http_server(9100)  # /metrics
    HTTPServer(("0.0.0.0", 8080), Handler).serve_forever()
