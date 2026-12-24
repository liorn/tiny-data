#!/usr/bin/env python3
"""Try the characters in this repo in a browser.

    python3 simulate.py                 # the characters folder next to this file
    python3 simulate.py path/to/folder  # another folder of characters
"""
# This file and simulator.html are generated. Please don't edit them here.

import argparse
import json
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
PORT = 8137


def character_files(root):
    """Every <character>/<file> the simulator can use, as {path: file}."""
    return {
        f"{folder.name}/{file.name}": file
        for folder in sorted(root.iterdir())
        if folder.is_dir() and not folder.name.startswith(".")
        for file in sorted(folder.iterdir())
        if file.is_file() and file.suffix in (".json", ".png") and not file.name.startswith(".")
    }


class Handler(BaseHTTPRequestHandler):
    root = None

    def do_GET(self):
        path = unquote(urlsplit(self.path).path)
        try:
            if path == "/":
                self.reply("text/html; charset=utf-8", (HERE / "simulator.html").read_bytes())
            elif path == "/characters":
                listing = []
                for name, file in character_files(self.root).items():
                    stat = file.stat()
                    listing.append({"path": name, "stamp": f"{stat.st_mtime_ns}-{stat.st_size}"})
                self.reply("application/json", json.dumps(listing).encode())
            else:
                # Only files from the listing, so nothing else on the computer is served.
                file = character_files(self.root).get(path.removeprefix("/characters/"))
                if file is None:
                    return self.send_error(404)
                self.reply("application/octet-stream", file.read_bytes())
        except OSError as e:  # a file can disappear while it's being saved
            self.send_error(500, explain=str(e))

    def reply(self, kind, body):
        self.send_response(200)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass  # the page checks for edits every second


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("folder", nargs="?", type=Path, default=HERE / "characters")
    ap.add_argument("--port", type=int, default=PORT)
    ap.add_argument("--no-open", action="store_true", help="don't open the browser")
    args = ap.parse_args()
    if not args.folder.is_dir():
        sys.exit(f"no such folder: {args.folder}")

    Handler.root = args.folder
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError:  # taken, perhaps by another copy of this
        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    url = f"http://localhost:{server.server_port}/"
    print(f"{url}  (Ctrl-C to stop)", flush=True)
    if not args.no_open:
        webbrowser.open(url)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
