from __future__ import annotations

import pickle
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np

from .camera import iter_student_images
from .constants import MODELS_DIR
from .models import RecognitionResult

try:
    import face_recognition  # type: ignore

    FACE_RECOGNITION_AVAILABLE = True
except Exception:
    face_recognition = None
    FACE_RECOGNITION_AVAILABLE = False


class RecognitionEngine:
    def __init__(self, threshold: float) -> None:
        self.threshold = threshold
        self.lbph_model_path = MODELS_DIR / "lbph_model.yml"
        self.encoding_path = MODELS_DIR / "encodings.pkl"
        self.backend = "face_recognition" if FACE_RECOGNITION_AVAILABLE else "lbph"

    def train(self, student_ids: list[str]) -> str:
        MODELS_DIR.mkdir(parents=True, exist_ok=True)
        if self.backend == "face_recognition":
            known_encodings: list[np.ndarray] = []
            known_ids: list[str] = []
            for sid in student_ids:
                for image_path in iter_student_images(sid):
                    image = face_recognition.load_image_file(str(image_path))
                    encs = face_recognition.face_encodings(image)
                    if encs:
                        known_encodings.append(encs[0])
                        known_ids.append(sid)
            with open(self.encoding_path, "wb") as f:
                pickle.dump({"encodings": known_encodings, "student_ids": known_ids}, f)
            return f"Trained face_recognition backend with {len(known_ids)} encodings"

        labels: list[int] = []
        faces: list[np.ndarray] = []
        label_map: dict[int, str] = {}
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

        for idx, sid in enumerate(student_ids):
            label_map[idx] = sid
            for image_path in iter_student_images(sid):
                img = cv2.imread(str(image_path), cv2.IMREAD_GRAYSCALE)
                if img is None:
                    continue
                detected = face_cascade.detectMultiScale(img, 1.1, 4)
                if len(detected) == 0:
                    continue
                x, y, w, h = detected[0]
                faces.append(img[y : y + h, x : x + w])
                labels.append(idx)

        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.train(faces, np.array(labels))
        recognizer.save(str(self.lbph_model_path))
        with open(MODELS_DIR / "lbph_labels.pkl", "wb") as f:
            pickle.dump(label_map, f)
        return f"Trained LBPH backend with {len(labels)} samples"

    def _load_face_recognition_data(self) -> tuple[list[np.ndarray], list[str]]:
        if not self.encoding_path.exists():
            return [], []
        with open(self.encoding_path, "rb") as f:
            data = pickle.load(f)
        return data.get("encodings", []), data.get("student_ids", [])

    def detect_once(self, frame: np.ndarray) -> RecognitionResult | None:
        if self.backend == "face_recognition":
            known_encodings, known_ids = self._load_face_recognition_data()
            if not known_encodings:
                return None
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            locations = face_recognition.face_locations(rgb)
            encodings = face_recognition.face_encodings(rgb, locations)
            if not encodings:
                return None
            encoding = encodings[0]
            distances = face_recognition.face_distance(known_encodings, encoding)
            best_index = int(np.argmin(distances))
            confidence = 1.0 - float(distances[best_index])
            if confidence >= self.threshold:
                return RecognitionResult(student_id=known_ids[best_index], confidence=confidence)
            return None

        if not self.lbph_model_path.exists():
            return None
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        recognizer.read(str(self.lbph_model_path))
        with open(MODELS_DIR / "lbph_labels.pkl", "rb") as f:
            label_map = pickle.load(f)

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        detected = face_cascade.detectMultiScale(gray, 1.1, 4)
        if len(detected) == 0:
            return None

        x, y, w, h = detected[0]
        label, distance = recognizer.predict(gray[y : y + h, x : x + w])
        confidence = max(0.0, min(1.0, 1 - (distance / 100)))
        if confidence >= self.threshold:
            return RecognitionResult(student_id=label_map[label], confidence=confidence)
        return None


def get_session_name(now: datetime | None = None) -> str:
    now = now or datetime.now()
    hour = now.hour
    if 5 <= hour <= 11:
        return "Morning"
    if 12 <= hour <= 16:
        return "Afternoon"
    if 17 <= hour <= 23:
        return "Evening"
    return "Night"
