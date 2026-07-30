# api/auth_api.py
# Matches app/routes/auth.py
#   POST /auth/login    { user_name, user_password } -> AuthResponse (includes access_token)
#   POST /auth/register { user_name, user_password, designation, first_name, ... } -> pending-approval response
#   POST /auth/reset-password { user_name, phone_no, email_id, new_password }

from api._client import post


def login(user_name: str, password: str):
    # Login must NOT send an auth header (no token yet).
    return post("/auth/login", json={"user_name": user_name, "user_password": password}, auth=False)


def register(payload: dict):
    return post("/auth/register", json=payload, auth=False)


def reset_password(user_name: str, phone_no: str, email_id: str, new_password: str):
    payload = {
        "user_name": user_name,
        "phone_no": phone_no,
        "email_id": email_id,
        "new_password": new_password,
    }
    return post("/auth/reset-password", json=payload, auth=False)
