"""The Studio server: static files, a route table, the job API and the guards. Standard library only.

Routes are registered as studio.route("GET" | "POST", path, fn); fn(studio, request) returns (code, payload) where a
dict or list becomes JSON and bytes are sent as they are. Panels live in their own modules and register themselves.
Serves 127.0.0.1 only. Every POST needs the X-Tvai header; every request needs a loopback Host header.
"""
import json
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from . import guards

STATIC = Path(__file__).resolve().parent / "static"
TYPES = {".html": "text/html", ".css": "text/css", ".js": "text/javascript", ".svg": "image/svg+xml",
         ".png": "image/png"}


class Request:
    def __init__(self, handler, path, query, body):
        self.handler, self.path, self.query, self.body = handler, path, query, body


class Studio:
    def __init__(self, runner, home="studio.html"):
        self.runner = runner
        self.home = home
        self.routes = {}
        self.port = None
        self.route("GET", "/api/jobs", lambda s, r: (200, s.runner.list()))
        self.route("POST", "/api/job", self.job_submit)
        self.route("POST", "/api/job/cancel", self.job_cancel)
        self.route("GET", "/api/job", self.job_get)

    def route(self, method, path, fn):
        self.routes[(method, path)] = fn

    # job API
    def job_submit(self, s, r):
        try:
            job = s.runner.submit(r.body.get("cmd", ""), r.body.get("args", []))
        except ValueError as e:
            return 422, {"problems": [str(e)]}
        return 200, job.info()

    def job_cancel(self, s, r):
        return (200, {"cancelled": True}) if s.runner.cancel(r.body.get("id", "")) else (404, {"error": "no such running job"})

    def job_get(self, s, r):
        job = s.runner.get((r.query.get("id") or [""])[0])
        if not job:
            return 404, {"error": "unknown job"}
        start = int((r.query.get("from") or ["0"])[0] or 0)
        return 200, {**job.info(), "from": start, "log": job.lines[start:]}

    def make_handler(self):
        studio = self

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def send(self, code, payload, ctype=None):
                if isinstance(payload, tuple):          # (bytes, content type), for audio
                    payload, ctype = payload
                if isinstance(payload, bytes):
                    data, ctype = payload, ctype or "application/octet-stream"
                else:
                    data, ctype = json.dumps(payload, ensure_ascii=False).encode(), "application/json"
                self.send_response(code)
                self.send_header("Content-Type", ctype + ("; charset=utf-8" if ctype.split("/")[0] == "text" or "json" in ctype else ""))
                self.send_header("Content-Length", str(len(data)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("X-Content-Type-Options", "nosniff")
                self.end_headers()
                self.wfile.write(data)

            def events(self, job_id):
                """Server-sent events: each new log line, then one 'end' event with the status."""
                job = studio.runner.get(job_id)
                if not job:
                    return self.send(404, {"error": "unknown job"})
                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream")
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                sent = 0
                try:
                    while True:
                        done = job.status not in ("queued", "running")
                        for line in job.lines[sent:]:
                            self.wfile.write(("data: " + json.dumps(line) + "\n\n").encode())
                        sent = len(job.lines)
                        self.wfile.flush()
                        if done:
                            self.wfile.write(("event: end\ndata: " + json.dumps(job.info()) + "\n\n").encode())
                            self.wfile.flush()
                            return
                        time.sleep(0.3)
                except (BrokenPipeError, ConnectionResetError):
                    return

            def handle_any(self, method):
                if not guards.host_ok(self.headers.get("Host"), studio.port):
                    return self.send(403, {"error": "forbidden host"})
                u = urlparse(self.path)
                body = {}
                if method == "POST":
                    if not guards.post_ok(self.headers):
                        return self.send(403, {"error": "forbidden"})
                    n = int(self.headers.get("Content-Length") or 0)
                    try:
                        body = json.loads(self.rfile.read(n) or b"{}")
                    except json.JSONDecodeError:
                        return self.send(400, {"error": "bad JSON"})
                    if not isinstance(body, dict):
                        return self.send(400, {"error": "bad JSON"})
                if method == "GET":
                    if u.path in ("/", "/index.html"):
                        return self.send(200, (STATIC / studio.home).read_bytes(), "text/html")
                    if u.path.startswith("/static/"):
                        name = u.path[len("/static/"):]
                        f = STATIC / name
                        if not guards.static_name_ok(name) or not f.is_file():
                            return self.send(404, {"error": "not found"})
                        return self.send(200, f.read_bytes(), TYPES[f.suffix])
                    if u.path == "/api/job/events":
                        return self.events((parse_qs(u.query).get("id") or [""])[0])
                fn = studio.routes.get((method, u.path))
                if not fn:
                    return self.send(404, {"error": "not found"})
                try:
                    code, payload = fn(studio, Request(self, u.path, parse_qs(u.query), body))
                except Exception as e:  # a panel bug must not kill the server
                    return self.send(500, {"error": f"{type(e).__name__}: {e}"})
                self.send(code, payload)

            def do_GET(self):
                self.handle_any("GET")

            def do_POST(self):
                self.handle_any("POST")
        return H

    def serve(self, port=8765):
        srv = ThreadingHTTPServer(("127.0.0.1", port), self.make_handler())
        self.port = srv.server_address[1]
        return srv
