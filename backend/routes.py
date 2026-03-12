from flask import Blueprint, flash, jsonify, redirect, render_template, request, session, url_for

from backend.services import database_service
from backend.services.auth_service import authenticate_student

main_bp = Blueprint("main", __name__)


def register_services(chatbot_service, embedding_service):
    @main_bp.route("/")
    def index():
        student = None
        if session.get("roll_number"):
            student = database_service.get_student_by_roll(session["roll_number"])
        return render_template("index.html", student=student)

    @main_bp.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            roll_number = (request.form.get("roll_number") or "").strip()
            password = (request.form.get("password") or "").strip()

            if not roll_number:
                flash("Roll number is required.", "danger")
                return redirect(url_for("main.login"))

            student = authenticate_student(roll_number, password)
            if not student:
                flash("Invalid roll number/password. Try again.", "danger")
                return redirect(url_for("main.login"))

            session["roll_number"] = student["roll_number"]
            flash(f"Welcome {student['student_name']}!", "success")
            return redirect(url_for("main.student_dashboard"))

        return render_template("login.html")

    @main_bp.route("/logout")
    def logout():
        session.clear()
        flash("You have been logged out.", "info")
        return redirect(url_for("main.index"))

    @main_bp.route("/student-dashboard")
    def student_dashboard():
        roll_number = session.get("roll_number")
        if not roll_number:
            flash("Please login to continue.", "warning")
            return redirect(url_for("main.login"))

        student = database_service.get_student_by_roll(roll_number)
        if not student:
            session.clear()
            return redirect(url_for("main.login"))

        announcements = [
            "CIA-2 examination starts from next Monday.",
            "Library extended hours: 8 AM to 8 PM during exam week.",
            "Placement training batch registration closes this Friday.",
        ]
        return render_template("student_dashboard.html", student=student, announcements=announcements)

    @main_bp.route("/chat", methods=["POST"])
    def chat():
        payload = request.get_json(silent=True) or {}
        user_message = (payload.get("message") or "").strip()
        if not user_message:
            return jsonify({"reply": "Please enter a question so I can help you."}), 400

        student = None
        if session.get("roll_number"):
            student = database_service.get_student_by_roll(session["roll_number"])

        reply, similarity, matched_question = chatbot_service.answer(user_message, student)
        chatbot_service.log_interaction(user_message, reply, similarity, student)

        return jsonify(
            {
                "reply": reply,
                "similarity": round(similarity, 4) if similarity is not None else None,
                "matched_question": matched_question,
                "logged_in": bool(student),
            }
        )

    @main_bp.route("/admin", methods=["GET", "POST"])
    def admin_panel():
        action = request.form.get("action")
        try:
            if action == "add_kb":
                database_service.add_kb_entry(request.form["question"].strip(), request.form["answer"].strip())
                flash("Knowledge entry added.", "success")
            elif action == "update_kb":
                database_service.update_kb_entry(
                    int(request.form["id"]), request.form["question"].strip(), request.form["answer"].strip()
                )
                flash("Knowledge entry updated.", "success")
            elif action == "delete_kb":
                database_service.delete_kb_entry(int(request.form["id"]))
                flash("Knowledge entry deleted.", "info")
            elif action == "add_student":
                database_service.add_student(_student_payload(request.form))
                flash("Student added.", "success")
            elif action == "update_student":
                database_service.update_student(int(request.form["id"]), _student_payload(request.form))
                flash("Student updated.", "success")
            elif action == "delete_student":
                database_service.delete_student(int(request.form["id"]))
                flash("Student deleted.", "info")
            elif action == "reload_embeddings":
                embedding_service.load(database_service.fetch_knowledge_base())
                flash("Embeddings reloaded successfully.", "success")
        except Exception as exc:
            flash(f"Operation failed: {exc}", "danger")

        if request.method == "POST" and action in {
            "add_kb",
            "update_kb",
            "delete_kb",
            "reload_embeddings",
        }:
            embedding_service.load(database_service.fetch_knowledge_base())

        return render_template(
            "admin.html",
            kb_entries=database_service.fetch_knowledge_base(),
            students=database_service.fetch_students(),
            logs=database_service.fetch_query_logs(),
        )


def _student_payload(form):
    return {
        "roll_number": form["roll_number"].strip(),
        "student_name": form["student_name"].strip(),
        "department": form["department"].strip(),
        "semester": int(form["semester"]),
        "gpa": float(form["gpa"]),
        "attendance": float(form["attendance"]),
        "courses": form["courses"].strip(),
        "password": (form.get("password") or "").strip(),
    }