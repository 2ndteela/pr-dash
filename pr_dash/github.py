"""Fetching PRs through the GitHub CLI: the GraphQL query, team-membership cache, filtering, row shaping."""
import json
import os
import subprocess
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

from .config import DATA_CACHE, TEAMS_CACHE
from .util import write_private

QUERY = """
query($q: String!, $mine: String!) {
  viewer { login }
  review: search(query: $q, type: ISSUE, first: 100) { issueCount nodes { ...PR } }
  mine: search(query: $mine, type: ISSUE, first: 100) { issueCount nodes { ...PR } }
}
fragment PR on PullRequest {
        number title url isDraft createdAt updatedAt
        additions deletions changedFiles mergeable reviewDecision headRefName headRefOid
        author { login }
        repository { nameWithOwner name }
        commits(last: 1) { nodes { commit { statusCheckRollup { state } } } }
        latestReviews(first: 50) { nodes { author { login } state submittedAt commit { oid } } }
        reviewRequests(first: 50) { nodes { requestedReviewer {
          ... on User { login } ... on Team { slug } } } }
        reviewThreads(first: 100) { totalCount nodes { isResolved } }
}
"""

GH_TIMEOUT = 30  # seconds per gh call


class GhAuthError(RuntimeError):
    """gh isn't logged in, or GitHub rejected its token."""


def auth_message(logged_out):
    env = next((v for v in ("GH_TOKEN", "GITHUB_TOKEN") if os.environ.get(v)), None)
    if env:  # gh prefers these over its stored login, so `gh auth login` alone won't fix it
        return f"GitHub rejected the token in ${env} (expired or revoked). Replace it, or unset it to use `gh auth login`."
    if logged_out:
        return "gh is not logged in. Run: gh auth login"
    return "gh's GitHub login has expired or was revoked. Run: gh auth login"


def gh(*args):
    try:
        r = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=GH_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise RuntimeError(f"gh {args[0]} timed out after {GH_TIMEOUT}s") from None
    except FileNotFoundError:
        raise RuntimeError("gh not found; install the GitHub CLI: https://cli.github.com/") from None
    if r.returncode:
        err = r.stderr.strip()
        if r.returncode == 4 or "HTTP 401" in err:  # 4: gh has no login; 401: token expired or revoked
            raise GhAuthError(auth_message(r.returncode == 4))
        raise RuntimeError(err)
    return r.stdout

def team_members(team):
    org, slug = team.split("/")
    out = gh("api", f"orgs/{org}/teams/{slug}/members", "--paginate", "-q", ".[].login")
    return {l.strip().lower() for l in out.splitlines() if l.strip()}

def all_team_members(teams, ttl_hours):
    """{team: members} for each "org/slug", served from TEAMS_CACHE when younger than `ttl_hours`."""
    ttl = ttl_hours * 3600
    try:
        cache = json.loads(TEAMS_CACHE.read_text()) if ttl else {}
    except (OSError, ValueError):
        cache = {}
    now = time.time()
    fresh = {t: set(cache[t]["members"]) for t in teams
             if isinstance(cache.get(t), dict) and now - cache[t].get("at", 0) < ttl}
    stale = [t for t in teams if t not in fresh]
    if stale:
        with ThreadPoolExecutor(min(8, len(stale))) as pool:
            fresh.update(zip(stale, pool.map(team_members, stale)))
        if ttl:
            cache.update({t: {"at": now, "members": sorted(fresh[t])} for t in stale})
            write_private(TEAMS_CACHE, json.dumps(cache))
    return fresh

def fetch(cfg):
    hide = cfg["hide"]
    teams = sorted({rule["team"] for rule in hide["team_only"]})
    with ThreadPoolExecutor(2) as pool:
        prs = pool.submit(gh, "api", "graphql", "-f", f"query={QUERY}",
                          "-f", "q=is:pr is:open archived:false review-requested:@me",
                          "-f", "mine=is:pr is:open archived:false author:@me")
        members = pool.submit(all_team_members, teams, cfg["cache"]["teams_ttl_hours"]) if teams else None
        data = json.loads(prs.result())["data"]
        members = members.result() if members else {}
    me = data["viewer"]["login"]
    ticket_re = cfg["tickets"]["re"] if cfg["tickets"]["url"] else None
    team_only = {}  # repo (lowercase) -> set of allowed authors
    for rule in hide["team_only"]:
        for repo in rule["repos"]:
            team_only.setdefault(repo.lower(), set()).update(members[rule["team"]])
    shown, hidden = [], []
    for pr in data["review"]["nodes"]:
        if not pr:
            continue
        row = to_row(pr, me, ticket_re)
        author, repo = row["author"], row["repo_full"]
        reason = None
        if hide["drafts"] and pr["isDraft"]:
            reason = "draft"
        elif hide["approved"] and pr["reviewDecision"] == "APPROVED":
            reason = "approved"
        elif repo.lower() in team_only and author.lower() not in team_only[repo.lower()]:
            reason = "not team"
        (hidden if reason else shown).append({**row, "hidden": reason} if reason else row)
    shown.sort(key=lambda r: r["created"])
    mine = sorted((to_row(pr, me, ticket_re) for pr in data["mine"]["nodes"] if pr), key=lambda r: r["created"])
    # search returns at most 100; record the real totals so the page can say what's missing
    truncated = {k: data[k]["issueCount"] for k in ("review", "mine") if data[k]["issueCount"] > len(data[k]["nodes"])}
    return {"me": me, "generated": datetime.now(timezone.utc).isoformat(),
            "shown": shown, "hidden": hidden, "mine": mine, "truncated": truncated}

def get_data(cfg, max_age=0):
    """fetch(), or the cached result if it's younger than max_age seconds. Every real fetch refreshes the cache."""
    if max_age:
        try:
            if time.time() - DATA_CACHE.stat().st_mtime < max_age:
                return json.loads(DATA_CACHE.read_text())
        except (OSError, ValueError):
            pass
    data = fetch(cfg)
    write_private(DATA_CACHE, json.dumps(data))
    return data

def to_row(pr, me, ticket_re=None):
    author = (pr["author"] or {}).get("login", "ghost")
    repo = pr["repository"]["nameWithOwner"]
    commit = (pr["commits"]["nodes"] or [{}])[0].get("commit") or {}
    reviews = [
        {"by": r["author"]["login"], "state": r["state"], "at": r.get("submittedAt"),
         "oid": (r.get("commit") or {}).get("oid")}
        for r in pr["latestReviews"]["nodes"] if r.get("author")
    ]
    requested = [
        n["requestedReviewer"].get("login") or "@" + n["requestedReviewer"].get("slug", "?")
        for n in pr["reviewRequests"]["nodes"] if n.get("requestedReviewer")
    ]
    mine_rv = next((r for r in reviews if r["by"].lower() == me.lower()), None)
    ci = (commit.get("statusCheckRollup") or {}).get("state") or "NONE"
    ticket = ticket_re.search(pr["title"]) if ticket_re else None
    threads = pr["reviewThreads"]
    return {
        "repo": pr["repository"]["name"],
        "repo_full": repo,
        "draft": pr["isDraft"],
        "number": pr["number"],
        "title": pr["title"],
        "url": pr["url"],
        "author": author,
        "branch": pr["headRefName"],
        "created": pr["createdAt"],
        "updated": pr["updatedAt"],
        "decision": pr["reviewDecision"] or "NONE",
        "ci": ci,
        "mergeable": pr["mergeable"],
        "size": {"add": pr["additions"], "del": pr["deletions"], "files": pr["changedFiles"]},
        "reviews": [{k: v for k, v in r.items() if k != "oid"} for r in reviews],
        "requested": requested,
        "my_review": mine_rv and mine_rv["state"],
        # head moved since your last review (catches rebases and force-pushes, unlike commit dates)
        "rereview": bool(mine_rv and mine_rv["oid"] and pr.get("headRefOid") and mine_rv["oid"] != pr["headRefOid"]),
        "ready": (pr["reviewDecision"] == "APPROVED" and ci in ("SUCCESS", "NONE")
                  and pr["mergeable"] == "MERGEABLE" and not pr["isDraft"]),
        "unresolved": sum(1 for t in threads["nodes"] if not t["isResolved"]),
        # only the first 100 threads are fetched; more exist past that
        "unresolved_more": threads.get("totalCount", 0) > len(threads["nodes"]),
        "ticket": (ticket.group(1) if ticket.re.groups else ticket.group(0)) if ticket else None,
    }
