from face_attendance.db import AttendanceDB
from face_attendance.models import Student


def test_student_and_attendance_insert(tmp_path):
    db = AttendanceDB(str(tmp_path / "test.db"))
    db.add_student(Student(student_id="S1", name="Alice", batch="A"))

    student = db.get_student("S1")
    assert student is not None
    assert student["name"] == "Alice"

    first = db.mark_attendance("S1", "2026-01-01", "08:00:00", "Morning", "Present", 0.9)
    second = db.mark_attendance("S1", "2026-01-01", "08:05:00", "Morning", "Present", 0.85)

    assert first is True
    assert second is False
