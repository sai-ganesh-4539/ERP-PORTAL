# api/admin_api.py
# Matches app/routes/admin.py (all require an admin Bearer token)
#   GET/POST      /admin/admins
#   PUT/DELETE    /admin/admins/{adm_id}
#   GET           /admin/pending-users
#   POST          /admin/approve-user/{user_id}

from api._client import get, post, put, delete


def list_admins():
    return get("/admin/admins")


def create_admin(payload: dict):
    return post("/admin/admins", json=payload)


def update_admin(adm_id: int, payload: dict):
    return put(f"/admin/admins/{adm_id}", json=payload)


def delete_admin(adm_id: int):
    return delete(f"/admin/admins/{adm_id}")


def list_pending_users():
    return get("/admin/pending-users")


def approve_user(user_id: int):
    return post(f"/admin/approve-user/{user_id}")
