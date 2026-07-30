# api/subject_api.py
# Matches app/routes/subjects.py (any authenticated user can read/write)
#   GET/POST       /subjects/
#   PUT/DELETE     /subjects/{subject_id}
#
# Subjects are keyed by Course + Year of study + Batch, so Marksheet Entry
# can automatically look up "which subjects apply" once those three are
# picked.

from api._client import get, post, put, delete


def list_subjects():
    return get("/subjects/")


def list_subjects_for_selection(course: str, year_of_study: str, batch: int):
    """Subjects that auto-populate Marksheet Entry for a Course/Year/Batch."""
    return get("/subjects/", params={"course": course, "year_of_study": year_of_study, "batch": batch})


def create_subject(payload: dict):
    return post("/subjects/", json=payload)


def update_subject(subject_id: int, payload: dict):
    return put(f"/subjects/{subject_id}", json=payload)


def delete_subject(subject_id: int):
    return delete(f"/subjects/{subject_id}")
