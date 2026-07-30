from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional

from app.auth import get_current_user
from app.models.schemas import StudentResponse, StudentUpdate, MarksheetResponse, StudentCreate, ResultSummaryResponse
from app.services import student_service, admin_service

router = APIRouter(prefix="/students", tags=["Students"])


def require_admin(current_user: dict) -> dict:
    if current_user["designation"] != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return current_user


@router.get("/", response_model=List[StudentResponse])
def list_students(current_user: dict = Depends(get_current_user)):
    """Get all students."""
    if current_user["designation"] != "admin":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Admin access required")
    return student_service.get_all_students()


@router.post("/", response_model=StudentResponse, status_code=status.HTTP_201_CREATED)
def create_student(data: StudentCreate, current_user: dict = Depends(get_current_user)):
    require_admin(current_user)
    return student_service.create_student(data.model_dump())


@router.get("/me", response_model=StudentResponse)
def get_my_profile(current_user: dict = Depends(get_current_user)):
    """Get the logged-in student's own profile."""
    if current_user["designation"] != "student":
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only students can access this")
    return student_service.get_my_profile(current_user["user_id"])


@router.get("/marksheet", response_model=List[dict])
def get_marksheet_entries(
    std_id: Optional[int] = Query(None),
    exam_id: Optional[int] = Query(None),
    subject_id: Optional[int] = Query(None),
    current_user: dict = Depends(get_current_user),
):
    if current_user["designation"] != "admin" and std_id is not None and std_id != -1:
        student = student_service.get_my_profile(current_user["user_id"])
        if student.get("std_id") != std_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
    return student_service.get_marksheet_entries(std_id=std_id, exam_id=exam_id, subject_id=subject_id)


@router.get("/{std_id}", response_model=StudentResponse)
def get_student(std_id: int, current_user: dict = Depends(get_current_user)):
    """Get a student by ID."""
    return student_service.get_student(std_id)


@router.put("/{std_id}", response_model=StudentResponse)
def update_student(std_id: int, data: StudentUpdate, current_user: dict = Depends(get_current_user)):
    """Update a student's info."""
    updates = data.model_dump(exclude_unset=True)
    return student_service.update_student(std_id, updates, current_user)


@router.delete("/{std_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_student(std_id: int, current_user: dict = Depends(get_current_user)):
    """Delete a student."""
    student_service.delete_student(std_id, current_user)
    return None


@router.get("/{std_id}/marksheet", response_model=List[MarksheetResponse])
def get_student_marksheet(std_id: int, current_user: dict = Depends(get_current_user)):
    """Get all marksheets for a student (one row per subject)."""
    if current_user["designation"] != "admin":
        student = student_service.get_my_profile(current_user["user_id"])
        if student.get("std_id") != std_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
    return student_service.get_marksheet(std_id)


@router.get("/{std_id}/results", response_model=List[ResultSummaryResponse])
def get_student_results(std_id: int, current_user: dict = Depends(get_current_user)):
    """Subject-wise AND overall PASS/FAIL results for a student - visible to
    the student themselves and to admins."""
    if current_user["designation"] != "admin":
        student = student_service.get_my_profile(current_user["user_id"])
        if student.get("std_id") != std_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized")
    rows = admin_service.get_student_marksheet(std_id)
    return admin_service.compute_result_summary(rows)
