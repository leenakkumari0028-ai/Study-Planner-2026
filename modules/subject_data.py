"""
Module 1: Subject Data Management, OOP Modeling & File Handling
Assigned to: Team Member 1

Covers:
- EL Activity 6 (Object Modeling): Base class `AcademicTask`, inherited class `Subject`,
  and encapsulation via protected attributes + @property validation.
- File Handling: Reading and writing subject records to CSV (`data/subjects.csv`).
- Exception Handling: Validating dates, difficulty (1-5), and non-negative hours.
"""

from __future__ import annotations

import csv
from datetime import date, datetime
from pathlib import Path
from typing import Dict, List, Optional


class ValidationError(ValueError):
    """Custom exception raised when subject input data is invalid."""


class AcademicTask:
    """Base domain entity representing any studyable academic task (Encapsulation)."""

    def __init__(
        self,
        name: str,
        exam_date: str,
        difficulty: int,
        hours_studied: float = 0.0,
    ) -> None:
        self._name = ""
        self._exam_date = ""
        self._difficulty = 1
        self._hours_studied = 0.0

        self.name = name
        self.exam_date = exam_date
        self.difficulty = difficulty
        self.hours_studied = hours_studied

    @property
    def name(self) -> str:
        return self._name

    @name.setter
    def name(self, value: str) -> None:
        cleaned = str(value).strip()
        if not cleaned:
            raise ValidationError("Subject name cannot be empty.")
        self._name = cleaned

    @property
    def exam_date(self) -> str:
        return self._exam_date

    @exam_date.setter
    def exam_date(self, value: str) -> None:
        cleaned = str(value).strip()
        try:
            datetime.strptime(cleaned, "%Y-%m-%d")
        except ValueError as exc:
            raise ValidationError(
                f"Invalid exam date '{value}'. Expected YYYY-MM-DD format."
            ) from exc
        self._exam_date = cleaned

    @property
    def difficulty(self) -> int:
        return self._difficulty

    @difficulty.setter
    def difficulty(self, value: int) -> None:
        try:
            diff = int(value)
        except (TypeError, ValueError) as exc:
            raise ValidationError("Difficulty must be an integer between 1 and 5.") from exc
        if diff < 1 or diff > 5:
            raise ValidationError("Difficulty must be between 1 and 5.")
        self._difficulty = diff

    @property
    def hours_studied(self) -> float:
        return self._hours_studied

    @hours_studied.setter
    def hours_studied(self, value: float) -> None:
        try:
            hrs = float(value)
        except (TypeError, ValueError) as exc:
            raise ValidationError("Hours studied must be a valid number.") from exc
        if hrs < 0:
            raise ValidationError("Hours studied cannot be negative.")
        self._hours_studied = round(hrs, 2)

    def get_exam_date_obj(self) -> date:
        """Return exam_date as a Python datetime.date object."""
        return datetime.strptime(self._exam_date, "%Y-%m-%d").date()

    def summary_label(self) -> str:
        """Polymorphic summary string for the task."""
        return f"{self._name} (Exam: {self._exam_date}, Difficulty: {self._difficulty}/5)"


class Subject(AcademicTask):
    """
    Inherited domain entity representing an exam subject in the Study Planner.
    Extends AcademicTask with target hours, planned hours, priority score, and level.
    """

    def __init__(
        self,
        subject_id: str,
        name: str,
        exam_date: str,
        difficulty: int,
        hours_studied: float = 0.0,
        target_hours: Optional[float] = None,
        planned_hours: float = 0.0,
    ) -> None:
        super().__init__(name=name, exam_date=exam_date, difficulty=difficulty, hours_studied=hours_studied)
        self.subject_id = str(subject_id).strip() or name.lower().replace(" ", "_")

        if target_hours is None:
            # Default recommended total prep hours scales with difficulty (e.g., diff 5 -> 15 hrs)
            self._target_hours = float(self.difficulty * 3)
        else:
            try:
                tgt = float(target_hours)
            except (TypeError, ValueError) as exc:
                raise ValidationError("Target hours must be a number.") from exc
            if tgt <= 0:
                raise ValidationError("Target hours must be greater than 0.")
            self._target_hours = round(tgt, 2)

        self.planned_hours = max(0.0, round(float(planned_hours), 2))

        # Computed fields populated by priority_scoring.py
        self.days_remaining: int = 0
        self.urgency_level: str = "Low"
        self.priority_score: float = 0.0
        self.priority_level: str = "Low"
        self.decision_reason: str = ""
        self.score_breakdown: Dict[str, float] = {}

    @property
    def target_hours(self) -> float:
        return self._target_hours

    @target_hours.setter
    def target_hours(self, value: float) -> None:
        try:
            tgt = float(value)
        except (TypeError, ValueError) as exc:
            raise ValidationError("Target hours must be a valid number.") from exc
        if tgt <= 0:
            raise ValidationError("Target hours must be greater than 0.")
        self._target_hours = round(tgt, 2)

    def remaining_target_hours(self) -> float:
        """Return hours still needed to reach target preparation."""
        return round(max(0.0, self._target_hours - self._hours_studied), 2)

    def summary_label(self) -> str:
        """Override base summary_label with priority context."""
        return f"{self._name} [{self.priority_level} | Score: {self.priority_score}]"

    def to_dict(self) -> Dict[str, object]:
        """Serialize subject into a JSON/CSV-friendly dictionary."""
        return {
            "subject_id": self.subject_id,
            "name": self.name,
            "exam_date": self.exam_date,
            "difficulty": self.difficulty,
            "hours_studied": self.hours_studied,
            "target_hours": self.target_hours,
            "planned_hours": self.planned_hours,
            "days_remaining": self.days_remaining,
            "urgency_level": self.urgency_level,
            "priority_score": self.priority_score,
            "priority_level": self.priority_level,
            "decision_reason": self.decision_reason,
            "score_breakdown": self.score_breakdown,
        }

    @classmethod
    def from_dict(cls, data: Dict[str, object]) -> "Subject":
        """Create a Subject instance from dictionary input with validation."""
        return cls(
            subject_id=str(data.get("subject_id", "")).strip(),
            name=str(data.get("name", "")),
            exam_date=str(data.get("exam_date", "")),
            difficulty=int(data.get("difficulty", 1)),
            hours_studied=float(data.get("hours_studied", 0.0)),
            target_hours=(
                float(data["target_hours"])
                if data.get("target_hours") not in (None, "")
                else None
            ),
            planned_hours=float(data.get("planned_hours", 0.0)),
        )


CSV_HEADERS = [
    "subject_id",
    "name",
    "exam_date",
    "difficulty",
    "hours_studied",
    "target_hours",
    "planned_hours",
]


class SubjectStore:
    """Handles persistent storage of Subject records in a CSV file."""

    def __init__(self, csv_path: Path) -> None:
        self.csv_path = Path(csv_path)
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)

    def load_subjects(self) -> List[Subject]:
        """Read all valid subjects from CSV. Returns empty list if file does not exist."""
        if not self.csv_path.exists():
            return []

        subjects: List[Subject] = []
        with self.csv_path.open("r", newline="", encoding="utf-8") as file:
            reader = csv.DictReader(file)
            for row in reader:
                if not row.get("name"):
                    continue
                try:
                    subjects.append(Subject.from_dict(row))
                except (ValidationError, ValueError):
                    # Skip corrupted rows safely without crashing the app
                    continue
        return subjects

    def save_subjects(self, subjects: List[Subject]) -> None:
        """Write all Subject records to CSV."""
        with self.csv_path.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=CSV_HEADERS)
            writer.writeheader()
            for subj in subjects:
                writer.writerow({
                    "subject_id": subj.subject_id,
                    "name": subj.name,
                    "exam_date": subj.exam_date,
                    "difficulty": subj.difficulty,
                    "hours_studied": subj.hours_studied,
                    "target_hours": subj.target_hours,
                    "planned_hours": subj.planned_hours,
                })

    def add_subject(self, data: Dict[str, object]) -> Subject:
        """Validate, create, and append a new Subject to storage."""
        subjects = self.load_subjects()
        raw_name = str(data.get("name", "")).strip()
        base_id = "".join(ch.lower() if ch.isalnum() else "_" for ch in raw_name).strip("_") or "subject"
        existing_ids = {s.subject_id for s in subjects}
        unique_id = base_id
        counter = 2
        while unique_id in existing_ids:
            unique_id = f"{base_id}_{counter}"
            counter += 1

        payload = dict(data)
        payload["subject_id"] = unique_id
        subject = Subject.from_dict(payload)
        subjects.append(subject)
        self.save_subjects(subjects)
        return subject

    def delete_subject(self, subject_id: str) -> bool:
        """Delete a subject by its ID. Returns True if removed."""
        subjects = self.load_subjects()
        filtered = [s for s in subjects if s.subject_id != subject_id]
        if len(filtered) == len(subjects):
            return False
        self.save_subjects(filtered)
        return True

    def update_hours_studied(self, subject_id: str, additional_hours: float) -> Subject:
        """Add logged study hours to an existing subject and save."""
        try:
            delta = float(additional_hours)
        except (TypeError, ValueError) as exc:
            raise ValidationError("Logged hours must be a valid number.") from exc
        if delta < 0:
            raise ValidationError("Logged study hours cannot be negative.")

        subjects = self.load_subjects()
        for subj in subjects:
            if subj.subject_id == subject_id:
                subj.hours_studied = subj.hours_studied + delta
                self.save_subjects(subjects)
                return subj
        raise ValidationError(f"Subject '{subject_id}' not found.")
