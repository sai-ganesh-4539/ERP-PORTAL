# api/exam_api.py
# Matches app/routes/admin.py exam endpoints (admin only)
#   GET/POST    /admin/exams
#   GET/PUT/DELETE /admin/exams/{exam_id}

from api._client import get, post, put, delete


def list_exams():
    return get("/admin/exams")


def create_exam(payload: dict):
    return post("/admin/exams", json=payload)


def update_exam(exam_id: int, payload: dict):
    return put(f"/admin/exams/{exam_id}", json=payload)


def delete_exam(exam_id: int):
    return delete(f"/admin/exams/{exam_id}")
