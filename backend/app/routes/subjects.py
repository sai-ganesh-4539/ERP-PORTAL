from fastapi import APIRouter, Depends, Query, status
from typing import List, Optional

from app.auth import get_current_user
from app.models.schemas import SubjectCreate, SubjectUpdate, SubjectResponse
from app.services import subject_service

router = APIRouter(prefix="/subjects", tags=["Subjects"])


@router.get("/", response_model=List[SubjectResponse])
def list_subjects(
    course: Optional[str] = Query(None),
    year_of_study: Optional[str] = Query(None),
    batch: Optional[int] = Query(None),
    _current_user: dict = Depends(get_current_user),
):
    """List subjects, always in ascending subject_id order. Optionally
    filter by Course + Year of study + Batch (used by Marksheet Entry)."""
    if course is not None and year_of_study is not None and batch is not None:
        return subject_service.get_subjects_for_selection(course, year_of_study, batch)
    return subject_service.get_all_subjects()


@router.post("/", response_model=SubjectResponse, status_code=status.HTTP_201_CREATED)
def create_subject(data: SubjectCreate, _current_user: dict = Depends(get_current_user)):
    return subject_service.create_subject(data.subject_name, data.course, data.year_of_study, data.batch, data.max_marks)


@router.put("/{subject_id}", response_model=SubjectResponse)
def update_subject(subject_id: int, data: SubjectUpdate, _current_user: dict = Depends(get_current_user)):
    updates = data.model_dump(exclude_unset=True)
    return subject_service.update_subject(subject_id, updates)


@router.delete("/{subject_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subject(subject_id: int, _current_user: dict = Depends(get_current_user)):
    subject_service.delete_subject(subject_id)
    return None
