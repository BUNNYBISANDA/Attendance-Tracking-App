from __future__ import annotations

from datetime import datetime

import cv2
from face_attendance.analytics import AnalyticsService
from face_attendance.camera import capture_faces, check_camera
from face_attendance.config import settings
from face_attendance.constants import EXPORTS_DIR
from face_attendance.db import AttendanceDB
from face_attendance.logger import setup_logger
from face_attendance.models import Student
from face_attendance.recognition import RecognitionEngine, get_session_name

logger = setup_logger()


def register_student(db: AttendanceDB) -> None:
    student_id = input("Student ID: ").strip()
    name = input("Name: ").strip()
    batch = input("Batch/Class: ").strip()
    if not student_id or not name or not batch:
        print("All fields are required")
        return
    db.add_student(Student(student_id=student_id, name=name, batch=batch))
    logger.info("Registered student %s", student_id)
    print("Student registered")


def train_model(db: AttendanceDB, engine: RecognitionEngine) -> None:
    students = db.list_students()
    if not students:
        print("No students registered")
        return
    message = engine.train([s["student_id"] for s in students])
    logger.info(message)
    print(message)


def take_attendance(db: AttendanceDB, engine: RecognitionEngine) -> None:
    cap = cv2.VideoCapture(settings.camera_index)
    if not cap.isOpened():
        print("Could not open camera")
        return

    print("Taking attendance... Press q to stop")
    while cap.isOpened():
        ret, frame = cap.read()
        if not ret:
            break

        result = engine.detect_once(frame)
        if result:
            now = datetime.now()
            session = get_session_name(now)
            marked = db.mark_attendance(
                student_id=result.student_id,
                date_value=now.date().isoformat(),
                time_value=now.time().strftime("%H:%M:%S"),
                session=session,
                status="Present",
                confidence=result.confidence,
            )
            if marked:
                logger.info("Attendance marked for %s", result.student_id)
                print(f"Marked: {result.student_id} ({session})")
            else:
                print(f"Already marked this session: {result.student_id}")

        cv2.imshow("Attendance - press q to stop", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()


def export_analytics(db: AttendanceDB) -> None:
    attendance_rows = db.fetch_attendance()
    student_rows = db.list_students()

    attendance_data = [dict(r) for r in attendance_rows]
    students_data = [dict(r) for r in student_rows]

    clean_path = EXPORTS_DIR / "attendance_clean.csv"
    summary_path = EXPORTS_DIR / "analytics_summary.csv"

    import csv

    fieldnames = sorted({k for row in attendance_data for k in row.keys()}) if attendance_data else ["student_id", "date", "time", "session", "status", "confidence"]
    with open(clean_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(attendance_data)

    analytics = AnalyticsService(attendance_rows=attendance_data, students_rows=students_data)
    analytics.export_summary(str(summary_path))

    logger.info("Exported analytics to %s and %s", clean_path, summary_path)
    print(f"Exported: {clean_path} and {summary_path}")


def main() -> None:
    db = AttendanceDB(settings.db_path)
    engine = RecognitionEngine(settings.confidence_threshold)

    options = {
        "1": "Check Camera",
        "2": "Register Student",
        "3": "Capture Faces",
        "4": "Train Model",
        "5": "Take Attendance",
        "6": "Analytics + Export",
        "7": "Quit",
    }

    while True:
        print("\n=== Face Attendance Menu ===")
        for key, label in options.items():
            print(f"[{key}] {label}")

        choice = input("Choose an option: ").strip()

        if choice == "1":
            ok = check_camera(settings.camera_index)
            print("Camera working" if ok else "Camera check failed")
        elif choice == "2":
            register_student(db)
        elif choice == "3":
            student_id = input("Student ID for capture: ").strip()
            if not db.get_student(student_id):
                print("Student not found")
                continue
            count = capture_faces(student_id, settings.camera_index)
            print(f"Captured {count} images")
        elif choice == "4":
            train_model(db, engine)
        elif choice == "5":
            take_attendance(db, engine)
        elif choice == "6":
            export_analytics(db)
        elif choice == "7":
            print("Goodbye")
            break
        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()
