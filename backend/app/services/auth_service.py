from fastapi import HTTPException, status

from app.auth import create_access_token
from app.repository import user_repo, student_repo, admin_repo, renumber_repo


def assert_password_not_super_admins(password: str, *, exclude_user_id: int | None = None) -> None:
    """
    Security rule: no student or admin (other than the Super Admin itself)
    may set their password to the Super Admin's password, regardless of
    case. Used on signup, Add Student, Add Admin, and Forgot Password.
    """
    super_admin = user_repo.get_super_admin()
    if not super_admin:
        return
    if exclude_user_id is not None and super_admin["user_id"] == exclude_user_id:
        return
    if (password or "").strip().lower() == (super_admin["user_password"] or "").strip().lower():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password can't be taken up. Please choose a different password.",
        )


def register_user(
    user_name: str,
    user_password: str,
    designation: str,
    first_name: str | None = None,
    last_name: str | None = None,
    phone_no: str | None = None,
    email_id: str | None = None,
    year_of_study: str | None = None,
    course: str | None = None,
    batch: int | None = None,
) -> dict:
    """Register a new user and return a pending confirmation payload."""
    existing = user_repo.find_user_by_username(user_name)
    if existing:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username already taken",
        )

    if designation == "student" and not email_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Student email is required",
        )

    assert_password_not_super_admins(user_password)

    is_approved = False
    is_super_admin = False
    user_repo.create_user(
        user_name,
        user_password,
        designation,
        is_approved=is_approved,
        is_super_admin=is_super_admin,
        first_name=first_name,
        last_name=last_name,
        phone_no=phone_no,
        email_id=email_id,
        year_of_study=year_of_study,
        course=course,
        batch=batch,
    )
    # IDs stay a dense ascending sequence after every add/delete.
    renumber_repo.renumber_users()
    if designation == "student":
        renumber_repo.renumber_students()
    else:
        renumber_repo.renumber_admins()

    user = user_repo.find_user_by_username(user_name)
    user_id = user["user_id"]
    profile = student_repo.find_by_user_id(user_id) if designation == "student" else admin_repo.find_by_user_id(user_id)
    return {
        "message": "Signup successful. Your account is pending admin approval.",
        "user_id": user_id,
        "designation": designation,
        "display_name": profile["first_name"] if profile else user_name,
        "std_id": profile["std_id"] if designation == "student" and profile else None,
        "adm_id": profile["adm_id"] if designation == "admin" and profile else None,
    }


def reset_password(user_name: str, phone_no: str, email_id: str, new_password: str) -> dict:
    user = user_repo.find_user_by_username(user_name)
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

    profile = None
    if user["designation"] == "student":
        profile = student_repo.find_by_user_id(user["user_id"])
    else:
        profile = admin_repo.find_by_user_id(user["user_id"])

    if not profile or profile.get("phone_no") != phone_no or profile.get("email_id") != email_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Email and phone do not match the registered account",
        )

    assert_password_not_super_admins(new_password, exclude_user_id=user["user_id"])

    user_repo.update_password(user["user_id"], new_password)
    return {"message": "Password updated successfully."}


def login_user(username: str, password: str) -> dict:
    """Authenticate user and return auth payload."""
    user = user_repo.find_user_by_username(username)

    if not user or user["user_password"] != password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    if not user["is_approved"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Account is pending approval by an admin.",
        )

    token = create_access_token({"user_id": user["user_id"], "designation": user["designation"]})
    profile = student_repo.find_by_user_id(user["user_id"]) if user["designation"] == "student" else admin_repo.find_by_user_id(user["user_id"])
    return {
        "access_token": token,
        "user_id": user["user_id"],
        "designation": user["designation"],
        "display_name": profile["first_name"] if profile else username,
        "std_id": profile["std_id"] if user["designation"] == "student" and profile else None,
        "adm_id": profile["adm_id"] if user["designation"] == "admin" and profile else None,
    }
