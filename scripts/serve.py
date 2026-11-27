"""Static server for site/ with a deeper accept queue than `python -m http.server`.

The stdlib default backlog (5) drops connections when Chromium opens many parallel requests,
which shows up as net::ERR_CONNECTION_RESET. Usage: python scripts/serve.py [port]
"""
from __future__ import annotations

import functools
import http.server
import sys
import threading
from pathlib import Path

SITE = Path(__file__).resolve().parents[1] / "site"


class _Server(http.server.ThreadingHTTPServer):
    request_queue_size = 128
    daemon_threads = True


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):  # keep test output clean
        pass


def make_server(port: int = 0, directory: Path = SITE, quiet: bool = True) -> _Server:
    handler = _Quiet if quiet else http.server.SimpleHTTPRequestHandler
    return _Server(("127.0.0.1", port), functools.partial(handler, directory=str(directory)))


def start_background(port: int = 0, directory: Path = SITE) -> tuple[_Server, str]:
    srv = make_server(port, directory)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}/"


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    srv = make_server(port, quiet=False)
    print(f"Serving {SITE} at http://127.0.0.1:{port}/")
    srv.serve_forever()
