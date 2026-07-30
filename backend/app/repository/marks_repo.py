from app.database import get_db

MARKSHEET_COLUMNS = "id, std_id, exam_id, subject_id, marks_obtained"

VIEW_COLUMNS = """marksheet_id, std_id, first_name, last_name, student_course,
                   student_year_of_study, student_batch, exam_id, exam_name,
                   exam_year_of_study, exam_month, exam_year, exam_course,
                   subject_id, subject_name, max_marks, marks_obtained,
                   passing_marks, subject_result"""


def find_all() -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"SELECT {MARKSHEET_COLUMNS} FROM marksheet_table ORDER BY std_id, exam_id, subject_id"
        )
        return cur.fetchall()


def find_by_id(marksheet_id: int) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"SELECT {MARKSHEET_COLUMNS} FROM marksheet_table WHERE id = %s",
            (marksheet_id,),
        )
        return cur.fetchone()


def find_by_student_exam_subject(std_id: int, exam_id: int, subject_id: int) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {MARKSHEET_COLUMNS} FROM marksheet_table
               WHERE std_id = %s AND exam_id = %s AND subject_id = %s""",
            (std_id, exam_id, subject_id),
        )
        return cur.fetchone()


def find_marksheet_view(std_id: int) -> list[dict]:
    """Get full marksheet using the joined view (includes student + exam + subject names)."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {VIEW_COLUMNS} FROM student_marksheet_view
               WHERE std_id = %s
               ORDER BY exam_year DESC, exam_id, subject_id""",
            (std_id,),
        )
        return cur.fetchall()


def find_all_marksheet_view() -> list[dict]:
    """Get all marksheet rows (one per student/exam/subject) using the joined view."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {VIEW_COLUMNS} FROM student_marksheet_view
               ORDER BY std_id, exam_year DESC, exam_id, subject_id"""
        )
        return cur.fetchall()


def find_view_by_student_and_exam(std_id: int, exam_id: int) -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {VIEW_COLUMNS} FROM student_marksheet_view
               WHERE std_id = %s AND exam_id = %s
               ORDER BY subject_id""",
            (std_id, exam_id),
        )
        return cur.fetchall()


def find_view_by_marksheet_id(marksheet_id: int) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {VIEW_COLUMNS} FROM student_marksheet_view
               WHERE marksheet_id = %s""",
            (marksheet_id,),
        )
        return cur.fetchone()


def bulk_upsert(std_id: int, exam_id: int, subject_marks: dict[int, float]) -> list[dict]:
    """
    Insert or update marks for several subjects of one student/exam in a
    single transaction (used by the Marksheet Entry screen, which now shows
    one field per subject instead of a fixed Subject 1/2/3).
    """
    results = []
    with get_db() as conn:
        cur = conn.cursor()
        for subject_id, marks in subject_marks.items():
            cur.execute(
                """INSERT INTO marksheet_table (std_id, exam_id, subject_id, marks_obtained)
                   VALUES (%s, %s, %s, %s)
                   ON CONFLICT (std_id, exam_id, subject_id)
                   DO UPDATE SET marks_obtained = EXCLUDED.marks_obtained
                   RETURNING id, std_id, exam_id, subject_id, marks_obtained""",
                (std_id, exam_id, subject_id, marks),
            )
            results.append(cur.fetchone())
    return results


def update(marksheet_id: int, marks_obtained: float) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            """UPDATE marksheet_table
               SET marks_obtained = %s
               WHERE id = %s
               RETURNING id, std_id, exam_id, subject_id, marks_obtained""",
            (marks_obtained, marksheet_id),
        )
        return cur.fetchone()


def delete(marksheet_id: int) -> bool:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM marksheet_table WHERE id = %s", (marksheet_id,))
        return cur.rowcount > 0
