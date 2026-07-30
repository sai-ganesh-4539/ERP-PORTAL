from fastapi import APIRouter, Depends, HTTPException, status, Query
from typing import List, Optional

from app.auth import get_current_user
from app.models.schemas import (
    ExamCreate, ExamUpdate, ExamResponse,
    MarksheetSaveRequest, MarksheetUpdate, MarksheetViewResponse, ResultSummaryResponse,
    AdminCreate, AdminUpdate, AdminResponse,
    SubjectResponse,
)
from app.services import admin_service

router = APIRouter(prefix="/admin", tags=["Admin"])


def require_admin(current_user: dict = Depends(get_current_user)) -> dict:
    """Reject any non-admin user. Plug into admin routes."""
    if current_user["designation"] != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Admin access required",
        )
    return current_user


# ══════════════════════════════════════════════
#  ADMINS
# ══════════════════════════════════════════════

@router.get("/admins", response_model=List[AdminResponse])
def list_admins(_admin: dict = Depends(require_admin)):
    return admin_service.list_admins()


@router.post("/admins", response_model=AdminResponse, status_code=status.HTTP_201_CREATED)
def create_admin(data: AdminCreate, _admin: dict = Depends(require_admin)):
    return admin_service.create_admin(data.model_dump())


@router.get("/pending-users")
def list_pending_users(_admin: dict = Depends(require_admin)):
    return admin_service.list_pending_users()


@router.post("/approve-user/{user_id}")
def approve_user(user_id: int, current_user: dict = Depends(require_admin)):
    return admin_service.approve_user(user_id, current_user)


@router.put("/admins/{adm_id}", response_model=AdminResponse)
def update_admin(adm_id: int, data: AdminUpdate, _admin: dict = Depends(require_admin)):
    updates = data.model_dump(exclude_unset=True)
    return admin_service.update_admin(adm_id, updates)


@router.delete("/admins/{adm_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_admin(adm_id: int, _admin: dict = Depends(require_admin)):
    admin_service.delete_admin(adm_id)
    return None


# ══════════════════════════════════════════════
#  EXAMS
# ══════════════════════════════════════════════

@router.post("/exams", response_model=ExamResponse, status_code=status.HTTP_201_CREATED)
def create_exam(data: ExamCreate, _admin: dict = Depends(require_admin)):
    """Create a new exam."""
    return admin_service.create_exam(data.exam_name, data.year_of_study, data.month, data.year, data.course)


@router.get("/exams", response_model=List[ExamResponse])
def list_exams(_admin: dict = Depends(require_admin)):
    """List all exams."""
    return admin_service.get_all_exams()


@router.get("/exams/{exam_id}", response_model=ExamResponse)
def get_exam(exam_id: int, _admin: dict = Depends(require_admin)):
    """Get a single exam by ID."""
    return admin_service.get_exam(exam_id)


@router.put("/exams/{exam_id}", response_model=ExamResponse)
def update_exam(exam_id: int, data: ExamUpdate, _admin: dict = Depends(require_admin)):
    """Update an exam's name, year of study, month/year, or course."""
    updates = data.model_dump(exclude_unset=True)
    return admin_service.update_exam(exam_id, updates)


@router.delete("/exams/{exam_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_exam(exam_id: int, _admin: dict = Depends(require_admin)):
    """Delete an exam and all associated marks (cascade)."""
    admin_service.delete_exam(exam_id)
    return None


# ══════════════════════════════════════════════
#  MARKS
# ══════════════════════════════════════════════

@router.get("/marksheet-subjects", response_model=List[SubjectResponse])
def get_marksheet_subjects(
    course: str = Query(...),
    year_of_study: str = Query(...),
    batch: int = Query(...),
    _admin: dict = Depends(require_admin),
):
    """The subjects that should auto-populate Marksheet Entry for a given
    Course + Year of study + Batch."""
    return admin_service.get_subjects_for_marksheet(course, year_of_study, batch)


@router.post("/marks", response_model=List[MarksheetViewResponse], status_code=status.HTTP_201_CREATED)
def save_marks(data: MarksheetSaveRequest, _admin: dict = Depends(require_admin)):
    """Insert/update marks for every subject of a student-exam pair in one call."""
    return admin_service.save_marks(data.std_id, data.exam_id, data.subject_marks)


@router.put("/marks/{marksheet_id}", response_model=MarksheetViewResponse)
def update_marks(marksheet_id: int, data: MarksheetUpdate, _admin: dict = Depends(require_admin)):
    """Update marks for a single existing (student, exam, subject) entry."""
    return admin_service.update_single_mark(marksheet_id, data.marks_obtained)


@router.get("/marks", response_model=List[MarksheetViewResponse])
def list_all_marks(_admin: dict = Depends(require_admin)):
    """View all marksheet rows (enriched with student + exam + subject info)."""
    return admin_service.get_all_marks()


@router.get("/marksheet/{std_id}", response_model=List[MarksheetViewResponse])
def get_student_marksheet(std_id: int, _admin: dict = Depends(require_admin)):
    """View a specific student's full marksheet (one row per subject)."""
    return admin_service.get_student_marksheet(std_id)


@router.get("/results", response_model=List[ResultSummaryResponse])
def get_results(
    std_id: Optional[int] = Query(None),
    _admin: dict = Depends(require_admin),
):
    """Subject-wise AND overall PASS/FAIL results, grouped per student/exam."""
    rows = admin_service.get_all_marks()
    if std_id is not None:
        rows = [r for r in rows if r["std_id"] == std_id]
    return admin_service.compute_result_summary(rows)


@router.delete("/marks/{marksheet_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_marks(marksheet_id: int, _admin: dict = Depends(require_admin)):
    """Delete a single subject's marks entry."""
    admin_service.delete_marks(marksheet_id)
    return None
