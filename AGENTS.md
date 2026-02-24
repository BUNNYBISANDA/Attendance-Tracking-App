# AGENTS.md — Project guidance for Codex

You are building a Face Recognition Attendance System in Python with analytics.

Hard rules:
- Use Python 3.11+
- Use OpenCV + face_recognition (preferred) OR OpenCV LBPH if face_recognition is not available.
- Store data in SQLite (not CSV as the source of truth).
- Always provide a CLI app (menu) to run: register student, capture, train (if needed), mark attendance, export analytics.
- Attendance must not duplicate: one record per student per session.
- Secrets must never be hardcoded. Use .env and python-dotenv.

Quality rules:
- Create a clean repo structure under src/
- Add type hints where reasonable
- Add logging
- Add a minimal test suite for DB + analytics
- Add a README with setup/run/demo steps
- Provide an export CSV that Power BI can consume

Commands you should run:
- python -m venv .venv
- pip install -r requirements.txt
- python -m pytest
- python -m src.main

Codex uses these kinds of repo instructions to behave consistently.
