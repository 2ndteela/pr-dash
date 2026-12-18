"""Shared test fixtures. (The isolated cache dir is set up in tests/__init__.py.)"""
import copy

from pr_dash.config import merge_config


def cfg(**user):
    return merge_config(user)


PR = {
    "number": 7, "title": "ABC-12 fix the thing", "url": "https://github.com/acme/web/pull/7",
    "isDraft": False, "createdAt": "2026-12-01T00:00:00Z", "updatedAt": "2026-12-02T00:00:00Z",
    "additions": 10, "deletions": 2, "changedFiles": 3, "mergeable": "MERGEABLE",
    "reviewDecision": "APPROVED", "headRefName": "fix", "headRefOid": "bbb",
    "author": {"login": "alice"}, "repository": {"nameWithOwner": "acme/web", "name": "web"},
    "commits": {"nodes": [{"commit": {"statusCheckRollup": {"state": "SUCCESS"}}}]},
    "latestReviews": {"nodes": [{"author": {"login": "Me"}, "state": "APPROVED",
                                 "submittedAt": "2026-12-01T05:00:00Z", "commit": {"oid": "aaa"}}]},
    "reviewRequests": {"nodes": [{"requestedReviewer": {"login": "bob"}}, {"requestedReviewer": {"slug": "core"}}]},
    "reviewThreads": {"totalCount": 2, "nodes": [{"isResolved": False}, {"isResolved": True}]},
}


def pr(**over):
    p = copy.deepcopy(PR)
    p.update(over)
    return p
