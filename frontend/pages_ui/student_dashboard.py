# pages_ui/student_dashboard.py
#
# Marks are stored one row per (student, exam, subject) - the subject list
# for a given exam is driven by the Subjects catalogue for the student's
# Course/Year/Batch. Results (subject-wise and overall PASS/FAIL, at 33% of
# each subject's max marks) are computed server-side and shared with the
# admin dashboard's results view.

import streamlit as st
from api._client import safe_call
from api import student_api
from utils.components import show_table


def render_student_dashboard():
    st.title("My Marksheet")

    std_id = st.session_state.get("std_id")
    if std_id is None:
        st.error("No student profile linked to this account.")
        return

    results = safe_call(student_api.get_student_results, std_id) or []

    if not results:
        st.info("No marks have been recorded for you yet.")
        return

    def label(r):
        return f'{r.get("exam_name","")} - {r.get("exam_month","")} {r.get("exam_year","")}'

    options = {label(r): r for r in results}
    selected_label = st.selectbox("Exam", options=list(options.keys()))
    selected = options[selected_label]

    col1, col2, col3 = st.columns(3)
    col1.metric("Total marks", f'{selected["total_marks_obtained"]:.2f} / {selected["total_max_marks"]:.2f}')
    col2.metric("Overall Result", selected["overall_result"])
    col3.metric(
        "Subjects failed",
        f'{selected.get("failed_subjects_count", 0)} / {selected.get("total_subjects", len(selected.get("subjects", [])))}',
        help=f'Overall result is FAIL once {selected.get("failing_threshold", "?")} or more subjects are failed.',
    )
    if selected.get("course"):
        st.caption(f'Course: {selected["course"]}')

    st.markdown("**Subject-wise marks**")
    subject_rows = [
        {
            "Subject": s["subject_name"],
            "Marks Obtained": s["marks_obtained"],
            "Max Marks": s["max_marks"],
            "Passing Marks (33%)": s["passing_marks"],
            "Result": s["subject_result"],
        }
        for s in selected.get("subjects", [])
    ]
    show_table(subject_rows)

    st.divider()
    st.markdown("**All my results**")
    summary_rows = [
        {
            "Exam": label(r),
            "Total": f'{r["total_marks_obtained"]:.2f} / {r["total_max_marks"]:.2f}',
            "Subjects Failed": f'{r.get("failed_subjects_count", 0)} / {r.get("total_subjects", len(r.get("subjects", [])))}',
            "Overall Result": r["overall_result"],
        }
        for r in results
    ]
    show_table(summary_rows)
