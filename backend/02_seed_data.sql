-- ============================================
-- Run this in DBeaver or psql after 01_schema.sql
-- Creates the database tables and inserts sample data
-- ============================================

-- ── Super Admin (permanent, user_id = 1 / adm_id = 1, cannot be deleted) ──
INSERT INTO users (user_name, user_password, designation, is_approved, is_super_admin) VALUES
('admin@email.com', 'password123', 'admin', true, true);

INSERT INTO admin_table (user_id, first_name, last_name, phone_no, email_id) VALUES
(1, 'Superadmin', NULL, NULL, 'admin@email.com');

-- ── Other Users (plain text passwords for local testing) ─────────────────
-- Usernames are email addresses, matching the "username = email" convention.

INSERT INTO users (user_name, user_password, designation, is_approved, is_super_admin) VALUES
('rahul.kumar@email.com',   'password123', 'student', true, false),
('priya.sharma@email.com',  'password123', 'student', true, false),
('amit.patel@email.com',    'password123', 'student', true, false),
('sneha.reddy@email.com',   'password123', 'student', true, false);

-- ── Students ──────────────────────────────────────────────────────────────

INSERT INTO student_table (user_id, first_name, last_name, phone_no, email_id, year_of_study, batch, course) VALUES
(2, 'Rahul',  'Kumar',  '9876543210', 'rahul.kumar@email.com',  '2nd Year', 2024, 'B.Com (Hons) Accounting'),
(3, 'Priya',  'Sharma', '9876543211', 'priya.sharma@email.com', '2nd Year', 2024, 'B.Com (Hons) Accounting'),
(4, 'Amit',   'Patel',  '9876543212', 'amit.patel@email.com',   '1st Year', 2025, 'B.A (Hons) Economics'),
(5, 'Sneha',  'Reddy',  '9876543213', 'sneha.reddy@email.com',  '1st Year', 2025, 'B.A (Hons) Economics');

-- ── Exams ─────────────────────────────────────────────────────────────────

INSERT INTO exam_table (exam_name, year_of_study, month, year, course) VALUES
('Mid Term',   '2nd Year', 'Sep', 2024, 'B.Com (Hons) Accounting'),
('Final Exam', '2nd Year', 'Dec', 2024, 'B.Com (Hons) Accounting'),
('Mid Term',   '1st Year', 'Sep', 2025, 'B.A (Hons) Economics'),
('Final Exam', '1st Year', 'Dec', 2025, 'B.A (Hons) Economics');

-- ── Subjects (catalogue) ────────────────────────────────────────────────
-- Keyed by Course + Year of study + Batch, so Marksheet Entry can look them
-- up automatically once Course/Year/Batch/Student are selected.

INSERT INTO subject_table (subject_name, course, year_of_study, batch, max_marks) VALUES
('Financial Accounting', 'B.Com (Hons) Accounting', '2nd Year', 2024, 100),
('Business Law',         'B.Com (Hons) Accounting', '2nd Year', 2024, 100),
('Cost Accounting',      'B.Com (Hons) Accounting', '2nd Year', 2024, 100),
('Microeconomics',       'B.A (Hons) Economics',    '1st Year', 2025, 100),
('Indian Folklores',     'B.A (Hons) Economics',    '1st Year', 2025, 100),
('Statistics',           'B.A (Hons) Economics',    '1st Year', 2025, 100);

-- ── Marksheets ────────────────────────────────────────────────────────────
-- One row per (student, exam, subject).

INSERT INTO marksheet_table (std_id, exam_id, subject_id, marks_obtained) VALUES
-- Rahul (B.Com, Mid Term exam_id 1)
(1, 1, 1, 85.50), (1, 1, 2, 78.00), (1, 1, 3, 92.00),
-- Rahul (B.Com, Final exam_id 2)
(1, 2, 1, 88.00), (1, 2, 2, 82.50), (1, 2, 3, 90.00),
-- Priya (B.Com, Mid Term exam_id 1)
(2, 1, 1, 92.00), (2, 1, 2, 95.00), (2, 1, 3, 88.50),
-- Priya (B.Com, Final exam_id 2)
(2, 2, 1, 94.00), (2, 2, 2, 91.00), (2, 2, 3, 93.00),
-- Amit (B.A, Mid Term exam_id 3)
(3, 3, 4, 72.00), (3, 3, 5, 68.50), (3, 3, 6, 30.00),
-- Amit (B.A, Final exam_id 4)
(3, 4, 4, 78.00), (3, 4, 5, 74.00), (3, 4, 6, 80.50),
-- Sneha (B.A, Mid Term exam_id 3)
(4, 3, 4, 88.00), (4, 3, 5, 91.50), (4, 3, 6, 86.00),
-- Sneha (B.A, Final exam_id 4)
(4, 4, 4, 90.00), (4, 4, 5, 89.00), (4, 4, 6, 92.50);

-- ── Verify Data ──────────────────────────────────────────────────────────

SELECT '--- USERS ---' AS info;
SELECT user_id, user_name, designation, is_super_admin FROM users;

SELECT '--- STUDENTS ---' AS info;
SELECT * FROM student_table;

SELECT '--- EXAMS ---' AS info;
SELECT * FROM exam_table;

SELECT '--- SUBJECTS ---' AS info;
SELECT * FROM subject_table;

SELECT '--- MARKSHEETS (View) ---' AS info;
SELECT * FROM student_marksheet_view;
