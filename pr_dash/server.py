"""`--serve`: a localhost-only HTTP server that renders fresh data on every request."""
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from .util import esc

POLL = 60  # background refresher: seconds between staleness checks
RETRY = 300  # ...and after a failed fetch


def background_refresh(refresh, every, lock, stop=None, poll=POLL, retry=RETRY):
    """Keep the data cache no older than `every` seconds while the server runs, so --summary stays current
    with no tab open. refresh(max_age) must fetch only when the cache is older than max_age, which makes this
    a no-op while a browser tab is auto-refreshing and catches up within `poll` seconds after the machine sleeps.
    Failures (offline, gh logged out) are logged once until a fetch succeeds again."""
    stop = stop or threading.Event()
    failing = False
    while not stop.wait(retry if failing else poll):
        try:
            with lock:
                refresh(every)
            if failing:
                print("pr-dash: background refresh recovered", file=sys.stderr)
            failing = False
        except Exception as e:
            if not failing:
                print(f"pr-dash: background refresh failed, retrying every {retry // 60} min: {e}", file=sys.stderr)
            failing = True


def serve(port, page, open_browser=True, refresh=None, refresh_every=0):
    """Serve page() (returns HTML) at /. Calls are serialized: page() should reuse recent data
    (get_data max_age) so concurrent tabs and blind cross-site GETs don't each trigger a GitHub fetch.
    With refresh and refresh_every (seconds), a background thread keeps the cache that fresh; see background_refresh."""
    allowed_hosts = {f"localhost:{port}", f"127.0.0.1:{port}"}
    lock = threading.Lock()
    if refresh and refresh_every:
        threading.Thread(target=background_refresh, args=(refresh, refresh_every, lock), daemon=True).start()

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
                with lock:
                    body, code = page().encode(), 200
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
