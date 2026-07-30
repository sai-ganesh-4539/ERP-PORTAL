# config.py
# Central place to configure the backend API location.
# Matches the FastAPI backend in student-pro-main (default: uvicorn on 127.0.0.1:8000).

API_BASE_URL = "http://127.0.0.1:8000"

# Timeout (seconds) for every API call
REQUEST_TIMEOUT = 10
