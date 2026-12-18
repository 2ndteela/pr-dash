import unittest
from datetime import date, datetime, timedelta, timezone

from pr_dash import github, render
from pr_dash.themes import THEME_ORDER, pick_theme
from pr_dash.themes.birthday import occasions_on
from tests.helpers import cfg, pr


def data(shown=(), mine=(), **extra):
    return {"me": "me", "generated": "2026-12-18T00:00:00+00:00", "shown": list(shown), "hidden": [],
            "mine": list(mine), **extra}


class RenderTest(unittest.TestCase):
    def test_escapes_untrusted_fields(self):
        row = github.to_row(pr(title='<script>x</script>', headRefName='"><img>'), "me")
        html = render.render(data([row]), cfg())
        self.assertNotIn("<script>x", html)
        self.assertNotIn('"><img>', html)

    def test_every_theme_renders(self):
        row = github.to_row(pr(), "me")
        for name in THEME_ORDER:
            with self.subTest(theme=name):
                self.assertIn("pr-dash", render.render(data([row]), cfg(), theme=name, today=date(2026, 3, 14)))

    def test_truncation_note(self):
        self.assertIn("showing 100 of 140", render.render(data(truncated={"review": 140}), cfg()))

    def test_age_clamps_future(self):
        future = (datetime.now(timezone.utc) + timedelta(hours=2)).isoformat()
        self.assertEqual(render.age(future), "0m")

    def test_summary_line(self):
        rows = [github.to_row(pr(reviewDecision="CHANGES_REQUESTED"), "me")]
        self.assertEqual(render.summary_line(data(rows, [github.to_row(pr(), "me")])),
                         "review[1] chg:1 new:1 · mine[1] ready:1")


class ThemeTest(unittest.TestCase):
    def ctx(self, **c):
        return {"cfg": cfg(**c), "force": None, "counts": {"total": 0, "needs": 0, "changes": 0, "failing": 0}, "me": "me"}

    def test_priority_and_disable(self):
        self.assertEqual(pick_theme(date(2026, 12, 21), self.ctx())["name"], "christmas")  # beats solstice
        self.assertEqual(pick_theme(date(2026, 12, 21), self.ctx(themes={"disabled": ["christmas"]}))["name"],
                         "solstice")
        self.assertEqual(pick_theme(date(2026, 10, 31), self.ctx())["name"], "halloween")
        self.assertIsNone(pick_theme(date(2026, 10, 30), self.ctx()))
        self.assertIsNone(pick_theme(date(2026, 7, 9), self.ctx()))
        self.assertIsNone(pick_theme(date(2026, 12, 21), self.ctx(themes={"enabled": False})))

    def test_anniversaries(self):
        anns = [{"name": "Sam & Alex", "date": "2001-10-31"}, {"name": "Work", "date": "10-31"}]
        th = pick_theme(date(2026, 10, 31), self.ctx(themes={"anniversaries": anns[:1]}))
        self.assertEqual(th["name"], "anniversary")  # beats halloween
        self.assertIn("HAPPY ANNIVERSARY, SAM &amp; ALEX", th["banner"])
        self.assertIn("25 years · the silver anniversary", th["banner"])
        th = pick_theme(date(2026, 10, 31), self.ctx(themes={"anniversaries": anns}))
        self.assertIn("HAPPY ANNIVERSARIES", th["banner"])
        self.assertIn("Sam &amp; Alex: 25 years · Work<", th["banner"])
        typed = [{"name": "Sam & Alex", "date": "2001-10-31", "type": "Wedding"},
                 {"name": "Jeremy", "date": "2023-10-31", "type": "work"},
                 {"name": "R & K", "date": "2025-10-31", "type": "dating"}]
        cases = [(typed[0], "HAPPY WEDDING ANNIVERSARY, SAM &amp; ALEX", "silver anniversary"),
                 (typed[1], "HAPPY WORK ANNIVERSARY, JEREMY", "3 years · here&#x27;s to many more merges."),
                 (typed[2], "HAPPY DATING ANNIVERSARY, R &amp; K", "1 year · go celebrate.")]
        for entry, title, line in cases:
            with self.subTest(type=entry["type"]):
                banner = pick_theme(date(2026, 10, 31), self.ctx(themes={"anniversaries": [entry]}))["banner"]
                self.assertIn(title, banner)
                self.assertIn(line, banner)
        self.assertNotIn("paper", pick_theme(date(2026, 10, 31), self.ctx(themes={"anniversaries": [typed[2]]}))["banner"])
        th = pick_theme(date(2026, 10, 31), self.ctx(themes={"anniversaries": typed}))
        self.assertIn("Sam &amp; Alex: Wedding, 25 years · Jeremy: work, 3 years · R &amp; K: dating, 1 year", th["banner"])
        both = {"anniversaries": anns, "birthdays": [{"name": "Kid", "date": "10-31"}]}
        self.assertEqual(pick_theme(date(2026, 10, 31), self.ctx(themes=both))["name"], "birthday")

    def test_birthdays(self):
        bdays = [{"name": "Leap", "date": "2000-02-29"}, {"name": "Sam", "date": "06-02"}]
        names = lambda day: [(e["name"], n) for e, n in occasions_on(day, bdays)]
        self.assertEqual(names(date(2027, 2, 28)), [("Leap", 27)])
        self.assertEqual(names(date(2028, 2, 28)), [])
        self.assertEqual(names(date(2026, 6, 2)), [("Sam", None)])


if __name__ == "__main__":
    unittest.main()
