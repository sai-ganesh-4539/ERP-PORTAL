# api/_client.py
# Thin wrapper around `requests` so every api/*.py module shares one
# consistent way of calling the FastAPI backend, including attaching the
# JWT bearer token issued by POST /auth/login.

import requests
import streamlit as st
from config import API_BASE_URL, REQUEST_TIMEOUT


class ApiError(Exception):
    pass


def _auth_headers() -> dict:
    token = st.session_state.get("access_token")
    if token:
        return {"Authorization": f"Bearer {token}"}
    return {}


def _handle(response: requests.Response):
    if response.status_code >= 400:
        try:
            detail = response.json().get("detail", response.text)
        except Exception:
            detail = response.text
        raise ApiError(f"[{response.status_code}] {detail}")
    if response.status_code == 204 or not response.content:
        return None
    return response.json()


def get(path: str, params: dict = None, auth: bool = True):
    headers = _auth_headers() if auth else {}
    r = requests.get(f"{API_BASE_URL}{path}", params=params, headers=headers, timeout=REQUEST_TIMEOUT)
    return _handle(r)


def post(path: str, json: dict = None, auth: bool = True):
    headers = _auth_headers() if auth else {}
    r = requests.post(f"{API_BASE_URL}{path}", json=json, headers=headers, timeout=REQUEST_TIMEOUT)
    return _handle(r)


def put(path: str, json: dict = None, auth: bool = True):
    headers = _auth_headers() if auth else {}
    r = requests.put(f"{API_BASE_URL}{path}", json=json, headers=headers, timeout=REQUEST_TIMEOUT)
    return _handle(r)


def delete(path: str, auth: bool = True):
    headers = _auth_headers() if auth else {}
    r = requests.delete(f"{API_BASE_URL}{path}", headers=headers, timeout=REQUEST_TIMEOUT)
    return _handle(r)


def safe_call(func, *args, **kwargs):
    """Wrap any api call, show a Streamlit error, and return None on failure."""
    try:
        return func(*args, **kwargs)
    except ApiError as e:
        st.error(f"API error: {e}")
        return None
    except requests.exceptions.ConnectionError:
        st.error("Could not reach the backend API. Is FastAPI running on the configured API_BASE_URL?")
        return None
    except requests.exceptions.Timeout:
        st.error("The request timed out. Please try again.")
        return None
