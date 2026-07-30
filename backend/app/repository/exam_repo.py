from typing import Optional
from app.database import get_db

EXAM_COLUMNS = "exam_id, exam_name, year_of_study, month, year, course"


def find_all() -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(f"SELECT {EXAM_COLUMNS} FROM exam_table ORDER BY exam_id")
        return cur.fetchall()


def find_by_id(exam_id: int) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(f"SELECT {EXAM_COLUMNS} FROM exam_table WHERE exam_id = %s", (exam_id,))
        return cur.fetchone()


def find_by_course(course: str) -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"SELECT {EXAM_COLUMNS} FROM exam_table WHERE course = %s ORDER BY exam_id",
            (course,),
        )
        return cur.fetchall()


def find_by_course_year(course: str, year_of_study: str) -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {EXAM_COLUMNS} FROM exam_table
               WHERE course = %s AND year_of_study = %s ORDER BY exam_id""",
            (course, year_of_study),
        )
        return cur.fetchall()


def find_by_natural_key(exam_name: str, year_of_study: Optional[str], month: str, year: int,
                         course: Optional[str]) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {EXAM_COLUMNS} FROM exam_table
               WHERE exam_name = %s
                 AND year_of_study IS NOT DISTINCT FROM %s
                 AND month = %s
                 AND year = %s
                 AND course IS NOT DISTINCT FROM %s""",
            (exam_name, year_of_study, month, year, course),
        )
        return cur.fetchone()


def create(exam_name: str, year_of_study: Optional[str], month: str, year: int,
           course: Optional[str] = None) -> dict:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""INSERT INTO exam_table (exam_name, year_of_study, month, year, course)
               VALUES (%s, %s, %s, %s, %s) RETURNING {EXAM_COLUMNS}""",
            (exam_name, year_of_study, month, year, course),
        )
        return cur.fetchone()


def update(exam_id: int, data: dict) -> dict | None:
    if not data:
        return None

    set_clause = ", ".join(f"{key} = %s" for key in data)
    values = list(data.values()) + [exam_id]

    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"UPDATE exam_table SET {set_clause} WHERE exam_id = %s RETURNING {EXAM_COLUMNS}",
            values,
        )
        return cur.fetchone()


def delete(exam_id: int) -> bool:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM exam_table WHERE exam_id = %s", (exam_id,))
        return cur.rowcount > 0
