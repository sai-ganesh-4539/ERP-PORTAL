from app.database import get_db


def find_user_by_username(username: str) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT user_id, user_name, user_password, designation, is_approved, is_super_admin"
            " FROM users WHERE user_name = %s",
            (username,),
        )
        return cur.fetchone()


def find_user_by_id(user_id: int) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT user_id, user_name, designation, is_approved, is_super_admin"
            " FROM users WHERE user_id = %s",
            (user_id,),
        )
        return cur.fetchone()


def find_pending_users() -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT user_id, user_name, designation, created_at "
            "FROM users WHERE is_approved = false ORDER BY created_at"
        )
        return cur.fetchall()


def approve_user(user_id: int) -> bool:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE users SET is_approved = true WHERE user_id = %s AND is_approved = false",
            (user_id,),
        )
        return cur.rowcount > 0


def find_pending_users_with_profile() -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            """SELECT u.user_id,
                       u.user_name,
                       u.designation,
                       u.created_at,
                       COALESCE(s.first_name, a.first_name) AS first_name,
                       COALESCE(s.last_name, a.last_name) AS last_name,
                       COALESCE(s.phone_no, a.phone_no) AS phone_no,
                       COALESCE(s.email_id, a.email_id) AS email_id,
                       s.year_of_study,
                       s.batch,
                       s.course
               FROM users u
               LEFT JOIN student_table s ON u.user_id = s.user_id
               LEFT JOIN admin_table a ON u.user_id = a.user_id
               WHERE u.is_approved = false
               ORDER BY u.created_at"""
        )
        return cur.fetchall()


def create_user(
    username: str,
    hashed_password: str,
    designation: str,
    is_approved: bool = False,
    is_super_admin: bool = False,
    first_name: str | None = None,
    last_name: str | None = None,
    phone_no: str | None = None,
    email_id: str | None = None,
    year_of_study: str | None = None,
    course: str | None = None,
    batch: int | None = None,
) -> int:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO users (user_name, user_password, designation, is_approved, is_super_admin)
               VALUES (%s, %s, %s, %s, %s) RETURNING user_id""",
            (username, hashed_password, designation, is_approved, is_super_admin),
        )
        user_id = cur.fetchone()["user_id"]

        insert_first_name = first_name or username
        if designation == "student":
            cur.execute(
                """INSERT INTO student_table (user_id, first_name, last_name, phone_no, email_id, year_of_study, batch, course)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                (user_id, insert_first_name, last_name, phone_no, email_id, year_of_study, batch, course),
            )
        elif designation == "admin":
            cur.execute(
                """INSERT INTO admin_table (user_id, first_name, last_name, phone_no, email_id)
                   VALUES (%s, %s, %s, %s, %s)""",
                (user_id, insert_first_name, last_name, phone_no, email_id),
            )

        return user_id


def get_super_admin() -> dict | None:
    """The permanent Super Admin row (there should only ever be one)."""
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "SELECT user_id, user_name, user_password FROM users WHERE is_super_admin = true LIMIT 1"
        )
        return cur.fetchone()


def update_password(user_id: int, new_password: str) -> None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            "UPDATE users SET user_password = %s WHERE user_id = %s",
            (new_password, user_id),
        )
