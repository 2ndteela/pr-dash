"""Small helpers shared across modules: HTML escaping and private (0600) cache writes."""
import functools
import html
import os
import tempfile
from pathlib import Path

from .config import CACHE_DIR


def write_private(path, text):
    """Atomically write `text` to `path`, readable only by the user (dir 700, file 600)."""
    CACHE_DIR.mkdir(mode=0o700, parents=True, exist_ok=True)
    CACHE_DIR.chmod(0o700)
    # Unique temp file (O_EXCL, 0600) so concurrent writers (--serve threads) never share one.
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise

def esc(v):
    return html.escape(str(v), quote=True)


@functools.lru_cache(maxsize=None)
def asset(name):
    """Text of a file under pr_dash/static/ (CSS and JS kept out of the Python source)."""
    return (Path(__file__).resolve().parent / "static" / name).read_text(encoding="utf-8")
