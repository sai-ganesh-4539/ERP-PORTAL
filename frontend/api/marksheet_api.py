# api/marksheet_api.py
# Matches app/routes/admin.py marks endpoints (admin only).
# Marks are stored one row per (student, exam, subject) - the subject list
# for a given entry is driven by the subject catalogue for that
# Course/Year/Batch, not a fixed Subject 1/2/3.
#
#   GET    /admin/marksheet-subjects   ?course&year_of_study&batch -> subjects to show
#   POST   /admin/marks                { std_id, exam_id, subject_marks: {subject_id: marks} }
#   PUT    /admin/marks/{marksheet_id} { marks_obtained }
#   GET    /admin/marks                -> all entries (enriched view, includes marksheet_id)
#   GET    /admin/marksheet/{std_id}   -> one student's entries (admin view)
#   GET    /admin/results              ?std_id -> subject-wise + overall PASS/FAIL
#   DELETE /admin/marks/{marksheet_id}

from api._client import get, post, put, delete


def get_marksheet_subjects(course: str, year_of_study: str, batch: int):
    return get("/admin/marksheet-subjects", params={"course": course, "year_of_study": year_of_study, "batch": batch})


def save_marks(std_id: int, exam_id: int, subject_marks: dict[int, float]):
    payload = {
        "std_id": std_id,
        "exam_id": exam_id,
        "subject_marks": {str(k): v for k, v in subject_marks.items()},
    }
    return post("/admin/marks", json=payload)


def update_marks(marksheet_id: int, marks_obtained: float):
    return put(f"/admin/marks/{marksheet_id}", json={"marks_obtained": marks_obtained})


def list_all_marks():
    return get("/admin/marks")


def get_student_marksheet_admin(std_id: int):
    return get(f"/admin/marksheet/{std_id}")


def get_results(std_id: int = None):
    params = {"std_id": std_id} if std_id is not None else None
    return get("/admin/results", params=params)


def delete_marks(marksheet_id: int):
    return delete(f"/admin/marks/{marksheet_id}")
