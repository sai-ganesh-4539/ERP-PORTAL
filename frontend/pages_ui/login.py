# pages_ui/login.py

import streamlit as st
from api import auth_api
from api._client import safe_call
from utils.session import login_user
from utils.formatting import (
    YEAR_OF_STUDY_OPTIONS,
    is_valid_email,
    generate_admin_password,
)


def render_login_page():
    st.title("ERP Portal")

    tab_login, tab_signup, tab_forgot = st.tabs(["Login", "Sign up", "Forgot password"])

    with tab_login:
        _login_form()

    with tab_signup:
        _signup_form()

    with tab_forgot:
        _forgot_password_form()


def _login_form():
    with st.form("login_form"):
        user_name = st.text_input("Username (your Email ID)")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login")

    if submitted:
        if not user_name or not password:
            st.error("Please enter both username and password.")
            return

        result = safe_call(auth_api.login, user_name, password)
        if result is None:
            return  # error already shown by safe_call

        login_user(
            access_token=result["access_token"],
            user_id=result["user_id"],
            designation=result["designation"],
            display_name=result.get("display_name", user_name),
            std_id=result.get("std_id"),
            adm_id=result.get("adm_id"),
        )
        st.success(f"Welcome, {result.get('display_name', user_name)}!")
        st.rerun()


def _signup_form():
    st.caption(
        "New accounts require admin approval before you can log in "
        "(this matches the backend's approval workflow)."
    )
    designation = st.selectbox("I am a...", ["student", "admin"], key="su_desig")

    if designation == "student":
        _student_signup_form()
    else:
        _admin_signup_form()


def _student_signup_form():
    st.markdown("**Username should be your Mail ID.**")
    email_id = st.text_input("Email (this is also your username)", key="su_email")

    first_name = st.text_input("First name", key="su_fn")
    last_name = st.text_input("Last name", key="su_ln")
    phone_no = st.text_input("Phone number", key="su_phone")

    col_y, col_b = st.columns(2)
    year_of_study = col_y.selectbox("Year of study", YEAR_OF_STUDY_OPTIONS, key="su_year")
    batch = col_b.number_input(
        "Batch (year of joining)", min_value=2000, max_value=2100, step=1, value=2026, key="su_batch"
    )

    course = st.text_input(
        "Course (type it exactly as it should appear)",
        key="su_course",
        placeholder="e.g. B.Com (Hons) Accounting, BBA, MBBS, BCA, LLB, MBA Marketing, "
        "B.Tech Computer Science Engineering",
    )
    st.caption(
        "Type the full course name yourself - it doesn't have to follow a Prefix + "
        "(Hons)/(Prog) + Name pattern, since not every degree does (MBBS, BBA, LLB, "
        "MBA Marketing, etc. all work as typed)."
    )

    password = st.text_input("Choose a password", type="password", key="su_pw")

    if st.button("Sign up", key="su_submit_student"):
        if not email_id or not is_valid_email(email_id):
            st.error("Please enter a valid email address - it will be used as your username.")
            return
        if not password:
            st.error("Please choose a password.")
            return
        if not course.strip():
            st.error("Please enter your course name.")
            return

        payload = {
            "user_name": email_id,
            "user_password": password,
            "designation": "student",
            "first_name": first_name or None,
            "last_name": last_name or None,
            "phone_no": phone_no or None,
            "email_id": email_id,
            "year_of_study": year_of_study,
            "batch": int(batch),
            "course": course,
        }
        result = safe_call(auth_api.register, payload)
        if result is None:
            return
        st.success(result.get("message", "Signup successful. Awaiting admin approval."))


def _admin_signup_form():
    st.markdown("**Username should be your Mail ID.**")
    email_id = st.text_input("Email (this is also your username)", key="su_adm_email")

    first_name = st.text_input("First name", key="su_adm_fn")
    last_name = st.text_input("Last name", key="su_adm_ln")
    phone_no = st.text_input("Phone number", key="su_adm_phone")
    year_of_joining = st.number_input(
        "Year of joining", min_value=2000, max_value=2100, step=1, value=2026, key="su_adm_year"
    )

    generated_pw = generate_admin_password(first_name, last_name, year_of_joining)
    st.caption(
        "Password format: firstname (lowercase) + lastname (lowercase) + year of joining + `123`"
    )
    password = st.text_input(
        "Password (auto-filled, editable)", value=generated_pw, key="su_adm_pw"
    )

    if st.button("Sign up", key="su_submit_admin"):
        if not email_id or not is_valid_email(email_id):
            st.error("Please enter a valid email address - it will be used as your username.")
            return
        if not first_name or not last_name:
            st.error("First and last name are required to generate the password format.")
            return

        payload = {
            "user_name": email_id,
            "user_password": password,
            "designation": "admin",
            "first_name": first_name or None,
            "last_name": last_name or None,
            "phone_no": phone_no or None,
            "email_id": email_id,
        }
        result = safe_call(auth_api.register, payload)
        if result is None:
            return
        st.success(result.get("message", "Signup successful. Awaiting admin approval."))


def _forgot_password_form():
    st.caption("Verifies against the phone number and email on file, then sets a new password.")
    with st.form("forgot_pw_form"):
        user_name = st.text_input("Username (Email ID)", key="fp_uname")
        phone_no = st.text_input("Phone number on file", key="fp_phone")
        email_id = st.text_input("Email on file", key="fp_email")
        new_password = st.text_input("New password", type="password", key="fp_new_pw")
        submitted = st.form_submit_button("Reset password")

    if submitted:
        if not (user_name and phone_no and email_id and new_password):
            st.error("Please fill in all fields.")
            return
        result = safe_call(auth_api.reset_password, user_name, phone_no, email_id, new_password)
        if result is None:
            return
        st.success(result.get("message", "Password updated successfully."))
