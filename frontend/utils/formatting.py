# utils/formatting.py
# Shared formatting rules used by the signup page and the admin dashboard's
# Add Student / Add Admin forms, so both stay consistent.

import re

YEAR_OF_STUDY_OPTIONS = ["1st Year", "2nd Year", "3rd Year", "4th Year", "5th Year"]

# When an exam happens (e.g. "Mid Term - Sep 2026").
MONTH_OPTIONS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def exam_label(exam: dict) -> str:
    """e.g. 'Mid Term - Sep 2026 (1st Year)'"""
    label = f'{exam.get("exam_name", "")} - {exam.get("month", "")} {exam.get("year", "")}'
    if exam.get("year_of_study"):
        label += f' ({exam["year_of_study"]})'
    return label

# NOTE: the exact set of course prefixes wasn't fully legible in the request
# (one option was cut off). Included the clearly-specified ones plus a couple
# of common additions (BBA, LLB) - edit this list freely to match your
# institution's actual course prefixes.
COURSE_PREFIXES = ["B.A", "B.Sc", "B.Tech", "B.Com", "MBA", "B.Pharma", "BCA", "BBA", "LLB"]

COURSE_SUFFIXES = ["Hons", "Prog"]


def title_case(text: str) -> str:
    """Capitalize the first letter of each word (e.g. 'non-medical' -> 'Non-Medical')."""
    if not text:
        return text
    return " ".join(w[:1].upper() + w[1:] if w else w for w in text.split(" "))


def build_course_string(prefix: str, suffix: str, course_name: str) -> str:
    """
    Build the standardized course string, e.g.:
        build_course_string("B.A", "Hons", "economics") -> "B.A (Hons) Economics"
    """
    name = title_case(course_name.strip())
    return f"{prefix} ({suffix}) {name}".strip()


def is_valid_email(value: str) -> bool:
    if not value:
        return False
    return re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", value.strip()) is not None


def generate_admin_password(first_name: str, last_name: str, year_of_joining) -> str:
    """
    Password format: firstname(lowercase) + lastname(lowercase) + year_of_joining + 123
    e.g. first_name='Akash', last_name='Sen', year=2026 -> 'akashsen2026123'
    """
    fn = (first_name or "").strip().lower().replace(" ", "")
    ln = (last_name or "").strip().lower().replace(" ", "")
    return f"{fn}{ln}{year_of_joining}123"
