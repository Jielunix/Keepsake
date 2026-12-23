"""Run with python3 keepsake [demo]."""
import json
import os
import secrets
import sys
import sqlite3
from contextlib import closing
import tempfile
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

if __package__:
    from .collection import gallery, collection_path
    from .themes import catalog
else:
    from collection import gallery, collection_path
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
        self.send(self.server.render(), "text/html")

    def do_POST(self):
        if (self.path != self.server.route or self.headers.get("Host") != self.server.host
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
            self.send(json.dumps(self.server.submit(data)), "application/json")
        except (ValueError, OverflowError):
            self.send_error(400)


def serve(name, render, submit):
    with HTTPServer(("127.0.0.1", 0), Gallery) as server:
        server.route = "/" + name
        server.render = render
        server.submit = submit
        server.host = f"127.0.0.1:{server.server_port}"
        server.token = secrets.token_urlsafe()
        url = f"http://{server.host}/#{server.token}"
        print(f"Local {name} · press Ctrl+C to close\n{url}", flush=True)
        webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


def run(agent="codex"):
    serve("gallery", page, lambda data: gallery(data, agent))


def adopt(agent):
    # Preserve the shared database. Never guess which profile owns legacy records.
    path = collection_path(agent)
    old = path.parent.parent / "collection.sqlite3"
    if not old.is_file() or path.exists():
        raise ValueError("Need a legacy collection and an unused profile.")
    path.parent.mkdir(mode=0o700, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        temp = Path(tmp) / path.name
        with closing(sqlite3.connect(old.resolve().as_uri()+"?mode=ro", uri=True)) as src, closing(sqlite3.connect(temp)) as dest:
            src.backup(dest)
            dest.execute("DELETE FROM settings")
            dest.commit()
        os.link(temp, path)


if __name__ == "__main__":
    if sys.argv[1:] == ["demo"]:
        from examples import populate
        with tempfile.TemporaryDirectory() as folder:
            os.environ["KEEPSAKE_HOME"] = folder
            populate()
            run()
    else:
        args = sys.argv[1:]
        agent = args[-1] if args else "codex"
        if agent not in ("codex", "hermes") or args not in ([], [agent], ["adopt", agent]):
            sys.exit("Usage: python3 keepsake [demo | [adopt] codex | [adopt] hermes]")
        path = collection_path(agent)
        if args[:1] == ["adopt"]:
            adopt(agent)
        elif not path.exists() and (path.parent.parent / path.name).is_file():
            print(f"Older collection found. To copy it to this profile, run python3 keepsake adopt {agent} before opening the gallery.")
            if input("Start a separate empty profile instead? [y/N] ").lower() != "y":
                sys.exit(0)
        run(agent)
