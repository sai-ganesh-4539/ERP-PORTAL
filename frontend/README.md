# ERP Portal — Streamlit Frontend

Frontend-only scaffold. Assumes a FastAPI backend exposing the endpoints
documented at the top of each file in `api/`.

## Setup in VS Code

1. **Open the folder**
   `File > Open Folder...` → select `erp_frontend`.

2. **Create a virtual environment** (Terminal → New Terminal, inside VS Code):
   ```bash
   python -m venv venv
   ```
   - Windows: `venv\Scripts\activate`
   - Mac/Linux: `source venv/bin/activate`

   VS Code may prompt *"We noticed a new environment..."* — click **Yes**
   so it becomes the interpreter used by the integrated terminal and by
   IntelliSense. If it doesn't prompt, set it manually:
   `Ctrl+Shift+P` (or `Cmd+Shift+P`) → **Python: Select Interpreter** →
   pick the one inside `venv`.

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Point it at your backend**
   Open `config.py` and set `API_BASE_URL` to wherever FastAPI is running
   (default assumes `http://127.0.0.1:8000`).

5. **Run the app** (from the integrated terminal):
   ```bash
   streamlit run app.py
   ```
   It opens automatically at `http://localhost:8501`. Every time you save
   a file, Streamlit will offer to "Rerun" in the browser tab.

   Tip: install the **Streamlit** extension or just keep the terminal
   pinned in the VS Code bottom panel — no separate app needed.

## Project layout
```
erp_frontend/
├── app.py                   # entry point + role-based routing
├── config.py                 # API_BASE_URL
├── api/                      # one file per backend resource
│   ├── _client.py             # shared requests wrapper + error handling
│   ├── auth_api.py
│   ├── student_api.py
│   ├── admin_api.py
│   ├── exam_api.py
│   ├── subject_api.py
│   └── marksheet_api.py
├── pages_ui/
│   ├── login.py
│   ├── admin_dashboard.py     # tabs: Students / Admins / Exams / Subjects / Marksheet Entry
│   └── student_dashboard.py   # exam + subject filter, view own marks
├── utils/
│   ├── session.py             # login/logout/session_state helpers
│   └── components.py          # shared table + selectbox helpers
└── requirements.txt
```

## Backend contract this frontend expects

- `POST /login` → `{user_id, designation, display_name, std_id, adm_id}`
- `GET/POST/PUT/DELETE /students`, `/admins`, `/exams`, `/subjects`
- `GET/POST/PUT/DELETE /marksheet` (filterable by `std_id`, `exam_id`, `subject_id`)

This assumes the schema change we agreed on: `subject_table` is new, and
`marksheet_table` becomes one row per (std_id, exam_id, subject_id) with a
`marks` column, instead of fixed `subject_1_marks` / `subject_2_marks` /
`subject_3_marks` columns. Update `01_schema.sql` and the FastAPI models to
match before wiring this up for real — otherwise the calls in `api/*.py`
won't line up with your backend responses.

## Known limitation to be aware of
When an **Admin** switches to "Student View" in the sidebar, there's no
`std_id` tied to their account, so that view will show "No student profile
linked." If you want admins to be able to preview a specific student's
marksheet, that page would need a student-picker instead of always using
`st.session_state.std_id` — happy to add that if useful.
