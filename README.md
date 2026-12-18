# pr-dash

A terminal-styled dashboard of the GitHub pull requests waiting on you, plus your own open PRs. Plain Python standard library, no dependencies beyond the [GitHub CLI](https://cli.github.com/).

- **Review queue**: open PRs requesting your review, with review state, CI, conflicts, unresolved threads, size and age
- **Your PRs**: everything you have open, with the same columns
- Filter by repo, grep titles and authors, sort by size or age (`/` focuses search, `r` reloads in `--serve` mode)
- Hides drafts and already-approved PRs, and optionally PRs from outside a team in specific repos
- Links ticket keys in PR titles (e.g. Jira) to your tracker
- Favicon and tab title show the queue count and state
- Flags PRs with new commits since your last review, and your own PRs that are ready to merge
- Holiday themes (Christmas countdown, New Year's fireworks, Pi Day, the Ides of March, solstices and more) and birthdays

## Requirements

- Python 3.11+, or Python 3.9–3.10 with [`tomli`](https://pypi.org/project/tomli/) (`pip3 install --user tomli`) if you use a config file
- [`gh`](https://cli.github.com/), logged in (`gh auth login`). Team filtering (`hide.team_only`) also needs the `read:org` scope: `gh auth refresh -s read:org`

## Install

```sh
git clone https://github.com/2ndteela/pr-dash.git
ln -s "$PWD/pr-dash/pr-dash" ~/.local/bin/pr-dash   # any directory on your PATH
```

## Usage

```sh
pr-dash              # write a snapshot to ~/.cache/pr-dash/index.html and open it
pr-dash --serve      # serve on http://localhost:8765; fresh data on every reload, auto-refresh every 5 min
pr-dash --json       # print the filtered PR data as JSON
pr-dash --summary    # one line, e.g. for a shell prompt or tmux: review[3] need:1 fail:1 · mine[1] ready:1
pr-dash --help       # all flags
```

## Configuration

Optional. Copy [`config.example.toml`](config.example.toml) to `config.toml` next to the script (git-ignored) or to `~/.config/pr-dash/config.toml`, and edit. `--config FILE` or `$PR_DASH_CONFIG` override both; the first one found wins. It covers:

| Section | What it controls |
| --- | --- |
| `port` | Port for `--serve` |
| `[hide]` | Hiding drafts and approved PRs; `[[hide.team_only]]` rules that only show PRs in given repos from members of a given team |
| `[tickets]` | Tracker URL and key pattern for linking tickets in PR titles |
| `[weather]` | Optional weather widget in the status bar: on/off, location, units |
| `[cache]` | How long team membership is cached |
| `[themes]` | Holiday themes on/off, which to skip, hemisphere, animations, and birthdays |

CLI flags and `PR_DASH_*` environment variables override the file.

### Shell prompt / tmux

Every fetch caches its result, so `--max-age` makes `--summary` instant when the data is recent:

```sh
pr-dash --summary --max-age 300   # reuse data up to 5 minutes old
```

In tmux: `set -g status-right '#(pr-dash --summary --max-age 300)'` with `status-interval 60`.

### Holiday themes

On by default. Each one adds a banner under the status bar and changes the accent color. They're described in [`config.example.toml`](config.example.toml). Preview any theme on any date:

```sh
pr-dash --theme christmas --date 2026-12-18
pr-dash --theme none        # turn themes off for one run
```

The `[x]` on a banner hides it for the rest of the day.

## Privacy and data

- All GitHub data comes from `gh`, using your existing login. pr-dash stores no tokens.
- Snapshots and the team-membership cache are written to `~/.cache/pr-dash/` (or `$XDG_CACHE_HOME/pr-dash/`), readable only by you.
- `--serve` listens on `127.0.0.1` only and rejects requests whose `Host` isn't `localhost` or `127.0.0.1`, so other websites can't read your PR data through it.
- **Weather is off by default.** If you turn it on, your location is sent to [Open-Meteo](https://open-meteo.com/) to fetch the forecast: either the place you configure (geocoded by Open-Meteo) or, if none, your browser's geolocation, which the browser asks permission for.

## Project layout

```
pr-dash                 launcher (symlink this onto your PATH); also: python3 -m pr_dash
pr_dash/
  cli.py                flags and the main entry point
  config.py             config file lookup, defaults, validation (CFG)
  github.py             gh CLI calls, GraphQL query, filtering, caches
  render.py             page HTML, rows, badges, stats, --summary line
  server.py             --serve (localhost only)
  weather.py            place / zip / lat,lon lookup
  util.py               escaping, private cache writes, static asset loading
  static/               style.css and app.js for the page
    themes/             shared theme CSS/JS and the larger per-theme assets
  themes/
    __init__.py         theme registry, priority order, picking today's theme
    pixel.py            pixel-art sprites as SVG
    christmas.py ...    one module per holiday (seasons.py has solstices and equinoxes)
```

To add a theme: create `pr_dash/themes/<name>.py` with a function decorated with `@theme("<name>")`, add the module to the import list at the bottom of `themes/__init__.py`, and place the name in `THEME_ORDER`.

## License

[MIT](LICENSE)
