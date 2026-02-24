from __future__ import annotations

from datetime import datetime
from pathlib import Path

import cv2

from .constants import TRAINING_DIR


def check_camera(camera_index: int) -> bool:
    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        return False
    ret, _ = cap.read()
    cap.release()
    return bool(ret)


def capture_faces(student_id: str, camera_index: int, max_images: int = 20) -> int:
    output_dir = TRAINING_DIR / student_id
    output_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(camera_index)
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    count = 0
    while cap.isOpened() and count < max_images:
        ret, frame = cap.read()
        if not ret:
            break

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5)
        for (x, y, w, h) in faces:
            face_img = frame[y : y + h, x : x + w]
            filename = output_dir / f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.jpg"
            cv2.imwrite(str(filename), face_img)
            count += 1
            if count >= max_images:
                break

        cv2.imshow("Capture Faces - press q to stop", frame)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    return count


def iter_student_images(student_id: str) -> list[Path]:
    student_dir = TRAINING_DIR / student_id
    if not student_dir.exists():
        return []
    return [p for p in student_dir.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
