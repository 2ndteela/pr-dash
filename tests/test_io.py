import json
import os
import threading
import time
import unittest
import urllib.error
import urllib.request
from unittest import mock

from pr_dash import util, weather
from pr_dash.config import CACHE_DIR
from pr_dash.server import background_refresh, serve


class WritePrivateTest(unittest.TestCase):
    def test_concurrent_writes(self):
        path = CACHE_DIR / "race.json"
        errors = []

        def write(i):
            try:
                for _ in range(100):
                    util.write_private(path, json.dumps({"i": i, "pad": "x" * 4000}))
            except Exception as e:  # pragma: no cover
                errors.append(e)

        threads = [threading.Thread(target=write, args=(i,)) for i in range(8)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        self.assertEqual(errors, [])
        json.loads(path.read_text())
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual([f for f in os.listdir(CACHE_DIR) if f.endswith(".tmp")], [])


class GeocodeCacheTest(unittest.TestCase):
    def test_cached_after_first_lookup(self):
        with mock.patch.object(weather, "geocode", return_value="1.00,2.00") as geo:
            self.assertEqual(weather.resolve_latlon("Somewhere,  XX"), "1.00,2.00")
            self.assertEqual(weather.resolve_latlon("somewhere, xx"), "1.00,2.00")
        geo.assert_called_once()
        self.assertEqual(weather.resolve_latlon("3.5, -4"), "3.5,-4")


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.calls = 0

        def page():
            cls.calls += 1
            time.sleep(0.05)
            return "<p>ok</p>"

        cls.port = 18765
        def run():
            with mock.patch("builtins.print"):
                serve(cls.port, page, open_browser=False)

        threading.Thread(target=run, daemon=True).start()
        time.sleep(0.3)

    def get(self, host=None, path="/"):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}")
        if host:
            req.add_header("Host", host)
        try:
            return urllib.request.urlopen(req).status
        except urllib.error.HTTPError as e:
            return e.code

    def test_routes_and_host_check(self):
        self.assertEqual(self.get(f"localhost:{self.port}"), 200)
        self.assertEqual(self.get("evil.example"), 403)
        self.assertEqual(self.get(f"localhost:{self.port}", "/x"), 404)


class BackgroundRefreshTest(unittest.TestCase):
    def test_retries_logs_once_and_recovers(self):
        stop = threading.Event()
        results = iter([RuntimeError("offline"), RuntimeError("offline"), None, None])
        calls = []

        def refresh(max_age):
            calls.append(max_age)
            r = next(results, None)
            if len(calls) >= 4:
                stop.set()
            if r:
                raise r

        with mock.patch("sys.stderr") as err:
            background_refresh(refresh, 3600, threading.Lock(), stop, poll=0.01, retry=0.01)
        self.assertEqual(calls, [3600] * 4)
        logged = "".join(c.args[0] for c in err.write.call_args_list)
        self.assertEqual(logged.count("failed"), 1)
        self.assertEqual(logged.count("recovered"), 1)

    def test_only_fetches_when_cache_is_stale(self):
        from pr_dash import github
        from tests.helpers import cfg
        stop = threading.Event()
        fetches = []

        def fake_fetch(c):
            fetches.append(1)
            return {"me": "me"}

        def refresh(max_age):
            github.get_data(cfg(), max_age)
            if len(checks) == 3:
                stop.set()
            checks.append(1)

        checks = []
        with mock.patch.object(github, "fetch", fake_fetch):
            github.get_data(cfg())  # fresh cache
            background_refresh(refresh, 3600, threading.Lock(), stop, poll=0.01)
        self.assertEqual((len(checks), len(fetches)), (4, 1))  # 4 checks, no refetch beyond the initial one


if __name__ == "__main__":
    unittest.main()
