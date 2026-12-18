import unittest
from contextlib import redirect_stderr
from io import StringIO

from pr_dash.config import ConfigError, parse_birthday
from tests.helpers import cfg


class ConfigTest(unittest.TestCase):
    def test_defaults_and_overrides(self):
        c = cfg()
        self.assertEqual(c["port"], 8765)
        self.assertTrue(c["hide"]["drafts"])
        c = cfg(port=9000, hide={"drafts": False})
        self.assertEqual((c["port"], c["hide"]["drafts"], c["hide"]["approved"]), (9000, False, True))

    def test_rejects_bad_values(self):
        bad = [
            {"port": "80"}, {"port": True}, {"port": 70000}, {"hide": 1}, {"refresh_minutes": -1},
            {"weather": {"units": "kelvin"}}, {"themes": {"hemisphere": "east"}},
            {"themes": {"disabled": ["nope"]}}, {"tickets": {"pattern": "("}},
            {"tickets": {"url": "javascript:alert(1)//"}},
            {"hide": {"team_only": [{"repos": ["web"], "team": "acme/core"}]}},
            {"themes": {"birthdays": [{"name": "Sam", "date": "02-30"}]}},
        ]
        for user in bad:
            with self.subTest(user=user), self.assertRaises(ConfigError):
                cfg(**user)

    def test_unknown_keys_warn_but_load(self):
        err = StringIO()
        with redirect_stderr(err):
            c = cfg(weather={"locaiton": "x"}, bogus=1)
        self.assertIn("weather.locaiton", err.getvalue())
        self.assertIn("'bogus'", err.getvalue())
        self.assertEqual(c["weather"]["location"], "")

    def test_parse_birthday(self):
        self.assertEqual(parse_birthday("1990-06-02"), (1990, 6, 2))
        self.assertEqual(parse_birthday("02-29"), (None, 2, 29))
        self.assertIsNone(parse_birthday("13-01"))
        self.assertIsNone(parse_birthday("June 2"))


if __name__ == "__main__":
    unittest.main()
