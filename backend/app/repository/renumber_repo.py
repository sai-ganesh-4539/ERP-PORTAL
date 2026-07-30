# app/repository/renumber_repo.py
#
# Requirement: "Admin ID, User ID, Student ID, and Subject IDs should continue
# updating automatically after additions/deletions" and "Exam ID should be
# updated after every creation/deletion" - i.e. IDs should stay a dense,
# ascending sequence (no gaps) after every add/delete, except the permanent
# Super Admin, whose user_id and adm_id must always stay 1.
#
# All foreign keys that reference these primary keys are declared with
# `ON UPDATE CASCADE` (see 01_schema.sql), so renumbering a parent row's ID
# automatically ripples through to every table that references it.

from app.database import get_db


def _renumber(cur, table: str, pk_col: str, start: int = 1, exclude_ids: list[int] | None = None) -> None:
    """
    Reassign `pk_col` in `table` to a dense ascending sequence starting at
    `start`, preserving the existing relative order, while leaving any row
    whose id is in `exclude_ids` untouched (used to keep the Super Admin
    pinned at id = 1).
    """
    exclude_ids = exclude_ids or []
    exclude_clause = ""
    params: list = []
    if exclude_ids:
        exclude_clause = f"WHERE {pk_col} NOT IN %s"
        params = [tuple(exclude_ids)]

    # Phase 1: move every renumberable row to the negative range so the
    # phase-2 UPDATE never collides with an existing positive id.
    cur.execute(f"UPDATE {table} SET {pk_col} = -{pk_col} {exclude_clause}", params)

    # Phase 2: assign the final dense sequence, in original order, skipping
    # over any ids reserved by excluded rows.
    reserved = set(exclude_ids)
    cur.execute(f"SELECT {pk_col} FROM {table} WHERE {pk_col} < 0 ORDER BY {pk_col} DESC")
    ordered_old_ids = [-row[pk_col] for row in cur.fetchall()]

    next_id = start
    for old_id in ordered_old_ids:
        while next_id in reserved:
            next_id += 1
        cur.execute(f"UPDATE {table} SET {pk_col} = %s WHERE {pk_col} = %s", (next_id, -old_id))
        next_id += 1

    # Reset the SERIAL sequence so future inserts continue after the max id.
    cur.execute(
        f"""SELECT setval(
                pg_get_serial_sequence(%s, %s),
                COALESCE((SELECT MAX({pk_col}) FROM {table}), {start - 1}) + 1,
                false
            )""",
        (table, pk_col),
    )


def renumber_exams() -> None:
    with get_db() as conn:
        cur = conn.cursor()
        _renumber(cur, "exam_table", "exam_id", start=1)


def renumber_subjects() -> None:
    with get_db() as conn:
        cur = conn.cursor()
        _renumber(cur, "subject_table", "subject_id", start=1)


def renumber_students() -> None:
    with get_db() as conn:
        cur = conn.cursor()
        _renumber(cur, "student_table", "std_id", start=1)


def renumber_admins() -> None:
    """Renumber admin_table.adm_id, keeping the Super Admin pinned at 1."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT adm_id FROM admin_table a JOIN users u ON u.user_id = a.user_id WHERE u.is_super_admin")
        super_admin_ids = [row["adm_id"] for row in cur.fetchall()]
        _renumber(cur, "admin_table", "adm_id", start=1, exclude_ids=super_admin_ids)


def renumber_users() -> None:
    """Renumber users.user_id, keeping the Super Admin pinned at 1."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT user_id FROM users WHERE is_super_admin")
        super_admin_ids = [row["user_id"] for row in cur.fetchall()]
        _renumber(cur, "users", "user_id", start=1, exclude_ids=super_admin_ids)
