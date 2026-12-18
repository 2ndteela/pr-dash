"""`--serve`: a localhost-only HTTP server that renders fresh data on every request."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import webbrowser

from .github import get_data
from .render import render
from .util import esc


def serve(port, open_browser=True):
    allowed_hosts = {f"localhost:{port}", f"127.0.0.1:{port}"}

    class H(BaseHTTPRequestHandler):
        def do_GET(self):
            # Reject other Host headers so a DNS-rebinding page can't read private PR data via localhost.
            if (self.headers.get("Host") or "").lower() not in allowed_hosts:
                self.send_error(403)
                return
            if self.path not in ("/", "/index.html"):
                self.send_error(404)
                return
            try:
                body, code = render(get_data(), live=True).encode(), 200
            except Exception as e:
                body, code = f"<pre>{esc(e)}</pre>".encode(), 500
            self.send_response(code)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    url = f"http://localhost:{port}/"
    print(f"Serving {url} (Ctrl-C to stop)")
    if open_browser:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass
