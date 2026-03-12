import json
import sqlite3
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parents[2]
DB_PATH = BASE_DIR / "data" / "college_support.db"
SEED_KB_PATH = BASE_DIR / "data" / "college_data.json"


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS knowledge_base (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                answer TEXT NOT NULL,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_number TEXT UNIQUE NOT NULL,
                student_name TEXT NOT NULL,
                department TEXT NOT NULL,
                semester INTEGER NOT NULL,
                gpa REAL NOT NULL,
                attendance REAL NOT NULL,
                courses TEXT NOT NULL,
                password TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS query_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_query TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                similarity_score REAL,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                user_roll_number TEXT
            )
            """
        )

    seed_knowledge_base()
    seed_students()


def seed_knowledge_base() -> None:
    with get_connection() as conn:
        current = conn.execute("SELECT COUNT(*) AS count FROM knowledge_base").fetchone()["count"]
        if current > 0:
            return

        with SEED_KB_PATH.open("r", encoding="utf-8") as file:
            entries = json.load(file)

        conn.executemany(
            "INSERT INTO knowledge_base (question, answer) VALUES (?, ?)",
            [(item["question"], item["answer"]) for item in entries],
        )


def seed_students() -> None:
    sample_students = [
        ("23BCA101", "Aarav Kumar", "BCA", 3, 8.4, 91.2, "Python, DBMS, Data Structures", "1234"),
        ("23BSC205", "Nivetha S", "B.Sc Computer Science", 5, 8.9, 94.0, "AI, Operating Systems, Networking", "2050"),
        ("22BCOM110", "Kavin Raj", "B.Com", 6, 8.1, 88.5, "Accounting, Taxation, Business Law", "1110"),
    ]

    with get_connection() as conn:
        current = conn.execute("SELECT COUNT(*) AS count FROM students").fetchone()["count"]
        if current > 0:
            return

        conn.executemany(
            """
            INSERT INTO students
                (roll_number, student_name, department, semester, gpa, attendance, courses, password)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            sample_students,
        )


def fetch_knowledge_base() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT id, question, answer FROM knowledge_base ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]


def add_kb_entry(question: str, answer: str) -> None:
    with get_connection() as conn:
        conn.execute("INSERT INTO knowledge_base (question, answer) VALUES (?, ?)", (question, answer))


def update_kb_entry(entry_id: int, question: str, answer: str) -> None:
    with get_connection() as conn:
        conn.execute(
            "UPDATE knowledge_base SET question = ?, answer = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (question, answer, entry_id),
        )


def delete_kb_entry(entry_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM knowledge_base WHERE id = ?", (entry_id,))


def fetch_students() -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()
    return [dict(row) for row in rows]


def add_student(student: dict[str, Any]) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO students (roll_number, student_name, department, semester, gpa, attendance, courses, password)
            VALUES (:roll_number, :student_name, :department, :semester, :gpa, :attendance, :courses, :password)
            """,
            student,
        )


def update_student(student_id: int, student: dict[str, Any]) -> None:
    student["id"] = student_id
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE students
            SET roll_number=:roll_number,
                student_name=:student_name,
                department=:department,
                semester=:semester,
                gpa=:gpa,
                attendance=:attendance,
                courses=:courses,
                password=:password
            WHERE id=:id
            """,
            student,
        )


def delete_student(student_id: int) -> None:
    with get_connection() as conn:
        conn.execute("DELETE FROM students WHERE id = ?", (student_id,))


def get_student_by_roll(roll_number: str) -> dict[str, Any] | None:
    with get_connection() as conn:
        row = conn.execute("SELECT * FROM students WHERE roll_number = ?", (roll_number,)).fetchone()
    return dict(row) if row else None


def add_query_log(user_query: str, bot_response: str, similarity_score: float | None, user_roll_number: str | None) -> None:
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO query_logs (user_query, bot_response, similarity_score, user_roll_number)
            VALUES (?, ?, ?, ?)
            """,
            (user_query, bot_response, similarity_score, user_roll_number),
        )


def fetch_query_logs(limit: int = 200) -> list[dict[str, Any]]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM query_logs ORDER BY timestamp DESC, id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]