"""Fetching PRs through the GitHub CLI: the GraphQL query, team-membership cache, filtering, row shaping."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import json
import subprocess
import time

from .config import CFG, DATA_CACHE, TEAMS_CACHE
from .util import write_private


QUERY = """
query($q: String!, $mine: String!) {
  viewer { login }
  review: search(query: $q, type: ISSUE, first: 100) { nodes { ...PR } }
  mine: search(query: $mine, type: ISSUE, first: 100) { nodes { ...PR } }
}
fragment PR on PullRequest {
        number title url isDraft createdAt updatedAt
        additions deletions changedFiles mergeable reviewDecision headRefName
        author { login }
        repository { nameWithOwner name }
        commits(last: 1) { nodes { commit { committedDate statusCheckRollup { state } } } }
        latestReviews(first: 20) { nodes { author { login } state submittedAt } }
        reviewRequests(first: 20) { nodes { requestedReviewer {
          ... on User { login } ... on Team { slug } } } }
        comments { totalCount }
        reviewThreads(first: 100) { nodes { isResolved } }
}
"""

def gh(*args):
    r = subprocess.run(["gh", *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr.strip())
    return r.stdout

def team_members(team):
    org, slug = team.split("/")
    out = gh("api", f"orgs/{org}/teams/{slug}/members", "--paginate", "-q", ".[].login")
    return {l.strip().lower() for l in out.splitlines() if l.strip()}

def all_team_members(teams):
    """{team: members} for each "org/slug", served from TEAMS_CACHE when younger than cache.teams_ttl_hours."""
    ttl = CFG["cache"]["teams_ttl_hours"] * 3600
    try:
        cache = json.loads(TEAMS_CACHE.read_text()) if ttl else {}
    except (OSError, ValueError):
        cache = {}
    now = time.time()
    fresh = {t: set(cache[t]["members"]) for t in teams
             if isinstance(cache.get(t), dict) and now - cache[t].get("at", 0) < ttl}
    stale = [t for t in teams if t not in fresh]
    if stale:
        with ThreadPoolExecutor(len(stale)) as pool:
            fresh.update(zip(stale, pool.map(team_members, stale)))
        if ttl:
            cache.update({t: {"at": now, "members": sorted(fresh[t])} for t in stale})
            write_private(TEAMS_CACHE, json.dumps(cache))
    return fresh

def fetch():
    hide = CFG["hide"]
    teams = sorted({rule["team"] for rule in hide["team_only"]})
    with ThreadPoolExecutor(2) as pool:
        prs = pool.submit(gh, "api", "graphql", "-f", f"query={QUERY}",
                          "-f", "q=is:pr is:open archived:false review-requested:@me",
                          "-f", "mine=is:pr is:open archived:false author:@me")
        members = pool.submit(all_team_members, teams) if teams else None
        data = json.loads(prs.result())["data"]
        members = members.result() if members else {}
    me = data["viewer"]["login"]
    team_only = {}  # repo (lowercase) -> set of allowed authors
    for rule in hide["team_only"]:
        for repo in rule["repos"]:
            team_only.setdefault(repo.lower(), set()).update(members[rule["team"]])
    shown, hidden = [], []
    for pr in data["review"]["nodes"]:
        if not pr:
            continue
        row = to_row(pr, me)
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
    mine = sorted((to_row(pr, me) for pr in data["mine"]["nodes"] if pr), key=lambda r: r["created"])
    return {"me": me, "generated": datetime.now(timezone.utc).isoformat(),
            "shown": shown, "hidden": hidden, "mine": mine}

def get_data(max_age=0):
    """fetch(), or the cached result if it's younger than max_age seconds. Every real fetch refreshes the cache."""
    if max_age:
        try:
            if time.time() - DATA_CACHE.stat().st_mtime < max_age:
                return json.loads(DATA_CACHE.read_text())
        except (OSError, ValueError):
            pass
    data = fetch()
    write_private(DATA_CACHE, json.dumps(data))
    return data

def to_row(pr, me):
        author = (pr["author"] or {}).get("login", "ghost")
        repo = pr["repository"]["nameWithOwner"]
        commit = (pr["commits"]["nodes"] or [{}])[0].get("commit") or {}
        reviews = [
            {"by": r["author"]["login"], "state": r["state"], "at": r.get("submittedAt")}
            for r in pr["latestReviews"]["nodes"] if r.get("author")
        ]
        requested = [
            n["requestedReviewer"].get("login") or "@" + n["requestedReviewer"].get("slug", "?")
            for n in pr["reviewRequests"]["nodes"] if n.get("requestedReviewer")
        ]
        mine_rv = next((r for r in reviews if r["by"].lower() == me.lower()), None)
        mine = mine_rv and mine_rv["state"]
        head_at = commit.get("committedDate")
        ci = (commit.get("statusCheckRollup") or {}).get("state") or "NONE"
        ticket = CFG["tickets"]["re"].search(pr["title"]) if CFG["tickets"]["url"] else None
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
            "reviews": reviews,
            "requested": requested,
            "my_review": mine,
            # new commits since your last review (ISO-8601 UTC strings compare correctly)
            "rereview": bool(mine_rv and mine_rv["at"] and head_at and head_at > mine_rv["at"]),
            "ready": (pr["reviewDecision"] == "APPROVED" and ci in ("SUCCESS", "NONE")
                      and pr["mergeable"] == "MERGEABLE" and not pr["isDraft"]),
            "comments": pr["comments"]["totalCount"],
            "unresolved": sum(1 for t in pr["reviewThreads"]["nodes"] if not t["isResolved"]),
            "ticket": (ticket.group(1) if ticket.re.groups else ticket.group(0)) if ticket else None,
        }
