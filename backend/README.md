# Student Management API

A clean REST API for managing students, exams, and marksheets using **FastAPI** and **PostgreSQL**.

## Setup

### 1. Clone and create virtual environment

```bash
git clone <repo-url>
cd project
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

### 3. Setup database

Make sure PostgreSQL is running locally, then:

```bash
createdb student_db
psql -d student_db -f 01_schema.sql
```

### 4. Run the server

```bash
uvicorn app.main:app --reload
```

API docs available at: http://localhost:8000/docs

## Project Structure

```
project/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app entry point
│   ├── config.py            # Settings from .env
│   ├── database.py          # PostgreSQL connection
│   ├── auth.py              # JWT authentication helpers
│   ├── models/
│   │   └── schemas.py       # Pydantic request/response models
│   ├── routes/              # HTTP layer (thin controllers)
│   │   ├── auth.py
│   │   └── students.py
│   ├── services/            # Business logic layer
│   │   ├── auth_service.py
│   │   └── student_service.py
│   └── repository/          # Database query layer
│       ├── user_repo.py
│       └── student_repo.py
├── 01_schema.sql
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

### Architecture

```
Request → Route (HTTP) → Service (Logic) → Repository (SQL) → PostgreSQL
```

- **routes/** — Handles HTTP: request parsing, response formatting, status codes
- **services/** — Business logic: validation, authorization, orchestration
- **repository/** — Pure database access: SQL queries, no business logic
- **models/** — Pydantic schemas for request/response validation

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/auth/register` | Register a new user |
| POST | `/auth/login` | Login and get JWT token |
| GET | `/students/` | List all students |
| GET | `/students/{id}` | Get student by ID |
| PUT | `/students/{id}` | Update student info |
| DELETE | `/students/{id}` | Delete a student |
| GET | `/students/{id}/marksheet` | Get student marksheet |
