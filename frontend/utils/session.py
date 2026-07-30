# utils/session.py
# Handles everything related to st.session_state: login state, JWT token, role, logout.

import streamlit as st


def init_session():
    """Call once at the top of app.py to make sure keys always exist."""
    defaults = {
        "logged_in": False,
        "access_token": None,
        "user_id": None,
        "designation": None,   # "student" or "admin"
        "display_name": None,
        "std_id": None,        # only set when designation == student
        "adm_id": None,        # only set when designation == admin
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def login_user(access_token, user_id, designation, display_name, std_id=None, adm_id=None):
    st.session_state.logged_in = True
    st.session_state.access_token = access_token
    st.session_state.user_id = user_id
    st.session_state.designation = designation
    st.session_state.display_name = display_name
    st.session_state.std_id = std_id
    st.session_state.adm_id = adm_id


def logout_user():
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    init_session()


def is_logged_in() -> bool:
    return st.session_state.get("logged_in", False)


def is_admin() -> bool:
    return st.session_state.get("designation") == "admin"


def is_student() -> bool:
    return st.session_state.get("designation") == "student"


def require_login():
    """Guard to call at the top of any protected page."""
    if not is_logged_in():
        st.warning("Please log in first.")
        st.stop()
