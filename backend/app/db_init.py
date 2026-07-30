import time
from pathlib import Path

from app.database import get_db

REPO_ROOT = Path(__file__).resolve().parent.parent


def _table_exists(cursor, table_name: str) -> bool:
    cursor.execute(
        "SELECT EXISTS (SELECT 1 FROM information_schema.tables WHERE table_name = %s)",
        (table_name,)
    )
    return cursor.fetchone()["exists"]


def _split_sql_statements(sql: str) -> list[str]:
    """
    Split a SQL script into individual statements on top-level semicolons,
    without splitting inside dollar-quoted blocks (e.g. `$$ ... $$` function
    bodies), which themselves contain semicolons.
    """
    statements = []
    buffer = []
    dollar_tag = None  # None when outside a dollar-quoted block, else e.g. "$$"
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        if dollar_tag is None and ch == "$":
            # Try to match a dollar-quote tag: $$ or $tag$
            j = sql.find("$", i + 1)
            if j != -1 and all(c.isalnum() or c == "_" for c in sql[i + 1:j]):
                dollar_tag = sql[i:j + 1]
                buffer.append(dollar_tag)
                i = j + 1
                continue
        elif dollar_tag is not None and sql.startswith(dollar_tag, i):
            buffer.append(dollar_tag)
            i += len(dollar_tag)
            dollar_tag = None
            continue

        if dollar_tag is None and ch == ";":
            stmt = "".join(buffer).strip()
            if stmt:
                statements.append(stmt)
            buffer = []
            i += 1
            continue

        buffer.append(ch)
        i += 1

    tail = "".join(buffer).strip()
    if tail:
        statements.append(tail)
    return statements


def _run_sql_file(cursor, path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    for stmt in _split_sql_statements(sql):
        cursor.execute(stmt)


def init_db() -> None:
    """Initialize the database schema and seed data when the backend starts."""
    with get_db() as conn:
        cur = conn.cursor()
        if _table_exists(cur, "users"):
            return

        # users table doesn't exist yet -> apply schema then seed data,
        # in the same connection/transaction so get_db() commits once at the end.
        _run_sql_file(cur, REPO_ROOT / "01_schema.sql")
        _run_sql_file(cur, REPO_ROOT / "02_seed_data.sql")


def wait_for_db(timeout: int = 60) -> None:
    """Wait until the PostgreSQL database is ready to accept connections."""
    end_time = time.time() + timeout
    while time.time() < end_time:
        try:
            with get_db():
                return
        except Exception:
            time.sleep(1)
    raise RuntimeError("Timed out waiting for the database to become available.")
