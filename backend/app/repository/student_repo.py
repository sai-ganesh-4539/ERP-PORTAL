from app.database import get_db

STUDENT_COLUMNS = "std_id, user_id, first_name, last_name, phone_no, email_id, year_of_study, batch, course"
# Joined variant that also exposes the current plaintext password from users.user_password,
# for display in the admin dashboard.
STUDENT_COLUMNS_WITH_PASSWORD = (
    "s.std_id, s.user_id, s.first_name, s.last_name, s.phone_no, s.email_id, "
    "s.year_of_study, s.batch, s.course, u.user_password"
)


def find_all() -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {STUDENT_COLUMNS_WITH_PASSWORD}
               FROM student_table s JOIN users u ON u.user_id = s.user_id
               ORDER BY s.std_id"""
        )
        return cur.fetchall()


def find_by_id(std_id: int) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {STUDENT_COLUMNS_WITH_PASSWORD}
               FROM student_table s JOIN users u ON u.user_id = s.user_id
               WHERE s.std_id = %s""",
            (std_id,),
        )
        return cur.fetchone()


def find_by_user_id(user_id: int) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {STUDENT_COLUMNS_WITH_PASSWORD}
               FROM student_table s JOIN users u ON u.user_id = s.user_id
               WHERE s.user_id = %s""",
            (user_id,),
        )
        return cur.fetchone()


def find_by_course_year_batch(course: str, year_of_study: str, batch: int) -> list[dict]:
    """Students matching a Course + Year of study + Batch combination
    (used to drive the Marksheet Entry student picker)."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {STUDENT_COLUMNS_WITH_PASSWORD}
               FROM student_table s JOIN users u ON u.user_id = s.user_id
               WHERE s.course = %s AND s.year_of_study = %s AND s.batch = %s
               ORDER BY s.std_id""",
            (course, year_of_study, batch),
        )
        return cur.fetchall()


def find_distinct_batches(course: str, year_of_study: str) -> list[int]:
    """Distinct batches on record for a given Course + Year of study."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            """SELECT DISTINCT batch FROM student_table
               WHERE course = %s AND year_of_study = %s AND batch IS NOT NULL
               ORDER BY batch DESC""",
            (course, year_of_study),
        )
        return [row["batch"] for row in cur.fetchall()]


def update(std_id: int, data: dict) -> dict | None:
    if not data:
        return None

    set_clause = ", ".join(f"{key} = %s" for key in data)
    values = list(data.values()) + [std_id]

    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"UPDATE student_table SET {set_clause} WHERE std_id = %s RETURNING {STUDENT_COLUMNS}",
            values,
        )
        return cur.fetchone()


def delete_by_user_id(user_id: int) -> None:
    """Delete user (cascades to student_table)."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM users WHERE user_id = %s", (user_id,))


def find_marksheet(std_id: int) -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            """SELECT exam_id, exam_name, exam_month, exam_year, subject_id, subject_name,
                      max_marks, marks_obtained, passing_marks, subject_result
               FROM student_marksheet_view WHERE std_id = %s
               ORDER BY exam_year DESC, exam_id, subject_id""",
            (std_id,),
        )
        return cur.fetchall()
