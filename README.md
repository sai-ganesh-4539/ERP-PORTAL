# ERP Portal — Integrated Project

This folder has two independent apps that talk to each other over HTTP:

```
integrated_project/
├── backend/     FastAPI + PostgreSQL API (your original student-pro-main, with 3 bugs fixed)
└── frontend/    Streamlit UI (rewritten to match the real backend contract)
```

They run as **two separate processes** (two terminals in VS Code), each with
its own virtual environment. The frontend never talks to the database
directly — only to the backend, over `http://127.0.0.1:8000`.

---

## What I changed to make these two pieces actually fit together

Your two deliverables were built with different assumptions, so integrating
them meant reconciling a few real mismatches — not just copying files side
by side:

1. **Auth model differed.** The frontend I drafted earlier assumed simple
   session state; your backend actually issues a JWT (`POST /auth/login`
   returns `access_token`). Rewrote the frontend's API client to store that
   token and attach `Authorization: Bearer <token>` to every request.
2. **Marks data model differed.** I'd assumed a normalized "one row per
   subject" model. Your backend actually stores marks as 3 fixed columns
   (`subject_1_marks`, `subject_2_marks`, `subject_3_marks`) per exam, with a
   separate, **unlinked** `subject_table` used only as a naming catalog.
   Rewrote the marksheet entry/view screens around the 3-column reality, and
   labeled the Subjects tab as reference-only so it's not confusing later.
3. **Signup/approval flow wasn't in the frontend at all.** Your backend has
   self-registration with admin approval (`POST /auth/register`,
   `GET /admin/pending-users`, `POST /admin/approve-user/{id}`). Added a
   Sign Up tab on login and a Pending Approvals tab in the admin dashboard.
4. **Fixed 3 real backend bugs** (details below) that would have broken the
   app on first run or made parts of it silently unusable.

### Bugs fixed in `backend/`
| File | Bug | Fix |
|---|---|---|
| `app/db_init.py` | Used `settings` and `subprocess` without importing either → crashes with `NameError` on first startup against an empty DB. Also never actually ran `01_schema.sql`, only the seed data. | Rewrote to apply both SQL files via `psycopg2` directly (no `psql` CLI needed, which also isn't installed in your Docker image). |
| `app/routes/students.py` | `GET /students/{std_id}` was registered *before* `GET /students/marksheet`, so any request to `/students/marksheet` was swallowed by the `{std_id}` route and failed. | Moved the literal `/marksheet` route above the parameterized `/{std_id}` routes. |
| `01_schema.sql` / `marks_repo.py` / `schemas.py` | `student_marksheet_view` never exposed `marksheet_table.id`, so no client could ever learn the ID needed to call `PUT`/`DELETE /admin/marks/{marksheet_id}` — those endpoints were unreachable in practice. | Added `m.id AS marksheet_id` to the view and threaded it through the repository queries and `MarksheetViewResponse`. |

I verified all three fixes by actually standing up Postgres + the backend
and hitting the live endpoints (login, students, exams, marks CRUD,
signup → pending → approve → login) — not just reading the code.

### One thing I did *not* change (worth knowing)
Passwords are stored and compared as plain text (`user_password == password`
in `auth_service.login_user`), even though `passlib[bcrypt]` is already in
`requirements.txt` and unused. Fine for local learning/dev use, but flagging
it since it's the kind of thing you'd want to fix with real users or real
data. Say the word if you want me to wire up proper hashing.

**Note:** the plaintext password is now also displayed directly in the
Students/Admins tables in the admin dashboard (per your request), which
only makes the plaintext-storage tradeoff more visible - worth keeping in
mind if this ever moves beyond local dev use.

---

## Round 2: bug fix + feature additions (this update)

### Critical bug fixed
Streamlit's `st.tabs()` executes **every tab's code on every rerun** (only
the display is hidden for inactive tabs) - it doesn't lazy-load. The
Marksheet Entry tab and the Students tab both called
`id_selectbox("Student", ...)`, which built its widget key from the label
alone. Since both ran in the same script execution, Streamlit saw two
identical keys and raised `StreamlitDuplicateElementKey`. Fixed by requiring
an explicit, unique `key` argument on every `id_selectbox()` call site in
`admin_dashboard.py`. **Verified via Streamlit's `AppTest` harness**,
running the full dashboard (all 6 tabs) in one execution with zero
exceptions - not just a compile check.

### New features
- **Signup**: username is now the person's email address (validated),
  Year of Study is a dropdown, and Course is built from a structured
  Prefix + (Hons)/(Prog) + Course Name picker (auto title-cased), e.g.
  `B.Com (Hons) Accounting`. Same rules applied to the Admin Dashboard's
  "Add Student" form for consistency.
- **Admin password formula**: `firstname(lowercase) + lastname(lowercase) +
  year_of_joining + "123"`, auto-filled (and editable) on both the signup
  page and the "Add Admin" form in the dashboard.
- **Forgot Password tab** added to the login page (the backend endpoint
  already existed; there was no UI for it before).
- **Password column**: Students and Admins tables in the admin dashboard now
  show the user's current plaintext password (backend joins `users` into
  those queries). Updating via Forgot Password immediately reflects here.
- **Exams now carry a `course`**: the Add Exam form lets you pick from
  courses already on record (pulled from existing students/exams).
- **Subjects now carry a `year` and `course`**: same course picker, used to
  scope the reference catalog (still not linked to actual marks storage -
  see the note in the Subjects tab itself).
- **Marksheet Entry redesigned** as a real cascade: Course → Year → Exam →
  Student → an actual marks-entry screen with Subject 1/2/3 inputs. This
  was the missing piece before - selecting Course/Year/Student previously
  had nowhere to go.

### One assumption worth double-checking
The list of course prefixes (`B.A`, `B.Sc`, `B.Tech`, `B.Com`, `MBA`,
`B.Pharma`, `BCA`, plus `BBA` and `LLB` that I added) is a best guess - one
option in the original request was cut off/illegible. It lives in
`frontend/utils/formatting.py` as `COURSE_PREFIXES` - a one-line edit if you
need to add/remove any.


---

## Round 3: data model redesign + Super Admin + more requested fields (this update)

This round implemented the full list from your "Other things to be done"
notes. The biggest structural change: **marks are no longer 3 fixed columns
per exam** - `marksheet_table` now stores one row per (student, exam,
subject), and the Subjects catalogue actually drives what subjects show up
in Marksheet Entry (keyed by Course + Year of study + Batch). This required
schema, backend, and frontend changes together, so it's summarized in one
place:

### Critical bug fixed: "Add Admin" showed blank fields + false "username taken" error
`admin_service.create_admin()` was calling `user_repo.create_user()` (which
already inserts a row into `admin_table` for `designation="admin"`) **and
then** calling `admin_repo.create()` again for the same user - a second
insert into a table with a `UNIQUE(user_id)` constraint. Because
`user_repo.create_user()`'s `with get_db()` block commits independently, the
first (blank - no first/last name, phone, or email were passed to it) insert
had already succeeded by the time the second one failed with a 500. Retrying
then correctly reported "username already taken," because the blank admin
row was real. Fixed by making a single `create_user()` call with every field
passed through. Also added a global handler in `main.py` so any other
uncaught `IntegrityError` becomes a clean validation message instead of a
raw 500.

### Super Admin
- `users.is_super_admin` now drives real behavior: seeded as
  `admin@email.com` / `password123`, permanently at `user_id = 1` /
  `adm_id = 1`.
- Deletion is blocked at **three** layers: the "Delete" button is disabled
  in the UI, `admin_service.delete_admin()` raises `403` if attempted via
  the API directly, and a Postgres trigger (`prevent_super_admin_delete`)
  refuses the `DELETE` at the database level as a last line of defense.

### IDs stay dense and ascending after every add/delete
New `renumber_repo.py` renumbers Exam/Subject/Student/Admin/User IDs into a
gap-free ascending sequence after every create or delete (the Super Admin
always keeps `user_id = 1` / `adm_id = 1`). This relies on every foreign key
that references these tables being declared `ON UPDATE CASCADE` in
`01_schema.sql`, so renumbering a parent row automatically ripples through
to `marksheet_table`, `student_table`, and `admin_table`.

### Exams
- Added `year_of_study` (same dropdown as student signup) and a `month` +
  `year` combo for "when" the exam happens (e.g. "Mid Term - Sep 2026").

### Marksheet Entry (redesigned)
- Selection flow is now Course → Year → **Batch** → Exam (name + Month/Year)
  → Student, exactly as described.
- The number of subject fields shown is no longer fixed at 3 - it's
  whatever subjects exist in the Subjects tab for that exact
  Course/Year/Batch combination.
- Added a **Results** view (subject-wise and overall PASS/FAIL, passing =
  33% of a subject's max marks), visible to admins in this tab and to each
  student on their own dashboard.
- The "All marksheet entries" table now shows Batch, Year, and Exam
  (name + month/year) columns, since the underlying rows carry that data.

### Subjects
- Renamed the tab from "Subjects (catalogue)" to plain "Subjects" and
  dropped the "reference catalog" wording - it's a real, live catalogue now.
- Subjects carry Course + Year of study + Batch + Max marks, and are always
  listed in ascending `subject_id` order.
- IDs renumber after every add/delete (see above).

### Students
- Added a **Batch** field (year of joining, e.g. 2025/2026) to both the
  signup form and the "Add Student" form in the admin dashboard, stored on
  `student_table` and shown in the Students table.
- The Edit/Delete Student form now also lets you update Year of study,
  Batch, and Course (previously only name/phone/email were editable).

### A note on the `01_schema.sql` splitter
The DB-init scripts (`app/db_init.py` and `scripts/init_db.py`) previously
split SQL files on every semicolon, which would have broken the new
Super Admin protection trigger (a PL/pgSQL function body wrapped in
`$$ ... $$` that itself contains semicolons). Rewrote the splitter to be
dollar-quote-aware so it only splits on top-level semicolons.

### Testing note
I don't have a live PostgreSQL instance in this sandbox, so this round was
verified via Python syntax compilation (`py_compile`) across every backend
and frontend file, plus a standalone unit test of the new SQL statement
splitter against the actual `01_schema.sql`/`02_seed_data.sql` files to
confirm the trigger function survives intact. **I was not able to run the
app end-to-end this round** - please run `scripts/init_db.py` and exercise
the flows (especially Add Admin, Marksheet Entry, and deleting a non-Super
admin) before relying on this in anything beyond local dev, and let me know
if anything doesn't behave as expected.

---

## Round 4: tiered pass/fail rule, free-text course entry, Super Admin password guard (this update)

### Marksheet Entry results: tiered overall pass/fail rule
The Results view (subject-wise + overall PASS/FAIL, both roles, 33%-of-max
passing rule) already existed from Round 3 - it used a simple "any subject
fails => overall fail" rule. Replaced with a tiered rule based on how many
subjects the exam has, in `admin_service.failing_subjects_threshold()`:

| Subjects in exam | Fails overall once this many subjects are failed |
|---|---|
| 1-3 | 1 |
| 4-5 | 2 |
| 6-7 | 3 |
| 8+  | `floor(num_subjects / 2)` (e.g. 9 subjects -> 4) |

`compute_result_summary()` now also returns `total_subjects`,
`failed_subjects_count`, and `failing_threshold` alongside `overall_result`,
and both the admin Results table and the student's own dashboard show
"Subjects Failed X / Y (fails at Z)" so it's clear *why* an exam was passed
or failed. Verified with unit tests covering 3/5/9-subject exams at various
fail counts.

### Free-text Course entry (Students / Sign up)
The Prefix (dropdown) + Type (Hons/Prog dropdown) + Course Name (text)
combo didn't fit every degree - MBBS, BBA, LLB, MBA Marketing, B.Tech
Computer Science Engineering, etc. don't follow that pattern. Replaced it
in both the student Sign Up form and the admin "Add Student" form with a
single free-text **Course** field: type the full course string exactly as
it should be stored, with no forced structure. The backend already
accepted arbitrary course strings, so no schema change was needed there.

### Super Admin password can't be reused
No student or admin (other than the Super Admin) can set their password to
the Super Admin's password, case-insensitively. Enforced via a shared
`auth_service.assert_password_not_super_admins()` guard, wired into Sign
Up, Forgot Password, Add Student, and Add Admin - each returns "Password
can't be taken up. Please choose a different password." on a match.

### Verification this round
Full `py_compile` sweep across every backend and frontend `.py` file, plus
an actual import of `app.main:app` and every route module (no live DB
required for import-time checks), plus standalone unit tests of the new
tiered threshold function and `compute_result_summary()` against synthetic
3/5/9-subject marksheets. I still don't have a live PostgreSQL instance in
this sandbox, so please run through Add Student, Sign Up, Forgot Password,
and Marksheet Entry/Results end-to-end before relying on this beyond local
dev, and let me know if anything doesn't behave as expected.

---

You'll run backend and frontend in **two separate integrated terminals**.

### 1. PostgreSQL
Make sure PostgreSQL is installed and running locally, then create the
database:
```bash
createdb student_db
```
(Or use `psql -U postgres` and `CREATE DATABASE student_db;` if `createdb`
isn't on your PATH.)

Check `backend/.env` — it currently points at:
```
DATABASE_URL=postgresql://postgres:postgres@127.0.0.1:5432/student_db
```
Update the username/password to match your local Postgres setup if different.

### 2. Backend terminal
```bash
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python scripts/init_db.py      # creates DB if missing, applies 01_schema.sql + 02_seed_data.sql
uvicorn app.main:app --reload
```
- API docs (interactive, good for poking at endpoints directly):
  `http://127.0.0.1:8000/docs`
- The backend also auto-applies the schema/seed on startup if the `users`
  table doesn't exist yet (via the fixed `db_init.py`) — but running
  `scripts/init_db.py` once up front is the more explicit/reliable path,
  especially the first time.

Seeded login accounts (from `02_seed_data.sql`):
| Username | Password | Role |
|---|---|---|
| `admin@email.com` | `password123` | Super Admin (`user_id`/`adm_id` = 1, cannot be deleted) |
| `rahul.kumar@email.com` | `password123` | student - B.Com (Hons) Accounting, 2nd Year, Batch 2024 |
| `priya.sharma@email.com` | `password123` | student - B.Com (Hons) Accounting, 2nd Year, Batch 2024 |
| `amit.patel@email.com` | `password123` | student - B.A (Hons) Economics, 1st Year, Batch 2025 |
| `sneha.reddy@email.com` | `password123` | student - B.A (Hons) Economics, 1st Year, Batch 2025 |

### 3. Frontend terminal (separate terminal, backend left running)
```bash
cd frontend
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Opens at `http://localhost:8501`. `frontend/config.py` already points at
`http://127.0.0.1:8000` to match the backend — change it there if your
backend runs somewhere else.

### 4. Try it
- Log in as `admin@email.com` / `password123` → you'll see tabs for Students,
  Admins, Pending Approvals, Exams, Subjects, and Marksheet Entry.
- Log in as `rahul.kumar@email.com` / `password123` → you'll see his recorded exams
  and marks.
- Try the **Sign up** tab on the login page with a new account, then check
  **Pending Approvals** as admin to approve it.

---

## Known limitations to be aware of
- When an Admin switches to "Student View" in the sidebar, there's no
  `std_id` tied to their account, so it'll show "No student profile linked."
  Say the word if you'd like a student-picker added there instead.
- Plaintext password storage (see note above).
