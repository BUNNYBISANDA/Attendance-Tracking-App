import sqlite3
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from typing import Generator

from .models import Student


class AttendanceDB:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    @contextmanager
    def _connect(self) -> Generator[sqlite3.Connection, None, None]:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS students (
                    student_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    batch TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS attendance (
                    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    student_id TEXT NOT NULL,
                    date TEXT NOT NULL,
                    time TEXT NOT NULL,
                    session TEXT NOT NULL,
                    status TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    FOREIGN KEY(student_id) REFERENCES students(student_id),
                    UNIQUE(student_id, date, session)
                )
                """
            )

    def add_student(self, student: Student) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO students(student_id, name, batch, created_at) VALUES (?, ?, ?, ?)",
                (student.student_id, student.name, student.batch, datetime.now().isoformat()),
            )

    def get_student(self, student_id: str) -> sqlite3.Row | None:
        with self._connect() as conn:
            return conn.execute("SELECT * FROM students WHERE student_id = ?", (student_id,)).fetchone()

    def list_students(self) -> list[sqlite3.Row]:
        with self._connect() as conn:
            return conn.execute("SELECT * FROM students ORDER BY student_id").fetchall()

    def mark_attendance(
        self,
        student_id: str,
        date_value: str,
        time_value: str,
        session: str,
        status: str,
        confidence: float,
    ) -> bool:
        try:
            with self._connect() as conn:
                conn.execute(
                    """
                    INSERT INTO attendance(student_id, date, time, session, status, confidence)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (student_id, date_value, time_value, session, status, confidence),
                )
            return True
        except sqlite3.IntegrityError:
            return False

    def fetch_attendance(self) -> list[sqlite3.Row]:
        with self._connect() as conn:
            return conn.execute(
                """
                SELECT a.*, s.name, s.batch
                FROM attendance a
                JOIN students s ON s.student_id = a.student_id
                ORDER BY date, time
                """
            ).fetchall()
