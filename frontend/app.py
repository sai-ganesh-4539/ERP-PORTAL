# app.py
# Entry point. Run with:  streamlit run app.py

import streamlit as st
from utils.session import init_session, is_logged_in, is_admin, logout_user
from pages_ui.login import render_login_page
from pages_ui.admin_dashboard import render_admin_dashboard
from pages_ui.student_dashboard import render_student_dashboard

st.set_page_config(page_title="ERP Portal", page_icon="🎓", layout="wide")

init_session()

if not is_logged_in():
    render_login_page()
    st.stop()

# ---- Logged in: sidebar header + navigation ----
with st.sidebar:
    st.markdown(f"**Logged in as:** {st.session_state.display_name}")
    st.markdown(f"**Role:** {st.session_state.designation}")
    st.divider()

    if is_admin():
        # Admin can access BOTH the admin dashboard and the student view
        view = st.radio("Navigate", ["Admin Dashboard", "Student View"])
    else:
        view = "Student Dashboard"

    st.divider()
    if st.button("Log out"):
        logout_user()
        st.rerun()

# ---- Route to the correct page ----
if is_admin():
    if view == "Admin Dashboard":
        render_admin_dashboard()
    else:
        render_student_dashboard()
else:
    render_student_dashboard()
