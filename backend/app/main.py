from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import psycopg2

from app.db_init import init_db, wait_for_db

from app.routes import auth, students, admin, subjects

app = FastAPI(
    title="Student Management API",
    description="REST API for managing students, exams, and marksheets",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(students.router)
app.include_router(admin.router)
app.include_router(subjects.router)


@app.exception_handler(psycopg2.IntegrityError)
def integrity_error_handler(_request: Request, exc: psycopg2.IntegrityError):
    """
    Turn a raw database constraint violation (e.g. a duplicate username/email,
    or an attempt to delete the permanent Super Admin) into a clean 400
    response instead of an unhandled 500 "Internal Server Error".
    """
    message = str(exc.diag.message_primary or exc).strip()
    if "already exists" in message.lower() or "duplicate key" in message.lower():
        detail = "That value is already in use. Please choose a different one."
    elif "super admin" in message.lower():
        detail = "The Super Admin account cannot be deleted."
    else:
        detail = "This request could not be completed because it conflicts with existing data."
    return JSONResponse(status_code=400, content={"detail": detail})


@app.on_event("startup")
def startup_event():
    wait_for_db()
    init_db()

@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "message": "Student Management API is running"}
