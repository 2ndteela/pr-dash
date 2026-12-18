"""Small helpers shared across modules: HTML escaping and private (0600) cache writes."""
import functools
import html
import os
from pathlib import Path

from .config import CACHE_DIR


def write_private(path, text):
    """Atomically write `text` to `path`, readable only by the user (dir 700, file 600)."""
    CACHE_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    CACHE_DIR.chmod(0o700)
    tmp = path.with_name(path.name + ".tmp")
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(tmp, 0o600)  # in case tmp already existed with looser perms
    tmp.replace(path)

def esc(v):
    return html.escape(str(v), quote=True)


@functools.lru_cache(maxsize=None)
def asset(name):
    """Text of a file under pr_dash/static/ (CSS and JS kept out of the Python source)."""
    return (Path(__file__).resolve().parent / "static" / name).read_text(encoding="utf-8")
