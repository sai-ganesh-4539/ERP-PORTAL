from fastapi import HTTPException, status

from app.repository import subject_repo, renumber_repo


def get_all_subjects() -> list[dict]:
    return subject_repo.find_all()


def get_subjects_for_selection(course: str, year_of_study: str, batch: int) -> list[dict]:
    return subject_repo.find_by_course_year_batch(course, year_of_study, batch)


def create_subject(subject_name: str, course=None, year_of_study=None, batch=None, max_marks: float = 100) -> dict:
    subject_repo.create(subject_name, course, year_of_study, batch, max_marks)
    # Subject IDs stay a dense ascending sequence after every add/delete.
    renumber_repo.renumber_subjects()
    return subject_repo.find_by_natural_key(subject_name, course, year_of_study, batch)


def update_subject(subject_id: int, data: dict) -> dict:
    subject = subject_repo.find_by_id(subject_id)
    if not subject:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found")
    if not data:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No fields to update")
    updated = subject_repo.update(subject_id, data)
    return updated


def delete_subject(subject_id: int) -> None:
    subject = subject_repo.find_by_id(subject_id)
    if not subject:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Subject not found")
    subject_repo.delete(subject_id)
    renumber_repo.renumber_subjects()
