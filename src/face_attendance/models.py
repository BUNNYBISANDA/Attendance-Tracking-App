from dataclasses import dataclass


@dataclass
class Student:
    student_id: str
    name: str
    batch: str


@dataclass
class RecognitionResult:
    student_id: str
    confidence: float
