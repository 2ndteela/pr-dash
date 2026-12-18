"""HTML rendering: rows, badges, stat boxes, favicon, counts, the one-line summary, and the full page."""
import json
import urllib.parse
import urllib.request
from datetime import date, datetime, timedelta, timezone

from .themes import PARTICLE_JS, THEME_CSS, pick_theme
from .util import asset, esc


def age(iso):
    d = max(timedelta(0), datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00")))
    if d.days >= 1:
        return f"{d.days}d"
    h = d.seconds // 3600
    return f"{h}h" if h else f"{d.seconds // 60}m"

BADGE = {
    "REVIEW_REQUIRED": ("NEEDS REVIEW", "warn"),
    "CHANGES_REQUESTED": ("CHANGES REQ", "bad"),
    "APPROVED": ("APPROVED", "good"),
    "NONE": ("NO REVIEWS", "muted"),
    "SUCCESS": ("PASS", "good"),
    "FAILURE": ("FAIL", "bad"),
    "ERROR": ("ERROR", "bad"),
    "PENDING": ("RUNNING", "warn"),
    "EXPECTED": ("WAITING", "warn"),
    "CONFLICTING": ("CONFLICT", "bad"),
}

REVIEW_ICON = {"APPROVED": "+", "CHANGES_REQUESTED": "x", "COMMENTED": "~", "DISMISSED": "-", "PENDING": "."}

def badge(key):
    label, cls = BADGE.get(key, (key.upper(), "muted"))
    return f'<span class="b {cls}">[{esc(label)}]</span>'

def row_html(r, ticket_url=""):
    reviews = " ".join(
        f'<span class="rv {esc(v["state"].lower())}" title="{esc(v["state"])}">{REVIEW_ICON.get(v["state"], "?")}{esc(v["by"])}</span>'
        for v in r["reviews"]
    ) or '<span class="muted">--</span>'
    pending = ", ".join(esc(x) for x in r["requested"])
    ticket = f'<a href="{esc(ticket_url + r["ticket"])}">{esc(r["ticket"])}</a>' if r["ticket"] and ticket_url else ""
    mine = f'<div class="small">you: {esc(r["my_review"].lower().replace("_", " "))}</div>' if r["my_review"] else ""
    conflicts = badge("CONFLICTING") if r["mergeable"] == "CONFLICTING" else ""
    draft = '<span class="b muted">[DRAFT]</span> ' if r.get("draft") else ""
    more = r.get("unresolved_more")
    threads = (f'<span class="b bad" title="unresolved review threads{" (only the first 100 threads checked)" if more else ""}">'
               f'[{r["unresolved"]}{"+" if more else ""} OPEN]</span>') if r["unresolved"] or more else ""
    flags = ('<span class="b good" title="approved, CI passing, no conflicts">[READY TO MERGE]</span> ' if r.get("ready") else "") + \
            ('<span class="b warn" title="new commits since your last review">[NEW COMMITS]</span> ' if r.get("rereview") else "")
    days = (datetime.now(timezone.utc) - datetime.fromisoformat(r["created"].replace("Z", "+00:00"))).days
    stale = " stale" if days >= 7 else ""
    return f"""<tr data-repo="{esc(r['repo'])}" data-created="{esc(r['created'])}" data-updated="{esc(r['updated'])}"
  data-size="{r['size']['add'] + r['size']['del']}" data-hidden="{esc(r.get('hidden') or '')}">
<td><div class="repo">{esc(r['repo'])}/</div><a class="num" href="{esc(r['url'])}">#{r['number']}</a></td>
<td><a class="title" href="{esc(r['url'])}">{esc(r['title'])}</a>
  <div class="small">@{esc(r['author'])} <span class="dim">on</span> <span class="branch">{esc(r['branch'])}</span> {(' ' + ticket) if ticket else ''}</div></td>
<td>{flags}{draft}{badge(r['decision'])} {threads}{mine}</td>
<td>{badge(r['ci'])} {conflicts}</td>
<td>{reviews}{f'<div class="small">waiting: {pending}</div>' if pending else ''}</td>
<td class="nowrap"><span class="add">+{r['size']['add']}</span> <span class="del">-{r['size']['del']}</span><div class="small">{r['size']['files']}f</div></td>
<td class="nowrap{stale}" title="{esc(r['created'])}">{age(r['created'])}<div class="small">upd {age(r['updated'])}</div></td>
</tr>"""

def stat(n, label, cls="", fmt=None):
    return f'<div class="stat"><b class="{cls}">{esc(fmt(n)) if fmt else f"{n:02d}"}</b><span>{esc(label)}</span></div>'

def favicon(counts):
    """Terminal-style PR glyph; corner dot = queue state (red: changes/failing, amber: needs review, none: clear)."""
    dot = "#f85149" if counts["changes"] or counts["failing"] else "#d29922" if counts["needs"] else None
    badge = f'<circle cx="25" cy="7" r="5.5" fill="{dot}" stroke="#07090c" stroke-width="2"/>' if dot else ""
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 32 32">'
           '<rect x="1" y="1" width="30" height="30" rx="6" fill="#0d1117" stroke="#1f262e" stroke-width="2"/>'
           '<g fill="none" stroke="#3fb950" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">'
           '<circle cx="10" cy="9" r="3"/><circle cx="10" cy="23" r="3"/><circle cx="22" cy="23" r="3"/>'
           '<path d="M10 12v8M22 20v-6a3 3 0 0 0-3-3h-4M17.5 8.5 15 11l2.5 2.5"/></g>'
           f'{badge}</svg>')
    return "data:image/svg+xml," + urllib.parse.quote(svg)

def tally(data):
    """(review-queue counts, my-PR counts) shared by the page and --summary."""
    counts = {
        "total": len(data["shown"]),
        "needs": sum(r["decision"] in ("REVIEW_REQUIRED", "NONE") for r in data["shown"]),
        "changes": sum(r["decision"] == "CHANGES_REQUESTED" for r in data["shown"]),
        "failing": sum(r["ci"] in ("FAILURE", "ERROR") for r in data["shown"]),
        "rereview": sum(bool(r.get("rereview")) for r in data["shown"]),
    }
    mine_counts = {
        "total": len(data["mine"]),
        "ready": sum(bool(r.get("ready")) for r in data["mine"]),
        "approved": sum(r["decision"] == "APPROVED" for r in data["mine"]),
        "changes": sum(r["decision"] == "CHANGES_REQUESTED" for r in data["mine"]),
        "failing": sum(r["ci"] in ("FAILURE", "ERROR") for r in data["mine"]),
    }
    return counts, mine_counts

def summary_line(data):
    """One line for shell prompts / tmux: 'review[3] need:1 chg:2 fail:1 new:1 · mine[1] ready:1'."""
    c, m = tally(data)
    part = lambda label, n: f" {label}:{n}" if n else ""
    return (f"review[{c['total']}]{part('need', c['needs'])}{part('chg', c['changes'])}{part('fail', c['failing'])}"
            f"{part('new', c['rereview'])} · mine[{m['total']}]{part('ready', m['ready'])}{part('chg', m['changes'])}"
            f"{part('fail', m['failing'])}")

def render(data, cfg, live=False, theme=None, today=None):
    """Full page. theme: forced theme name or "none" (--theme); today: date override (--date)."""
    counts, mine_counts = tally(data)
    url = cfg["tickets"]["url"]
    head = "<tr><th>PR</th><th>TITLE</th><th>REVIEW</th><th>CI</th><th>REVIEWERS</th><th data-sort='size'>SIZE</th><th data-sort='created'>AGE</th></tr>"
    rows = "\n".join(row_html(r, url) for r in data["shown"]) or '<tr><td colspan="7" class="empty">&gt; nothing waiting on you. go outside.</td></tr>'
    mine_rows = "\n".join(row_html(r, url) for r in data["mine"]) or '<tr><td colspan="7" class="empty">&gt; no open PRs.</td></tr>'
    repos = sorted({r["repo"] for r in data["shown"] + data["mine"]})
    hidden_rows = "\n".join(
        f'<li><span class="b muted">[{esc(r["hidden"]).upper()}]</span> <a href="{esc(r["url"])}">{esc(r["repo"])}#{r["number"]}</a> {esc(r["title"])} <span class="muted">@{esc(r["author"])}</span></li>'
        for r in data["hidden"]
    )
    gen = datetime.fromisoformat(data["generated"]).astimezone().strftime("%H:%M:%S")
    every = cfg["refresh_minutes"] if live else 0
    auto = f' <span class="dim">· auto in <span id="next">{every}:00</span></span>' if every else ""
    refresh = '<a class="key" href="/" target="_self" onclick="saveState()">[R]efresh</a>' if live else '<span class="muted">run <span class="branch">pr-dash</span> to refresh</span>'
    repo_opts = "".join(f'<option>{esc(x)}</option>' for x in repos)
    latlon = cfg["weather"].get("latlon", "")
    today = today or date.today()
    th = pick_theme(today, {"cfg": cfg, "force": theme, "counts": counts, "me": data["me"]}) or {}
    accent = th.get("accent", "#3fb950")
    theme_js = json.dumps({"name": th.get("name", ""), "day": today.isoformat(), "particles": th.get("particles"),
                           "anim": cfg["themes"]["animations"]}).replace("</", "<\\/")
    banner = (f'<div class="holiday" id="holiday"><a class="hx" href="#" target="_self" title="hide for today">[x]</a>'
              f'{th["banner"]}</div>') if th.get("banner") else ""
    st = lambda n, label, cls="": stat(n, label, cls, th.get("numfmt"))
    if not data["shown"] and th.get("empty"):
        rows = f'<tr><td colspan="7" class="empty">&gt; {esc(th["empty"])}</td></tr>'
    wx = cfg["weather"]
    celsius = wx["units"] == "celsius"
    hide = cfg["hide"]
    reasons = (["approved"] if hide["approved"] else []) + (["drafts"] if hide["drafts"] else []) + [
        "non-team " + ", ".join(r.split("/")[1] for r in rule["repos"]) for rule in hide["team_only"]]
    hidden_block = (f'<details><summary>{len(data["hidden"])} hidden ({esc(", ".join(reasons))})</summary>'
                    f'<ul>{hidden_rows}</ul></details>') if reasons else ""
    me = esc(data["me"])
    trunc = data.get("truncated") or {}
    cut = lambda k: (f'<div class="meta bad">showing 100 of {trunc[k]}: GitHub search caps results at 100</div>'
                     if k in trunc else "")
    pd_js = json.dumps({"live": live, "every": every,
                        "wx": {"on": wx["enabled"], "celsius": celsius, "latlon": latlon}}).replace("</", "<\\/")
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>[{counts['total']}] pr-dash</title>
<link rel="icon" type="image/svg+xml" href="{favicon(counts)}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<base target="_blank">
<style>
{asset('style.css')}{THEME_CSS}
{th.get('css', '')}
:root{{--accent:{accent}}}
</style></head><body class="{"" if cfg["themes"]["animations"] else "noanim"}">
<div class="bar">
  <span class="tag">pr-dash{esc(th.get("tag", ""))}</span>
  <a class="win on" href="#review" target="_self" title="PRs waiting on your review">review[{counts['total']}]</a>
  <a class="win" href="#mine" target="_self" title="your open PRs">mine[{mine_counts['total']}]</a>
  <span class="sp"></span>
  <span class="seg wx" id="wx">wx: locating…</span>
  <span class="seg muted" id="date"></span>
  <span class="seg clock" id="clock">--:--:--</span>
</div>

{banner}
<div class="prompt" id="review"><span class="u">{me}@github</span>:<span class="p">~/reviews</span>$ <span class="c">gh pr list --review-requested=@me</span></div>
<div class="meta">fetched {esc(gen)} · {counts['total']} open · {refresh}{auto}</div>
<div class="stats">
{st(counts['total'], 'in queue')}
{st(counts['needs'], 'need review', 'warn')}
{st(counts['changes'], 'changes req', 'bad')}
{st(counts['failing'], 'failing ci', 'bad')}
{st(counts['rereview'], 'new commits', 'warn')}
</div>
<div class="controls">
  <label>repo: <select id="repo"><option value="">*</option>{repo_opts}</select></label>
  <label>grep: <input id="q" placeholder="title / author" size="28"></label>
</div>
{cut('review')}<table><thead>{head}</thead><tbody class="rows">{rows}</tbody></table>
{hidden_block}

<h2 id="mine">MY OPEN PRS</h2>
<div class="prompt"><span class="u">{me}@github</span>:<span class="p">~/mine</span>$ <span class="c">gh pr list --author=@me</span></div>
<div class="stats">
{st(mine_counts['total'], 'open')}
{st(mine_counts['ready'], 'ready to merge', 'good')}
{st(mine_counts['approved'], 'approved', 'good')}
{st(mine_counts['changes'], 'changes req', 'bad')}
{st(mine_counts['failing'], 'failing ci', 'bad')}
</div>
{cut('mine')}<table><thead>{head}</thead><tbody class="rows">{mine_rows}</tbody></table>
<div class="foot">-- END OF TRANSMISSION --</div>
<script>
const PD={pd_js};
{asset('app.js')}const THEME={theme_js};
{PARTICLE_JS}
{th.get('js', '')}
</script></body></html>"""
