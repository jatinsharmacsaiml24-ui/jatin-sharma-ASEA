import os
import sqlite3
from pathlib import Path

# ---------------------------------------------------------------------------
# SQLite connection handling
# ---------------------------------------------------------------------------
# DATABASE_URL can be a full SQLite URI (e.g. sqlite:///./app.db) or a plain
# filesystem path.  We default to a local file named `app.db` in the project
# root.
# ---------------------------------------------------------------------------

def _resolve_path(url: str) -> str:
    """Return a filesystem path from a SQLite URL or plain path."""
    if url.startswith('sqlite:///'):
        # Strip the leading scheme – keep the relative/absolute path
        return url.replace('sqlite:///', '', 1)
    return url

# Environment variable name follows the rule in the prompt.
_DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///./app.db')
_DB_PATH = _resolve_path(_DATABASE_URL)

# Ensure the directory exists so SQLite can create the file.
Path(_DB_PATH).parent.mkdir(parents=True, exist_ok=True)

def get_connection() -> sqlite3.Connection:
    """Return a new SQLite connection with `row_factory` set to dict‑like rows."""
    conn = sqlite3.connect(_DB_PATH, detect_types=sqlite3.PARSE_DECLTYPES)
    conn.row_factory = sqlite3.Row
    return conn

# Exported for convenience in other modules.
__all__ = ['get_connection']