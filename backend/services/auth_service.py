from backend.services import database_service


def authenticate_student(roll_number: str, password: str | None) -> dict | None:
    student = database_service.get_student_by_roll(roll_number.strip())
    if not student:
        return None

    stored_password = (student.get("password") or "").strip()
    if password and stored_password and password.strip() != stored_password:
        return None

    return student