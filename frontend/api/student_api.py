# api/student_api.py
# Matches app/routes/students.py (all require a Bearer token)
#   GET    /students/                 (admin only)
#   POST   /students/                 (admin only) - StudentCreate
#   GET    /students/me               (student only, own profile)
#   PUT    /students/{std_id}
#   DELETE /students/{std_id}
#   GET    /students/{std_id}/marksheet -> one row per subject: {exam_name, exam_month, exam_year, subject_name, marks_obtained, max_marks, passing_marks, subject_result}
#   GET    /students/{std_id}/results   -> grouped per exam, with subject-wise + overall PASS/FAIL

from api._client import get, post, put, delete


def list_students():
    return get("/students/")


def create_student(payload: dict):
    return post("/students/", json=payload)


def get_my_profile():
    return get("/students/me")


def update_student(std_id: int, payload: dict):
    return put(f"/students/{std_id}", json=payload)


def delete_student(std_id: int):
    return delete(f"/students/{std_id}")


def get_student_marksheet(std_id: int):
    return get(f"/students/{std_id}/marksheet")


def get_student_results(std_id: int):
    """Subject-wise AND overall PASS/FAIL results (33% of max marks per subject)."""
    return get(f"/students/{std_id}/results")
