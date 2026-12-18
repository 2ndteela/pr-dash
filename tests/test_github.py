import json
import os
import subprocess
import unittest
from unittest import mock

from pr_dash import github
from tests.helpers import cfg, pr


class ToRowTest(unittest.TestCase):
    def test_shapes_a_pr(self):
        c = cfg(tickets={"url": "https://t/"})
        r = github.to_row(pr(), "me", c["tickets"]["re"])
        self.assertEqual(r["my_review"], "APPROVED")
        self.assertEqual(r["requested"], ["bob", "@core"])
        self.assertEqual(r["ticket"], "ABC-12")
        self.assertEqual((r["unresolved"], r["unresolved_more"]), (1, False))
        self.assertTrue(r["ready"])
        self.assertNotIn("oid", r["reviews"][0])

    def test_rereview_follows_head_oid(self):
        self.assertTrue(github.to_row(pr(), "me")["rereview"])
        self.assertFalse(github.to_row(pr(headRefOid="aaa"), "me")["rereview"])
        self.assertFalse(github.to_row(pr(latestReviews={"nodes": []}), "me")["rereview"])

    def test_missing_pieces(self):
        r = github.to_row(pr(author=None, commits={"nodes": []}, reviewDecision=None,
                             reviewThreads={"totalCount": 150, "nodes": []}), "me")
        self.assertEqual((r["author"], r["ci"], r["decision"], r["ticket"]), ("ghost", "NONE", "NONE", None))
        self.assertTrue(r["unresolved_more"])
        self.assertFalse(r["ready"])


class GhAuthTest(unittest.TestCase):
    def run_gh(self, code, stderr, env=None):
        done = subprocess.CompletedProcess([], code, "", stderr)
        with mock.patch.object(subprocess, "run", return_value=done), mock.patch.dict(os.environ, env or {}, clear=True):
            with self.assertRaises(github.GhAuthError) as cm:
                github.gh("api", "graphql")
        return str(cm.exception)

    def test_logged_out(self):
        self.assertIn("not logged in. Run: gh auth login", self.run_gh(4, "To get started with GitHub CLI..."))

    def test_expired_token(self):
        self.assertIn("expired or was revoked", self.run_gh(1, "gh: Bad credentials (HTTP 401)"))

    def test_bad_env_token(self):
        self.assertIn("$GH_TOKEN", self.run_gh(1, "gh: Bad credentials (HTTP 401)", {"GH_TOKEN": "x"}))

    def test_other_errors_pass_through(self):
        done = subprocess.CompletedProcess([], 1, "", "gh: Not Found (HTTP 404)")
        with mock.patch.object(subprocess, "run", return_value=done), self.assertRaises(RuntimeError) as cm:
            github.gh("api", "x")
        self.assertNotIsInstance(cm.exception, github.GhAuthError)
        self.assertEqual(str(cm.exception), "gh: Not Found (HTTP 404)")


class FetchTest(unittest.TestCase):
    def response(self, review, mine=(), review_count=None):
        return json.dumps({"data": {
            "viewer": {"login": "me"},
            "review": {"issueCount": review_count or len(review), "nodes": list(review)},
            "mine": {"issueCount": len(mine), "nodes": list(mine)},
        }})

    def test_filters_and_truncation(self):
        prs = [pr(number=1), pr(number=2, reviewDecision="REVIEW_REQUIRED"),
               pr(number=3, isDraft=True, reviewDecision=None),
               pr(number=4, reviewDecision=None, author={"login": "outsider"})]
        c = cfg(hide={"team_only": [{"repos": ["acme/web"], "team": "acme/core"}]})
        with mock.patch.object(github, "gh", return_value=self.response(prs, review_count=140)), \
             mock.patch.object(github, "all_team_members", return_value={"acme/core": {"alice"}}):
            d = github.fetch(c)
        self.assertEqual([r["number"] for r in d["shown"]], [2])
        self.assertEqual({r["number"]: r["hidden"] for r in d["hidden"]}, {1: "approved", 3: "draft", 4: "not team"})
        self.assertEqual(d["truncated"], {"review": 140})

    def test_gh_errors_become_runtime_errors(self):
        for exc, msg in ((subprocess.TimeoutExpired("gh", 30), "timed out"), (FileNotFoundError(), "not found")):
            with self.subTest(msg=msg), mock.patch.object(subprocess, "run", side_effect=exc), \
                 self.assertRaisesRegex(RuntimeError, msg):
                github.gh("api", "x")


if __name__ == "__main__":
    unittest.main()
