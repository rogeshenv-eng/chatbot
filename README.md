# College Enquiry Support System (HICAS)

Flask + Sentence-BERT (`all-MiniLM-L6-v2`) based college chatbot with student login, personalized academic responses, admin CRUD panel, and query QoS logging.

## Localhost-only run

```bash
python app.py
```

Access: `http://127.0.0.1:5000`

> This project is designed for local execution on student laptops (no Docker/cloud deployment setup).

## Updated architecture

```text
AIchatbox/
├── app.py
├── backend/
│   ├── app_factory.py
│   ├── routes.py
│   └── services/
│       ├── auth_service.py
│       ├── chatbot_service.py
│       ├── database_service.py
│       └── embedding_service.py
├── data/
│   ├── college_data.json
│   └── college_support.db
├── models/
│   └── embedding_cache.pkl
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── student_dashboard.html
│   └── admin.html
└── static/
    ├── css/style.css
    └── js/
        ├── chat.js
        └── ui.js
```

## Key features

- Sentence-BERT semantic search with embedding cache.
- Student login via roll number (`/login`) and dashboard (`/student-dashboard`).
- Personalized chatbot replies: attendance, GPA, courses.
- HICAS knowledge base with admissions, fees, hostel, placements, etc.
- Admin panel (`/admin`) with:
  - Knowledge base CRUD
  - Student data CRUD
  - Query log viewer
  - Reload embeddings
- Query logging table (`query_logs`) for QoS monitoring.
- Modern UI (glassmorphism, GSAP reveal, canvas particle background, suggestion buttons).

## Database tables

- `knowledge_base(id, question, answer, updated_at)`
- `students(id, roll_number, student_name, department, semester, gpa, attendance, courses, password)`
- `query_logs(id, user_query, bot_response, similarity_score, timestamp, user_roll_number)`

## Install and run

```bash
pip install -r requirements.txt
python app.py
```

Access the app at: `http://127.0.0.1:5000`

## Windows install fix (NumPy build error)

If `pip install -r requirements.txt` fails while building NumPy (missing C/C++ compiler), use these steps:

```powershell
python -m pip install --upgrade pip setuptools wheel
python -m pip install --only-binary=:all: numpy
pip install -r requirements.txt
```

If you are using Python 3.13 and still get dependency issues, create the venv with Python 3.10/3.11 and reinstall:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```