DROP TABLE IF EXISTS marksheet_table CASCADE;
DROP TABLE IF EXISTS exam_table CASCADE;
DROP TABLE IF EXISTS subject_table CASCADE;
DROP TABLE IF EXISTS admin_table CASCADE;
DROP TABLE IF EXISTS student_table CASCADE;
DROP TABLE IF EXISTS users CASCADE;

CREATE TABLE users (
    user_id        SERIAL PRIMARY KEY,
    user_name      VARCHAR(50)  NOT NULL UNIQUE,
    user_password  VARCHAR(255) NOT NULL,
    designation    VARCHAR(10)  NOT NULL CHECK (designation IN ('student', 'admin')),
    is_approved    BOOLEAN      NOT NULL DEFAULT FALSE,
    is_super_admin BOOLEAN      NOT NULL DEFAULT FALSE,
    created_at     TIMESTAMP    NOT NULL DEFAULT NOW()
);

-- ── Students ──────────────────────────────────────────────────────────────
-- "batch" = the joining/admission year of the student (e.g. 2025, 2026),
-- as requested in "Students section" changes.
CREATE TABLE student_table (
    std_id        SERIAL PRIMARY KEY,
    user_id       INT NOT NULL UNIQUE REFERENCES users(user_id) ON DELETE CASCADE ON UPDATE CASCADE,
    first_name    VARCHAR(50)  NOT NULL,
    last_name     VARCHAR(50),
    phone_no      VARCHAR(15),
    email_id      VARCHAR(100) UNIQUE,
    year_of_study VARCHAR(20),
    batch         INT CHECK (batch BETWEEN 2000 AND 2100),
    course        VARCHAR(100)
);

CREATE INDEX idx_student_user_id ON student_table(user_id);

CREATE TABLE admin_table (
    adm_id      SERIAL PRIMARY KEY,
    user_id     INT NOT NULL UNIQUE REFERENCES users(user_id) ON DELETE CASCADE ON UPDATE CASCADE,
    first_name  VARCHAR(50)  NOT NULL,
    last_name   VARCHAR(50),
    phone_no    VARCHAR(15),
    email_id    VARCHAR(100) UNIQUE
);

CREATE INDEX idx_admin_user_id ON admin_table(user_id);

-- ── Exams ─────────────────────────────────────────────────────────────────
-- year_of_study : which student cohort this exam belongs to (1st Year / 2nd
--                 Year / ... - same options as the student signup dropdown)
-- month + year   : WHEN the exam is happening, e.g. "Sep" + 2026, "May" + 2025
CREATE TABLE exam_table (
    exam_id       SERIAL PRIMARY KEY,
    exam_name     VARCHAR(100) NOT NULL,
    year_of_study VARCHAR(20),
    month         VARCHAR(15)  NOT NULL,
    year          INT NOT NULL CHECK (year BETWEEN 2000 AND 2100),
    course        VARCHAR(100),
    UNIQUE (exam_name, year_of_study, month, year, course)
);

-- ── Subjects (catalogue) ─────────────────────────────────────────────────
-- A subject belongs to a specific Course + Year of study + Batch, so the
-- Marksheet Entry screen can look up "which subjects apply" automatically.
CREATE TABLE subject_table (
    subject_id    SERIAL PRIMARY KEY,
    subject_name  VARCHAR(100) NOT NULL,
    course        VARCHAR(100),
    year_of_study VARCHAR(20),
    batch         INT CHECK (batch BETWEEN 2000 AND 2100),
    max_marks     NUMERIC(6,2) NOT NULL DEFAULT 100,
    UNIQUE (subject_name, course, year_of_study, batch)
);

-- ── Marksheet ─────────────────────────────────────────────────────────────
-- One row per (student, exam, subject) so the number of subjects entered is
-- driven entirely by the subject catalogue for that course/year/batch,
-- rather than a fixed "3 subjects per exam".
CREATE TABLE marksheet_table (
    id               SERIAL PRIMARY KEY,
    std_id           INT NOT NULL REFERENCES student_table(std_id) ON DELETE CASCADE ON UPDATE CASCADE,
    exam_id          INT NOT NULL REFERENCES exam_table(exam_id) ON DELETE CASCADE ON UPDATE CASCADE,
    subject_id       INT NOT NULL REFERENCES subject_table(subject_id) ON DELETE CASCADE ON UPDATE CASCADE,
    marks_obtained   NUMERIC(6,2) NOT NULL CHECK (marks_obtained >= 0),
    UNIQUE (std_id, exam_id, subject_id)
);

CREATE INDEX idx_marksheet_std_id     ON marksheet_table(std_id);
CREATE INDEX idx_marksheet_exam_id    ON marksheet_table(exam_id);
CREATE INDEX idx_marksheet_subject_id ON marksheet_table(subject_id);

-- Passing rule: 33% of the subject's maximum marks.
CREATE OR REPLACE VIEW student_marksheet_view AS
SELECT
    m.id AS marksheet_id,
    s.std_id,
    s.first_name,
    s.last_name,
    s.course        AS student_course,
    s.year_of_study AS student_year_of_study,
    s.batch         AS student_batch,
    e.exam_id,
    e.exam_name,
    e.year_of_study AS exam_year_of_study,
    e.month         AS exam_month,
    e.year          AS exam_year,
    e.course        AS exam_course,
    sub.subject_id,
    sub.subject_name,
    sub.max_marks,
    m.marks_obtained,
    ROUND(sub.max_marks * 0.33, 2) AS passing_marks,
    CASE WHEN m.marks_obtained >= (sub.max_marks * 0.33) THEN 'PASS' ELSE 'FAIL' END AS subject_result
FROM marksheet_table m
JOIN student_table s   ON s.std_id = m.std_id
JOIN exam_table e      ON e.exam_id = m.exam_id
JOIN subject_table sub ON sub.subject_id = m.subject_id;

-- ── Super Admin protection (defense in depth, on top of the app-level checks) ──
CREATE OR REPLACE FUNCTION prevent_super_admin_delete() RETURNS TRIGGER AS $$
BEGIN
    IF OLD.is_super_admin THEN
        RAISE EXCEPTION 'The Super Admin account cannot be deleted.';
    END IF;
    RETURN OLD;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_prevent_super_admin_delete ON users;
CREATE TRIGGER trg_prevent_super_admin_delete
    BEFORE DELETE ON users
    FOR EACH ROW
    EXECUTE FUNCTION prevent_super_admin_delete();
