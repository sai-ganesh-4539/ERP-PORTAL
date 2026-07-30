from fastapi import HTTPException, status

from app.repository import exam_repo, marks_repo, student_repo, user_repo, admin_repo, subject_repo, renumber_repo
from app.services.auth_service import assert_password_not_super_admins


# ══════════════════════════════════════════════
#  EXAM LOGIC
# ══════════════════════════════════════════════

def get_all_exams() -> list[dict]:
    return exam_repo.find_all()


def get_exam(exam_id: int) -> dict:
    exam = exam_repo.find_by_id(exam_id)
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")
    return exam


def create_exam(exam_name: str, year_of_study: str | None, month: str, year: int, course: str = None) -> dict:
    exam_repo.create(exam_name, year_of_study, month, year, course)
    # Exam IDs stay a dense ascending sequence after every add/delete.
    renumber_repo.renumber_exams()
    return exam_repo.find_by_natural_key(exam_name, year_of_study, month, year, course)


def update_exam(exam_id: int, data: dict) -> dict:
    exam = exam_repo.find_by_id(exam_id)
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields to update")

    updated = exam_repo.update(exam_id, data)
    return updated


def delete_exam(exam_id: int) -> None:
    exam = exam_repo.find_by_id(exam_id)
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    exam_repo.delete(exam_id)
    renumber_repo.renumber_exams()


# ══════════════════════════════════════════════
#  ADMIN LOGIC
# ══════════════════════════════════════════════

def list_admins() -> list[dict]:
    return admin_repo.find_all()


def create_admin(data: dict) -> dict:
    username = data.get("user_name")
    password = data.get("user_password")
    if not username or not password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username and password are required")
    if not data.get("first_name"):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="First name is required")

    existing = user_repo.find_user_by_username(username)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")

    assert_password_not_super_admins(password)

    # IMPORTANT: user_repo.create_user() already creates the admin_table row
    # for designation="admin" - pass every field through here in a single
    # call. (A previous version called admin_repo.create() again afterwards,
    # which tried to INSERT a second admin_table row for the same user_id -
    # that violated the UNIQUE(user_id) constraint, and because each
    # `with get_db()` block commits independently, the first (blank) insert
    # had already been committed by the time the second one failed. That's
    # what caused the "server error, then username already taken on retry"
    # bug with blank Last name / Phone / Email fields.)
    user_repo.create_user(
        username,
        password,
        "admin",
        is_approved=True,
        first_name=data.get("first_name"),
        last_name=data.get("last_name"),
        phone_no=data.get("phone_no"),
        email_id=data.get("email_id"),
    )
    # Admin/User IDs stay a dense ascending sequence after every add/delete
    # (the permanent Super Admin always keeps user_id = 1 / adm_id = 1).
    renumber_repo.renumber_users()
    renumber_repo.renumber_admins()
    # user_name is UNIQUE, so this reliably finds the row we just created
    # regardless of what id it ended up with after renumbering.
    user = user_repo.find_user_by_username(username)
    return admin_repo.find_by_user_id(user["user_id"])


def update_admin(adm_id: int, data: dict) -> dict:
    admin = admin_repo.find_by_id(adm_id)
    if not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin not found")
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields to update")
    updated = admin_repo.update(adm_id, data)
    return updated


def delete_admin(adm_id: int) -> None:
    admin = admin_repo.find_by_id(adm_id)
    if not admin:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Admin not found")

    if admin.get("is_super_admin"):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="The Super Admin account can never be deleted - the portal must always have at least one admin.",
        )

    admin_repo.delete_by_user_id(admin["user_id"])
    renumber_repo.renumber_users()
    renumber_repo.renumber_admins()


def list_pending_users() -> list[dict]:
    return user_repo.find_pending_users_with_profile()


def approve_user(user_id: int, _current_user: dict) -> dict:
    if not user_repo.approve_user(user_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pending user not found or already approved",
        )
    return {"message": "User approved", "user_id": user_id}


# ══════════════════════════════════════════════
#  MARKS LOGIC (dynamic subject list per Course / Year / Batch)
# ══════════════════════════════════════════════

def get_subjects_for_marksheet(course: str, year_of_study: str, batch: int) -> list[dict]:
    """The subjects that should automatically appear once Course, Year and
    Batch are picked in Marksheet Entry."""
    return subject_repo.find_by_course_year_batch(course, year_of_study, batch)


def _validate_and_collect_marks(subject_marks: dict[int, float]) -> None:
    for subject_id, marks in subject_marks.items():
        subject = subject_repo.find_by_id(subject_id)
        if not subject:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Subject {subject_id} not found")
        max_marks = float(subject["max_marks"])
        if marks < 0 or marks > max_marks:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Marks for '{subject['subject_name']}' must be between 0 and {max_marks}, got {marks}",
            )


def save_marks(std_id: int, exam_id: int, subject_marks: dict[int, float]) -> list[dict]:
    """Insert/update marks for every subject entered at once."""
    student = student_repo.find_by_id(std_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    exam = exam_repo.find_by_id(exam_id)
    if not exam:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Exam not found")

    if not subject_marks:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No subject marks provided")

    _validate_and_collect_marks(subject_marks)
    marks_repo.bulk_upsert(std_id, exam_id, subject_marks)
    return marks_repo.find_view_by_student_and_exam(std_id, exam_id)


def update_single_mark(marksheet_id: int, marks_obtained: float) -> dict:
    entry = marks_repo.find_by_id(marksheet_id)
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Marks entry not found")

    subject = subject_repo.find_by_id(entry["subject_id"])
    max_marks = float(subject["max_marks"]) if subject else 100.0
    if marks_obtained < 0 or marks_obtained > max_marks:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"marks_obtained must be between 0 and {max_marks}, got {marks_obtained}",
        )

    marks_repo.update(marksheet_id, marks_obtained)
    return marks_repo.find_view_by_marksheet_id(marksheet_id)


def get_all_marks() -> list[dict]:
    return marks_repo.find_all_marksheet_view()


def get_student_marksheet(std_id: int) -> list[dict]:
    student = student_repo.find_by_id(std_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return marks_repo.find_marksheet_view(std_id)


def delete_marks(marksheet_id: int) -> None:
    entry = marks_repo.find_by_id(marksheet_id)
    if not entry:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Marks entry not found")

    marks_repo.delete(marksheet_id)


def failing_subjects_threshold(num_subjects: int) -> int:
    """
    How many subject-fails it takes to fail the exam overall, based on how
    many subjects that course's exam has:
      -  1-3 subjects  -> fail overall on just 1 failed subject
      -  4-5 subjects  -> fail overall on 2 failed subjects
      -  6-7 subjects  -> fail overall on 3 failed subjects
      -  8+ subjects   -> fail overall on floor(num_subjects / 2) failed
                          subjects (e.g. 9 subjects -> 9 // 2 = 4)
    """
    if num_subjects <= 3:
        return 1
    if num_subjects <= 5:
        return 2
    if num_subjects <= 7:
        return 3
    return num_subjects // 2


def compute_result_summary(rows: list[dict]) -> list[dict]:
    """
    Group flat marksheet_view rows (one per subject) by (std_id, exam_id) and
    attach an overall PASS/FAIL, using the tiered failing_subjects_threshold
    rule above rather than a simple "any subject fails = overall fail" rule.
    Both admins and students can use this to see subject-wise AND overall
    results.
    """
    groups: dict[tuple, dict] = {}
    for row in rows:
        key = (row["std_id"], row["exam_id"])
        group = groups.setdefault(key, {
            "std_id": row["std_id"],
            "first_name": row["first_name"],
            "last_name": row["last_name"],
            "exam_id": row["exam_id"],
            "exam_name": row["exam_name"],
            "exam_month": row["exam_month"],
            "exam_year": row["exam_year"],
            "course": row.get("student_course") or row.get("exam_course"),
            "subjects": [],
            "total_marks_obtained": 0.0,
            "total_max_marks": 0.0,
        })
        group["subjects"].append({
            "subject_id": row["subject_id"],
            "subject_name": row["subject_name"],
            "max_marks": float(row["max_marks"]),
            "marks_obtained": float(row["marks_obtained"]),
            "passing_marks": float(row["passing_marks"]),
            "subject_result": row["subject_result"],
        })
        group["total_marks_obtained"] += float(row["marks_obtained"])
        group["total_max_marks"] += float(row["max_marks"])

    for group in groups.values():
        num_subjects = len(group["subjects"])
        failed_count = sum(1 for s in group["subjects"] if s["subject_result"] == "FAIL")
        threshold = failing_subjects_threshold(num_subjects)
        group["total_subjects"] = num_subjects
        group["failed_subjects_count"] = failed_count
        group["failing_threshold"] = threshold
        group["overall_result"] = "FAIL" if failed_count >= threshold else "PASS"

    return list(groups.values())
