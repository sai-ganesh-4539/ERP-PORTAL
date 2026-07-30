from app.database import get_db

ADMIN_COLUMNS = "adm_id, user_id, first_name, last_name, phone_no, email_id"
# Joined variant that also exposes the current plaintext password and the
# is_super_admin flag from users, for display / permission checks in the
# admin dashboard.
ADMIN_COLUMNS_WITH_PASSWORD = (
    "a.adm_id, a.user_id, a.first_name, a.last_name, a.phone_no, a.email_id, "
    "u.user_password, u.is_super_admin"
)


def find_all() -> list[dict]:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {ADMIN_COLUMNS_WITH_PASSWORD}
               FROM admin_table a JOIN users u ON u.user_id = a.user_id
               ORDER BY a.adm_id"""
        )
        return cur.fetchall()


def find_by_id(adm_id: int) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {ADMIN_COLUMNS_WITH_PASSWORD}
               FROM admin_table a JOIN users u ON u.user_id = a.user_id
               WHERE a.adm_id = %s""",
            (adm_id,),
        )
        return cur.fetchone()


def find_by_user_id(user_id: int) -> dict | None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"""SELECT {ADMIN_COLUMNS_WITH_PASSWORD}
               FROM admin_table a JOIN users u ON u.user_id = a.user_id
               WHERE a.user_id = %s""",
            (user_id,),
        )
        return cur.fetchone()


def create(user_id: int, first_name: str, last_name: str | None = None,
           phone_no: str | None = None, email_id: str | None = None) -> dict:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            """INSERT INTO admin_table (user_id, first_name, last_name, phone_no, email_id)
               VALUES (%s, %s, %s, %s, %s) RETURNING adm_id, user_id, first_name, last_name, phone_no, email_id""",
            (user_id, first_name, last_name, phone_no, email_id),
        )
        return cur.fetchone()


def update(adm_id: int, data: dict) -> dict | None:
    if not data:
        return None

    set_clause = ", ".join(f"{key} = %s" for key in data)
    values = list(data.values()) + [adm_id]

    with get_db() as conn:
        cur = conn.cursor()
        cur.execute(
            f"UPDATE admin_table SET {set_clause} WHERE adm_id = %s RETURNING {ADMIN_COLUMNS}",
            values,
        )
        return cur.fetchone()


def delete_by_user_id(user_id: int) -> None:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("DELETE FROM users WHERE user_id = %s", (user_id,))


def count_admins() -> int:
    with get_db() as conn:
        cur = conn.cursor()
        cur.execute("SELECT COUNT(*) AS c FROM admin_table")
        return cur.fetchone()["c"]
