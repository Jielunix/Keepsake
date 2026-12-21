"""Run with python3 keepsake [demo]."""
import json
import os
import secrets
import sys
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

if __package__:
    from .collection import gallery
    from .themes import catalog
else:
    from collection import gallery
    from themes import catalog

ROOT = Path(__file__).resolve().parent


def page():
    html = (ROOT / "gallery.html").read_text(encoding="utf-8")
    for slot, filename in (("BASE CSS", "gallery.css"), ("LAYOUT CSS", "layouts.css"),
                           ("ART", "art.js"), ("PRESENTATION", "presentation.js"), ("APP", "gallery.js")):
        html = html.replace(f"/* {slot} */", (ROOT / filename).read_text(encoding="utf-8"))
    # A label containing a closing script tag must remain plain JSON text.
    data = json.dumps(catalog()).replace("<", r"\u003c")
    return html.replace("/* THEMES */", data)


class Gallery(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, content, mime):
        body = content.encode()
        self.send_response(200)
        self.send_header("Content-Type", mime + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; img-src blob: data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path != "/" or self.headers.get("Host") != self.server.host:
            return self.send_error(404)
        self.send(page(), "text/html")

    def do_POST(self):
        if (self.path != "/gallery" or self.headers.get("Host") != self.server.host
                or self.headers.get("Origin") != "http://" + self.server.host
                or self.headers.get("Authorization") != "Bearer " + self.server.token):
            return self.send_error(403)
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                raise ValueError
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict):
                raise ValueError
            self.send(json.dumps(gallery(data)), "application/json")
        except (ValueError, OverflowError):
            self.send_error(400)


def run():
    with HTTPServer(("127.0.0.1", 0), Gallery) as server:
        server.host = f"127.0.0.1:{server.server_port}"
        server.token = secrets.token_urlsafe()
        url = f"http://{server.host}/#{server.token}"
        print(f"Local gallery · press Ctrl+C to close\n{url}", flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    if sys.argv[1:] == ["demo"]:
        from examples import populate
        with tempfile.TemporaryDirectory() as folder:
            os.environ["KEEPSAKE_HOME"] = folder
            populate()
            run()
    elif sys.argv[1:]:
        sys.exit("Usage: python3 keepsake [demo]")
    else:
        run()
