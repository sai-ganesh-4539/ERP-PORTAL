from app.database import get_db

SUBJECT_COLUMNS = "subject_id, subject_name, course, year_of_study, batch, max_marks"


def find_all() -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(f"SELECT {SUBJECT_COLUMNS} FROM subject_table ORDER BY subject_id")
        return cur.fetchall()


def find_by_id(subject_id: int) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(f"SELECT {SUBJECT_COLUMNS} FROM subject_table WHERE subject_id = %s", (subject_id,))
        return cur.fetchone()


def find_by_course_year_batch(course: str, year_of_study: str, batch: int) -> list[dict]:
    """The subjects that automatically populate Marksheet Entry once
    Course + Year + Batch are picked."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {SUBJECT_COLUMNS} FROM subject_table
               WHERE course = %s AND year_of_study = %s AND batch = %s
               ORDER BY subject_id""",
            (course, year_of_study, batch),
        )
        return cur.fetchall()


def find_by_natural_key(subject_name: str, course, year_of_study, batch) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {SUBJECT_COLUMNS} FROM subject_table
               WHERE subject_name = %s
                 AND course IS NOT DISTINCT FROM %s
                 AND year_of_study IS NOT DISTINCT FROM %s
                 AND batch IS NOT DISTINCT FROM %s""",
            (subject_name, course, year_of_study, batch),
        )
        return cur.fetchone()


def create(subject_name: str, course=None, year_of_study=None, batch=None, max_marks: float = 100) -> dict:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""INSERT INTO subject_table (subject_name, course, year_of_study, batch, max_marks)
               VALUES (%s, %s, %s, %s, %s) RETURNING {SUBJECT_COLUMNS}""",
            (subject_name, course, year_of_study, batch, max_marks),
        )
        return cur.fetchone()


def update(subject_id: int, data: dict) -> dict | None:
    if not data:
        return None

    set_clause = ", ".join(f"{key} = %s" for key in data)
    values = list(data.values()) + [subject_id]

    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"UPDATE subject_table SET {set_clause} WHERE subject_id = %s RETURNING {SUBJECT_COLUMNS}",
            values,
        )
        return cur.fetchone()


def delete(subject_id: int) -> bool:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM subject_table WHERE subject_id = %s", (subject_id,))
        return cur.rowcount > 0
