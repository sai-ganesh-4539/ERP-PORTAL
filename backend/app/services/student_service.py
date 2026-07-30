from fastapi import HTTPException, status

from app.repository import student_repo, user_repo, admin_repo, renumber_repo, marks_repo
from app.services.auth_service import assert_password_not_super_admins


def get_all_students() -> list[dict]:
    return student_repo.find_all()


def create_student(data: dict) -> dict:
    username = data.get("user_name")
    password = data.get("user_password")
    if not username or not password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username and password are required")

    existing = user_repo.find_user_by_username(username)
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")

    assert_password_not_super_admins(password)

    user_repo.create_user(
        username,
        password,
        "student",
        is_approved=True,
        first_name=data.get("first_name") or username,
        last_name=data.get("last_name"),
        phone_no=data.get("phone_no"),
        email_id=data.get("email_id"),
        year_of_study=data.get("year_of_study"),
        course=data.get("course"),
        batch=data.get("batch"),
    )
    # Student/User IDs stay a dense ascending sequence after every add/delete.
    renumber_repo.renumber_users()
    renumber_repo.renumber_students()
    # user_name is UNIQUE, so this reliably finds the row we just created
    # regardless of what id it ended up with after renumbering.
    user = user_repo.find_user_by_username(username)
    return student_repo.find_by_user_id(user["user_id"])


def get_student(std_id: int) -> dict:
    student = student_repo.find_by_id(std_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return student


def get_my_profile(user_id: int) -> dict:
    student = student_repo.find_by_user_id(user_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student profile not found")
    return student


def update_student(std_id: int, data: dict, current_user: dict) -> dict:
    student = student_repo.find_by_id(std_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    # Students can only update their own profile
    if current_user["designation"] == "student" and student["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Cannot update another student's profile")

    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields to update")

    updated = student_repo.update(std_id, data)
    return updated


def delete_student(std_id: int, current_user: dict) -> None:
    student = student_repo.find_by_id(std_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")

    if current_user["designation"] == "student" and student["user_id"] != current_user["user_id"]:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")

    student_repo.delete_by_user_id(student["user_id"])
    renumber_repo.renumber_users()
    renumber_repo.renumber_students()


def get_marksheet_entries(std_id: int | None = None, exam_id: int | None = None, subject_id: int | None = None) -> list[dict]:
    rows = marks_repo.find_all_marksheet_view()
    filtered = rows
    if std_id is not None:
        filtered = [row for row in filtered if row.get("std_id") == std_id]
    if exam_id is not None:
        filtered = [row for row in filtered if row.get("exam_id") == exam_id]
    if subject_id is not None:
        filtered = [row for row in filtered if row.get("subject_id") == subject_id]
    return filtered


def get_marksheet(std_id: int) -> list[dict]:
    student = student_repo.find_by_id(std_id)
    if not student:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Student not found")
    return student_repo.find_marksheet(std_id)
