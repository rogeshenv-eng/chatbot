from backend.services import database_service

SIMILARITY_THRESHOLD = 0.45
FALLBACK_RESPONSE = (
    "I couldn't find an exact answer. Please ask about HICAS admissions, courses, fees, "
    "hostel, placements, scholarships, transport, or contact details."
)
LOGIN_REQUIRED_RESPONSE = "Please login with your roll number to access academic information."


class ChatbotService:
    def __init__(self, embedding_service):
        self.embedding_service = embedding_service

    def _student_intent(self, message: str) -> str | None:
        text = message.lower()
        if any(term in text for term in ["attendance", "present percentage", "my attendance"]):
            return "attendance"
        if any(term in text for term in ["gpa", "cgpa", "grade", "my gpa"]):
            return "gpa"
        if any(term in text for term in ["course", "subjects", "my courses"]):
            return "courses"
        return None

    def answer(self, message: str, student: dict | None) -> tuple[str, float | None, str | None]:
        intent = self._student_intent(message)
        if intent:
            if not student:
                return LOGIN_REQUIRED_RESPONSE, None, None
            if intent == "attendance":
                return f"Your attendance is {student['attendance']}%.", 1.0, "student_attendance"
            if intent == "gpa":
                return f"Your semester GPA is {student['gpa']}.", 1.0, "student_gpa"
            if intent == "courses":
                return f"Your registered courses are: {student['courses']}.", 1.0, "student_courses"

        matched_question, reply, score = self.embedding_service.search(message)
        if score < SIMILARITY_THRESHOLD:
            return FALLBACK_RESPONSE, score, matched_question
        return reply, score, matched_question

    def log_interaction(self, query: str, response: str, similarity: float | None, student: dict | None) -> None:
        database_service.add_query_log(
            user_query=query,
            bot_response=response,
            similarity_score=similarity,
            user_roll_number=student.get("roll_number") if student else None,
        )