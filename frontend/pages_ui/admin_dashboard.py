# pages_ui/admin_dashboard.py

import streamlit as st
from api._client import safe_call
from api import student_api, admin_api, exam_api, subject_api, marksheet_api
from utils.components import show_table, id_selectbox
from utils.formatting import (
    YEAR_OF_STUDY_OPTIONS,
    MONTH_OPTIONS,
    generate_admin_password,
    exam_label,
)


def _derive_course_list(students, exams, subjects=None):
    """Distinct, sorted list of course strings seen across students, exams, and subjects."""
    courses = set()
    for s in students or []:
        if s.get("course"):
            courses.add(s["course"])
    for e in exams or []:
        if e.get("course"):
            courses.add(e["course"])
    for sub in subjects or []:
        if sub.get("course"):
            courses.add(sub["course"])
    return sorted(courses)


def render_admin_dashboard():
    st.title("Admin Dashboard")

    tabs = st.tabs(
        ["Students", "Admins", "Pending Approvals", "Exams", "Subjects", "Marksheet Entry"]
    )

    with tabs[0]:
        _students_tab()
    with tabs[1]:
        _admins_tab()
    with tabs[2]:
        _pending_tab()
    with tabs[3]:
        _exams_tab()
    with tabs[4]:
        _subjects_tab()
    with tabs[5]:
        _marksheet_tab()


# ---------------------------------------------------------------- Students
def _students_tab():
    st.subheader("Students")
    students = safe_call(student_api.list_students) or []
    show_table(students, "No students yet. Add one below.")

    with st.expander("Add student"):
        email_id = st.text_input("Email (used as username)", key="stu_add_email")
        first_name = st.text_input("First name", key="stu_add_fn")
        last_name = st.text_input("Last name", key="stu_add_ln")
        phone_no = st.text_input("Phone number", key="stu_add_phone")
        password = st.text_input("Password", type="password", key="stu_add_pw")

        col_y, col_b = st.columns(2)
        year_of_study = col_y.selectbox("Year of study", YEAR_OF_STUDY_OPTIONS, key="stu_add_year")
        batch = col_b.number_input(
            "Batch (year of joining)", min_value=2000, max_value=2100, step=1, value=2026, key="stu_add_batch"
        )

        course = st.text_input(
            "Course (type it exactly as it should appear)",
            key="stu_add_course",
            placeholder="e.g. B.Com (Hons) Accounting, BBA, MBBS, BCA, LLB, MBA Marketing, "
            "B.Tech Computer Science Engineering",
        )
        st.caption(
            "Type the full course name yourself - it doesn't have to follow a Prefix + "
            "(Hons)/(Prog) + Name pattern, since not every degree does."
        )

        if st.button("Add student", key="stu_add_submit"):
            if not email_id or not password:
                st.error("Email and password are required.")
            elif not first_name:
                st.error("First name is required.")
            else:
                payload = {
                    "user_name": email_id,
                    "user_password": password,
                    "first_name": first_name,
                    "last_name": last_name or None,
                    "phone_no": phone_no or None,
                    "email_id": email_id or None,
                    "year_of_study": year_of_study,
                    "batch": int(batch),
                    "course": course or None,
                }
                if safe_call(student_api.create_student, payload) is not None:
                    st.success("Student added.")
                    st.rerun()

    if students:
        with st.expander("Edit / delete student"):
            std_id = id_selectbox(
                "Student", students, "std_id", ["first_name", "last_name"],
                key="stu_edit_select",
            )
            if std_id is not None:
                record = next(s for s in students if s["std_id"] == std_id)
                with st.form("edit_student"):
                    first_name = st.text_input("First name", record.get("first_name") or "")
                    last_name = st.text_input("Last name", record.get("last_name") or "")
                    phone_no = st.text_input("Phone number", record.get("phone_no") or "")
                    email_id = st.text_input("Email", record.get("email_id") or "")
                    col_y, col_b = st.columns(2)
                    current_year = record.get("year_of_study") or YEAR_OF_STUDY_OPTIONS[0]
                    year_idx = YEAR_OF_STUDY_OPTIONS.index(current_year) if current_year in YEAR_OF_STUDY_OPTIONS else 0
                    year_of_study = col_y.selectbox("Year of study", YEAR_OF_STUDY_OPTIONS, index=year_idx)
                    batch = col_b.number_input(
                        "Batch", min_value=2000, max_value=2100, step=1,
                        value=int(record.get("batch") or 2026),
                    )
                    course = st.text_input("Course", record.get("course") or "")
                    col1, col2 = st.columns(2)
                    update = col1.form_submit_button("Update")
                    remove = col2.form_submit_button("Delete", type="secondary")

                if update:
                    payload = {
                        "first_name": first_name,
                        "last_name": last_name,
                        "phone_no": phone_no,
                        "email_id": email_id,
                        "year_of_study": year_of_study,
                        "batch": int(batch),
                        "course": course,
                    }
                    if safe_call(student_api.update_student, std_id, payload) is not None:
                        st.success("Student updated.")
                        st.rerun()

                if remove:
                    if safe_call(student_api.delete_student, std_id) is not None:
                        st.success("Student deleted.")
                        st.rerun()


# ------------------------------------------------------------------ Admins
def _admins_tab():
    st.subheader("Admins")
    admins = safe_call(admin_api.list_admins) or []
    show_table(admins, "No admins yet. Add one below.")
    st.caption(
        "The permanent Super Admin (marked `is_super_admin`) can never be deleted, "
        "so the portal always stays accessible."
    )

    with st.expander("Add admin"):
        email_id = st.text_input("Email (used as username)", key="adm_add_email")
        first_name = st.text_input("First name", key="adm_add_fn")
        last_name = st.text_input("Last name", key="adm_add_ln")
        phone_no = st.text_input("Phone number", key="adm_add_phone")
        year_of_joining = st.number_input(
            "Year of joining", min_value=2000, max_value=2100, step=1, value=2026, key="adm_add_year"
        )
        generated_pw = generate_admin_password(first_name, last_name, year_of_joining)
        st.caption("Password format: firstname(lowercase) + lastname(lowercase) + year of joining + `123`")
        password = st.text_input("Password (auto-filled, editable)", value=generated_pw, key="adm_add_pw")

        if st.button("Add admin", key="adm_add_submit"):
            if not email_id or not password:
                st.error("Email and password are required.")
            elif not first_name:
                st.error("First name is required.")
            else:
                payload = {
                    "user_name": email_id,
                    "user_password": password,
                    "first_name": first_name,
                    "last_name": last_name or None,
                    "phone_no": phone_no or None,
                    "email_id": email_id or None,
                }
                if safe_call(admin_api.create_admin, payload) is not None:
                    st.success("Admin added.")
                    st.rerun()

    deletable_admins = [a for a in admins if not a.get("is_super_admin")]
    if admins:
        with st.expander("Edit / delete admin"):
            adm_id = id_selectbox(
                "Admin", admins, "adm_id", ["first_name", "last_name"],
                key="adm_edit_select",
            )
            if adm_id is not None:
                record = next(a for a in admins if a["adm_id"] == adm_id)
                is_super = bool(record.get("is_super_admin"))
                if is_super:
                    st.info("This is the permanent Super Admin - it can be edited but never deleted.")
                with st.form("edit_admin"):
                    first_name = st.text_input("First name", record.get("first_name") or "")
                    last_name = st.text_input("Last name", record.get("last_name") or "")
                    phone_no = st.text_input("Phone number", record.get("phone_no") or "")
                    email_id = st.text_input("Email", record.get("email_id") or "")
                    col1, col2 = st.columns(2)
                    update = col1.form_submit_button("Update")
                    remove = col2.form_submit_button(
                        "Delete", type="secondary", disabled=is_super,
                    )

                if update:
                    payload = {
                        "first_name": first_name,
                        "last_name": last_name,
                        "phone_no": phone_no,
                        "email_id": email_id,
                    }
                    if safe_call(admin_api.update_admin, adm_id, payload) is not None:
                        st.success("Admin updated.")
                        st.rerun()

                if remove:
                    if is_super:
                        st.error("The Super Admin account can never be deleted.")
                    elif safe_call(admin_api.delete_admin, adm_id) is not None:
                        st.success("Admin deleted.")
                        st.rerun()


# ------------------------------------------------------------ Pending Approvals
def _pending_tab():
    st.subheader("Pending Approvals")
    st.caption("Users who signed up via the Sign Up tab appear here until an admin approves them.")
    pending = safe_call(admin_api.list_pending_users) or []
    show_table(pending, "No pending sign-ups.")

    if pending:
        user_id = id_selectbox(
            "User to approve", pending, "user_id", ["user_name", "designation"],
            key="pending_select",
        )
        if user_id is not None and st.button("Approve selected user", key="pending_approve_btn"):
            if safe_call(admin_api.approve_user, user_id) is not None:
                st.success("User approved. They can now log in.")
                st.rerun()


# ------------------------------------------------------------------- Exams
def _exams_tab():
    st.subheader("Exams")
    exams = safe_call(exam_api.list_exams) or []
    students = safe_call(student_api.list_students) or []
    show_table(exams, "No exams yet. Add one below.")

    course_options = _derive_course_list(students, exams)

    with st.expander("Add exam"):
        exam_name = st.text_input("Exam name (e.g. Mid Term)", key="exam_add_name")
        year_of_study = st.selectbox(
            "Year of study", YEAR_OF_STUDY_OPTIONS, key="exam_add_yos",
            help="Which student cohort this exam is for.",
        )
        col_m, col_y = st.columns(2)
        month = col_m.selectbox("Month exam is happening", MONTH_OPTIONS, key="exam_add_month")
        year = col_y.number_input(
            "Year exam is happening", min_value=2000, max_value=2100, step=1, value=2026, key="exam_add_year"
        )

        if course_options:
            course = st.selectbox(
                "Course", course_options, key="exam_add_course_select",
                help="Populated from courses already used by students / exams.",
            )
        else:
            course = st.text_input(
                "Course", key="exam_add_course_text",
                help="No courses on record yet - type one (matches the format used at student signup).",
            )

        if st.button("Add exam", key="exam_add_submit"):
            if not exam_name:
                st.error("Exam name is required.")
            else:
                payload = {
                    "exam_name": exam_name,
                    "year_of_study": year_of_study,
                    "month": month,
                    "year": int(year),
                    "course": course or None,
                }
                if safe_call(exam_api.create_exam, payload) is not None:
                    st.success("Exam added.")
                    st.rerun()

    if exams:
        with st.expander("Edit / delete exam"):
            exam_id = id_selectbox(
                "Exam", exams, "exam_id", key="exam_edit_select", label_fn=exam_label,
            )
            if exam_id is not None:
                record = next(e for e in exams if e["exam_id"] == exam_id)
                with st.form("edit_exam"):
                    exam_name = st.text_input("Exam name", record.get("exam_name", ""))
                    current_yos = record.get("year_of_study") or YEAR_OF_STUDY_OPTIONS[0]
                    yos_idx = YEAR_OF_STUDY_OPTIONS.index(current_yos) if current_yos in YEAR_OF_STUDY_OPTIONS else 0
                    year_of_study = st.selectbox("Year of study", YEAR_OF_STUDY_OPTIONS, index=yos_idx)
                    col_m, col_y = st.columns(2)
                    current_month = record.get("month") or MONTH_OPTIONS[0]
                    month_idx = MONTH_OPTIONS.index(current_month) if current_month in MONTH_OPTIONS else 0
                    month = col_m.selectbox("Month", MONTH_OPTIONS, index=month_idx)
                    year = col_y.number_input(
                        "Year", min_value=2000, max_value=2100, step=1,
                        value=int(record.get("year", 2026)),
                    )
                    course = st.text_input("Course", record.get("course") or "")
                    col1, col2 = st.columns(2)
                    update = col1.form_submit_button("Update")
                    remove = col2.form_submit_button("Delete", type="secondary")

                if update:
                    payload = {
                        "exam_name": exam_name,
                        "year_of_study": year_of_study,
                        "month": month,
                        "year": int(year),
                        "course": course or None,
                    }
                    if safe_call(exam_api.update_exam, exam_id, payload) is not None:
                        st.success("Exam updated.")
                        st.rerun()

                if remove:
                    if safe_call(exam_api.delete_exam, exam_id) is not None:
                        st.success("Exam deleted.")
                        st.rerun()


# ---------------------------------------------------------------- Subjects
def _subjects_tab():
    st.subheader("Subjects")
    subjects = safe_call(subject_api.list_subjects) or []
    students = safe_call(student_api.list_students) or []
    exams = safe_call(exam_api.list_exams) or []
    show_table(subjects, "No subjects yet. Add one below.")
    st.caption("Subjects are shown in ascending Subject ID order and drive the subject list in Marksheet Entry.")

    course_options = _derive_course_list(students, exams, subjects)

    with st.expander("Add subject"):
        subject_name = st.text_input("Subject name", key="subj_add_name")
        if course_options:
            course = st.selectbox("Course", course_options, key="subj_add_course_select")
        else:
            course = st.text_input("Course", key="subj_add_course_text")
        col_y, col_b, col_m = st.columns(3)
        year_of_study = col_y.selectbox("Year of study", YEAR_OF_STUDY_OPTIONS, key="subj_add_yos")
        batch = col_b.number_input("Batch", min_value=2000, max_value=2100, step=1, value=2026, key="subj_add_batch")
        max_marks = col_m.number_input("Max marks", min_value=1.0, value=100.0, step=1.0, key="subj_add_max")

        if st.button("Add subject", key="subj_add_submit"):
            if not subject_name:
                st.error("Subject name is required.")
            elif not course:
                st.error("Course is required.")
            else:
                payload = {
                    "subject_name": subject_name,
                    "course": course,
                    "year_of_study": year_of_study,
                    "batch": int(batch),
                    "max_marks": float(max_marks),
                }
                if safe_call(subject_api.create_subject, payload) is not None:
                    st.success("Subject added.")
                    st.rerun()

    if subjects:
        with st.expander("Edit / delete subject"):
            subject_id = id_selectbox(
                "Subject", subjects, "subject_id", ["subject_name"],
                key="subj_edit_select",
            )
            if subject_id is not None:
                record = next(s for s in subjects if s["subject_id"] == subject_id)
                with st.form("edit_subject"):
                    subject_name = st.text_input("Subject name", record.get("subject_name", ""))
                    course = st.text_input("Course", record.get("course") or "")
                    col_y, col_b, col_m = st.columns(3)
                    current_yos = record.get("year_of_study") or YEAR_OF_STUDY_OPTIONS[0]
                    yos_idx = YEAR_OF_STUDY_OPTIONS.index(current_yos) if current_yos in YEAR_OF_STUDY_OPTIONS else 0
                    year_of_study = col_y.selectbox("Year of study", YEAR_OF_STUDY_OPTIONS, index=yos_idx)
                    batch = col_b.number_input(
                        "Batch", min_value=2000, max_value=2100, step=1,
                        value=int(record.get("batch") or 2026),
                    )
                    max_marks = col_m.number_input(
                        "Max marks", min_value=1.0, value=float(record.get("max_marks") or 100.0), step=1.0,
                    )
                    col1, col2 = st.columns(2)
                    update = col1.form_submit_button("Update")
                    remove = col2.form_submit_button("Delete", type="secondary")

                if update:
                    payload = {
                        "subject_name": subject_name,
                        "course": course or None,
                        "year_of_study": year_of_study,
                        "batch": int(batch),
                        "max_marks": float(max_marks),
                    }
                    if safe_call(subject_api.update_subject, subject_id, payload) is not None:
                        st.success("Subject updated.")
                        st.rerun()

                if remove:
                    if safe_call(subject_api.delete_subject, subject_id) is not None:
                        st.success("Subject deleted.")
                        st.rerun()


# ----------------------------------------------------------- Marksheet Entry
def _marksheet_tab():
    st.subheader("Marksheet Entry")
    st.caption(
        "Course -> Year -> Batch -> Exam -> Student. The subjects for that combination "
        "appear automatically from the Subjects catalogue."
    )

    students = safe_call(student_api.list_students) or []
    exams = safe_call(exam_api.list_exams) or []
    subjects_all = safe_call(subject_api.list_subjects) or []

    if not (students and exams):
        st.info("Add at least one student and one exam before entering marks.")
        return

    course_options = _derive_course_list(students, exams, subjects_all)
    if not course_options:
        st.info("No courses on record yet - add a course to a student or exam first.")
        return

    # Step 1: Course
    course = st.selectbox("Course", course_options, key="mk_select_course")

    # Step 2: Year of study
    years_for_course = sorted({
        s["year_of_study"] for s in students
        if s.get("course") == course and s.get("year_of_study")
    })
    if not years_for_course:
        years_for_course = YEAR_OF_STUDY_OPTIONS
    year_of_study = st.selectbox("Year", years_for_course, key="mk_select_year")

    # Step 3: Batch
    batches_for_course_year = sorted({
        s["batch"] for s in students
        if s.get("course") == course and s.get("year_of_study") == year_of_study and s.get("batch") is not None
    }, reverse=True)
    if not batches_for_course_year:
        st.info(f"No students recorded yet for '{course}' - {year_of_study}. Add a student first.")
        return
    batch = st.selectbox("Batch", batches_for_course_year, key="mk_select_batch")

    # Step 4: Exam (name + Month-Year combo)
    exams_for_selection = [
        e for e in exams
        if e.get("course") == course and (e.get("year_of_study") in (None, year_of_study))
    ]
    if not exams_for_selection:
        st.info(f"No exams recorded yet for '{course}' - {year_of_study}. Add one in the Exams tab.")
        return
    exam_id = id_selectbox(
        "Exam Name (Mid Term/Final Term) + Month/Year", exams_for_selection,
        "exam_id", key="mk_select_exam", label_fn=exam_label,
    )
    if exam_id is None:
        return

    # Step 5: Student
    students_for_selection = [
        s for s in students
        if s.get("course") == course and s.get("year_of_study") == year_of_study and s.get("batch") == batch
    ]
    if not students_for_selection:
        st.info("No students recorded yet for this Course / Year / Batch.")
        return
    std_id = id_selectbox(
        "Student", students_for_selection, "std_id", ["first_name", "last_name"],
        key="mk_select_student",
    )
    if std_id is None:
        return

    # Step 6: subjects auto-populated for this Course / Year / Batch
    subjects = safe_call(marksheet_api.get_marksheet_subjects, course, year_of_study, int(batch)) or []

    st.divider()
    if not subjects:
        st.warning(
            f"No subjects found for **{course} {year_of_study} - Batch {batch}**. "
            "Add them first in the Subjects tab."
        )
    else:
        st.markdown(f"**Enter marks** — {course} {year_of_study} - Batch {batch}")
        existing_entries = safe_call(marksheet_api.get_student_marksheet_admin, std_id) or []
        existing_by_subject = {e["subject_id"]: e for e in existing_entries if e.get("exam_id") == exam_id}

        marks_inputs = {}
        cols = st.columns(min(3, len(subjects)))
        for i, subj in enumerate(subjects):
            col = cols[i % len(cols)]
            default_val = float(existing_by_subject.get(subj["subject_id"], {}).get("marks_obtained", 0.0))
            marks_inputs[subj["subject_id"]] = col.number_input(
                f'{subj["subject_name"]} (max {subj["max_marks"]:g})',
                min_value=0.0, max_value=float(subj["max_marks"]), step=0.5,
                value=default_val, key=f'mk_new_subj_{subj["subject_id"]}',
            )

        if st.button("Save marks", key="mk_save_btn"):
            if safe_call(marksheet_api.save_marks, std_id, exam_id, marks_inputs) is not None:
                st.success("Marks saved.")
                st.rerun()

    st.divider()
    st.markdown("**All marksheet entries**")
    entries = safe_call(marksheet_api.list_all_marks) or []
    show_table(entries, "No entries yet.")

    if entries:
        with st.expander("Edit / delete an entry"):
            def label(e):
                return (
                    f'{e.get("first_name","")} {e.get("last_name") or ""} - '
                    f'{e.get("subject_name","")} - {e.get("exam_name","")} '
                    f'({e.get("exam_month","")} {e.get("exam_year","")}) [{e.get("subject_result","")}]'
                )
            options = {e["marksheet_id"]: label(e) for e in entries}
            selected_label = st.selectbox("Entry", options=list(options.values()), key="mk_edit_entry_select")
            marksheet_id = next(k for k, v in options.items() if v == selected_label)
            record = next(e for e in entries if e["marksheet_id"] == marksheet_id)

            with st.form("edit_marks"):
                marks_e = st.number_input(
                    f'Marks (max {record.get("max_marks", 100):g})',
                    min_value=0.0, max_value=float(record.get("max_marks", 100)), step=0.5,
                    value=float(record["marks_obtained"]),
                )
                colu, cold = st.columns(2)
                update = colu.form_submit_button("Update")
                remove = cold.form_submit_button("Delete", type="secondary")

            if update:
                if safe_call(marksheet_api.update_marks, marksheet_id, marks_e) is not None:
                    st.success("Marks updated.")
                    st.rerun()

            if remove:
                if safe_call(marksheet_api.delete_marks, marksheet_id) is not None:
                    st.success("Entry deleted.")
                    st.rerun()

    # ---------------------------------------------------------- Results view
    st.divider()
    st.markdown("**Results (subject-wise and overall PASS/FAIL)**")
    st.caption(
        "Passing marks = 33% of a subject's maximum marks. Overall result fails once enough "
        "subjects are failed: 1-3 subjects -> 1 fail, 4-5 -> 2 fails, 6-7 -> 3 fails, "
        "8+ -> floor(subjects/2) fails. Visible to admins here and to each student on their own dashboard."
    )
    results = safe_call(marksheet_api.get_results) or []
    if not results:
        st.info("No results to show yet - enter marks above first.")
    else:
        summary_rows = []
        for r in results:
            summary_rows.append({
                "Student": f'{r.get("first_name","")} {r.get("last_name") or ""}',
                "Course": r.get("course"),
                "Exam": f'{r.get("exam_name","")} - {r.get("exam_month","")} {r.get("exam_year","")}',
                "Total": f'{r.get("total_marks_obtained", 0):.2f} / {r.get("total_max_marks", 0):.2f}',
                "Subjects Failed": f'{r.get("failed_subjects_count", 0)} / {r.get("total_subjects", len(r.get("subjects", [])))} (fails at {r.get("failing_threshold", "?")})',
                "Overall Result": r.get("overall_result"),
            })
        show_table(summary_rows)

        with st.expander("View subject-wise breakdown for one result"):
            def result_label(r):
                return (
                    f'{r.get("first_name","")} {r.get("last_name") or ""} - '
                    f'{r.get("exam_name","")} ({r.get("exam_month","")} {r.get("exam_year","")}) '
                    f'[{r.get("overall_result","")}]'
                )
            options = {i: result_label(r) for i, r in enumerate(results)}
            selected_label = st.selectbox("Result", options=list(options.values()), key="mk_result_detail_select")
            selected_idx = next(k for k, v in options.items() if v == selected_label)
            selected_result = results[selected_idx]
            show_table(selected_result.get("subjects", []))
