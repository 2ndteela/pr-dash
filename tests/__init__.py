"""Point the cache at a temp dir before any test imports pr_dash (config.CACHE_DIR is read at import)."""
import os
import tempfile

os.environ["XDG_CACHE_HOME"] = tempfile.mkdtemp(prefix="pr-dash-test-")
