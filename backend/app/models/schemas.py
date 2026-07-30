from pydantic import BaseModel, Field
from typing import Optional


# ── Auth Schemas ──────────────────────────────────────────────

class UserRegister(BaseModel):
    user_name: str = Field(..., min_length=3, max_length=100)
    user_password: str = Field(..., min_length=6, max_length=100)
    designation: str = Field(default="student", pattern="^(student|admin)$")
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    phone_no: Optional[str] = Field(None, max_length=15)
    email_id: Optional[str] = Field(None, max_length=100)
    year_of_study: Optional[str] = Field(None, max_length=20)
    course: Optional[str] = Field(None, max_length=100)
    batch: Optional[int] = Field(None, ge=2000, le=2100)


class UserLogin(BaseModel):
    user_name: str
    user_password: str


class PasswordResetRequest(BaseModel):
    user_name: str
    phone_no: str
    email_id: str
    new_password: str = Field(..., min_length=6, max_length=100)


class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    designation: str
    display_name: str
    std_id: Optional[int] = None
    adm_id: Optional[int] = None


class SignupResponse(BaseModel):
    message: str
    user_id: int
    designation: str
    display_name: str
    std_id: Optional[int] = None
    adm_id: Optional[int] = None


# ── Student Schemas ───────────────────────────────────────────

class StudentUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    phone_no: Optional[str] = Field(None, max_length=15)
    email_id: Optional[str] = Field(None, max_length=100)
    year_of_study: Optional[str] = Field(None, max_length=20)
    batch: Optional[int] = Field(None, ge=2000, le=2100)
    course: Optional[str] = Field(None, max_length=100)


class StudentCreate(BaseModel):
    user_name: str = Field(..., min_length=3, max_length=100)
    user_password: str = Field(..., min_length=6, max_length=100)
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    phone_no: Optional[str] = Field(None, max_length=15)
    email_id: Optional[str] = Field(None, max_length=100)
    year_of_study: Optional[str] = Field(None, max_length=20)
    batch: Optional[int] = Field(None, ge=2000, le=2100)
    course: Optional[str] = Field(None, max_length=100)


class StudentResponse(BaseModel):
    std_id: int
    user_id: int
    first_name: str
    last_name: Optional[str]
    phone_no: Optional[str]
    email_id: Optional[str]
    year_of_study: Optional[str]
    batch: Optional[int] = None
    course: Optional[str]
    user_password: Optional[str] = None


# ── Marksheet Schemas ─────────────────────────────────────────
# Marks are now stored one row per (student, exam, subject) - the number of
# subjects is driven by the subject catalogue for a Course/Year/Batch,
# instead of a fixed Subject 1/2/3.

class MarksheetResponse(BaseModel):
    exam_id: int
    exam_name: str
    exam_month: str
    exam_year: int
    subject_id: int
    subject_name: str
    max_marks: float
    marks_obtained: float
    passing_marks: float
    subject_result: str


class MarksheetSaveRequest(BaseModel):
    std_id: int
    exam_id: int
    subject_marks: dict[int, float] = Field(
        ..., description="Map of subject_id -> marks_obtained for every subject entered at once."
    )


class MarksheetUpdate(BaseModel):
    marks_obtained: float = Field(..., ge=0)


class MarksheetViewResponse(BaseModel):
    marksheet_id: int
    std_id: int
    first_name: str
    last_name: Optional[str]
    student_course: Optional[str] = None
    student_year_of_study: Optional[str] = None
    student_batch: Optional[int] = None
    exam_id: int
    exam_name: str
    exam_year_of_study: Optional[str] = None
    exam_month: str
    exam_year: int
    exam_course: Optional[str] = None
    subject_id: int
    subject_name: str
    max_marks: float
    marks_obtained: float
    passing_marks: float
    subject_result: str


class SubjectResultDetail(BaseModel):
    subject_id: int
    subject_name: str
    max_marks: float
    marks_obtained: float
    passing_marks: float
    subject_result: str


class ResultSummaryResponse(BaseModel):
    std_id: int
    first_name: str
    last_name: Optional[str]
    exam_id: int
    exam_name: str
    exam_month: str
    exam_year: int
    course: Optional[str] = None
    subjects: list[SubjectResultDetail]
    total_marks_obtained: float
    total_max_marks: float
    total_subjects: int
    failed_subjects_count: int
    failing_threshold: int
    overall_result: str


# ── Admin Schemas ────────────────────────────────────────────

MONTH_PATTERN = "^(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)$"


class ExamCreate(BaseModel):
    exam_name: str = Field(..., min_length=1, max_length=100)
    year_of_study: Optional[str] = Field(None, max_length=20)
    month: str = Field(..., pattern=MONTH_PATTERN)
    year: int = Field(..., ge=2000, le=2100)
    course: Optional[str] = Field(None, max_length=100)


class ExamUpdate(BaseModel):
    exam_name: Optional[str] = Field(None, min_length=1, max_length=100)
    year_of_study: Optional[str] = Field(None, max_length=20)
    month: Optional[str] = Field(None, pattern=MONTH_PATTERN)
    year: Optional[int] = Field(None, ge=2000, le=2100)
    course: Optional[str] = Field(None, max_length=100)


class ExamResponse(BaseModel):
    exam_id: int
    exam_name: str
    year_of_study: Optional[str] = None
    month: str
    year: int
    course: Optional[str] = None


class SubjectCreate(BaseModel):
    subject_name: str = Field(..., min_length=1, max_length=100)
    course: Optional[str] = Field(None, max_length=100)
    year_of_study: Optional[str] = Field(None, max_length=20)
    batch: Optional[int] = Field(None, ge=2000, le=2100)
    max_marks: float = Field(100, gt=0)


class SubjectUpdate(BaseModel):
    subject_name: Optional[str] = Field(None, min_length=1, max_length=100)
    course: Optional[str] = Field(None, max_length=100)
    year_of_study: Optional[str] = Field(None, max_length=20)
    batch: Optional[int] = Field(None, ge=2000, le=2100)
    max_marks: Optional[float] = Field(None, gt=0)


class SubjectResponse(BaseModel):
    subject_id: int
    subject_name: str
    course: Optional[str] = None
    year_of_study: Optional[str] = None
    batch: Optional[int] = None
    max_marks: float


class AdminCreate(BaseModel):
    user_name: str = Field(..., min_length=3, max_length=50)
    user_password: str = Field(..., min_length=6, max_length=100)
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    phone_no: Optional[str] = Field(None, max_length=15)
    email_id: Optional[str] = Field(None, max_length=100)


class AdminUpdate(BaseModel):
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, max_length=50)
    phone_no: Optional[str] = Field(None, max_length=15)
    email_id: Optional[str] = Field(None, max_length=100)


class AdminResponse(BaseModel):
    adm_id: int
    user_id: int
    first_name: str
    last_name: Optional[str]
    phone_no: Optional[str]
    email_id: Optional[str]
    user_password: Optional[str] = None
    is_super_admin: Optional[bool] = None
