"""
Automated Test Suite for Study Planner with Exam Priority Scoring
Covers Normal, Boundary, and Invalid Input Test Cases for Milestone 2 Report.
"""

from datetime import date
from pathlib import Path
import tempfile
import unittest

from modules.priority_scoring import calculate_days_remaining, score_all_subjects, score_subject
from modules.progress_tracker import build_progress_summary
from modules.study_scheduler import allocate_daily_hours, generate_daily_schedule
from modules.subject_data import AcademicTask, Subject, SubjectStore, ValidationError
from modules.subject_ranking import compare_ranking_strategies, insertion_sort_subjects, rank_subjects


class TestStudyPlanner(unittest.TestCase):
    def setUp(self) -> None:
        self.ref_date = date(2026, 11, 27)

    def test_01_normal_priority_scoring_and_ranking(self) -> None:
        """Normal Case: Urgent hard subject outranks distant easy subject."""
        math = Subject("math", "Mathematics", "2026-11-30", difficulty=5, hours_studied=2.0, target_hours=15.0)
        python = Subject("py", "Python", "2026-12-10", difficulty=2, hours_studied=8.0, target_hours=9.0)
        score_all_subjects([python, math], reference_date=self.ref_date)
        ranked = rank_subjects([python, math])

        self.assertEqual(ranked[0].name, "Mathematics")
        self.assertEqual(ranked[0].priority_level, "Critical")
        self.assertGreater(ranked[0].priority_score, ranked[1].priority_score)

    def test_02_boundary_exam_today_and_zero_hours(self) -> None:
        """Boundary Case: Exam today (0 days left) and 0 available study hours."""
        exam_today = Subject("os", "Operating Systems", "2026-11-27", difficulty=4, hours_studied=4.0, target_hours=12.0)
        score_subject(exam_today, reference_date=self.ref_date)

        self.assertEqual(exam_today.days_remaining, 0)
        self.assertEqual(exam_today.priority_level, "Critical")
        alloc = allocate_daily_hours([exam_today], available_hours=0.0)
        self.assertEqual(alloc["os"], 0.0)

    def test_03_boundary_past_exam_completed(self) -> None:
        """Boundary Case: Past exam receives 0 score and Completed status."""
        past = Subject("eng", "English", "2026-11-20", difficulty=3, hours_studied=6.0, target_hours=9.0)
        score_subject(past, reference_date=self.ref_date)
        self.assertEqual(past.priority_level, "Completed")
        self.assertEqual(past.priority_score, 0.0)

    def test_04_invalid_inputs_raise_validation_error(self) -> None:
        """Invalid Input Case: Bad date format, difficulty > 5, and negative hours."""
        with self.assertRaises(ValidationError):
            Subject("bad1", "Maths", "30-11-2026", difficulty=3)
        with self.assertRaises(ValidationError):
            Subject("bad2", "Maths", "2026-11-30", difficulty=6)
        with self.assertRaises(ValidationError):
            Subject("bad3", "Maths", "2026-11-30", difficulty=3, hours_studied=-2.0)

    def test_05_schedule_allocation_matches_total_hours(self) -> None:
        """Normal Case: Daily schedule allocates exact available hours across ranked subjects."""
        s1 = Subject("math", "Mathematics", "2026-11-30", difficulty=5, hours_studied=2.0, target_hours=15.0)
        s2 = Subject("phy", "Physics", "2026-12-03", difficulty=4, hours_studied=5.0, target_hours=12.0)
        score_all_subjects([s1, s2], reference_date=self.ref_date)
        ranked = rank_subjects([s1, s2])
        blocks = generate_daily_schedule(ranked, available_hours=6.0, start_time="09:00")

        total_allocated = sum(b["allocated_hours"] for b in blocks)
        self.assertAlmostEqual(total_allocated, 6.0, places=2)
        self.assertEqual(blocks[0]["start_time"], "09:00")

    def test_06_oop_inheritance_csv_persistence_and_progress(self) -> None:
        """Integration Case: Subject inherits AcademicTask, persists to CSV, and summarizes progress."""
        self.assertTrue(issubclass(Subject, AcademicTask))
        with tempfile.TemporaryDirectory() as tmpdir:
            csv_file = Path(tmpdir) / "subjects.csv"
            store = SubjectStore(csv_file)
            added = store.add_subject({
                "name": "Data Structures",
                "exam_date": "2026-12-05",
                "difficulty": 4,
                "hours_studied": 3.0,
                "target_hours": 12.0,
            })
            store.update_hours_studied(added.subject_id, 2.0)
            loaded = store.load_subjects()
            self.assertEqual(len(loaded), 1)
            self.assertEqual(loaded[0].hours_studied, 5.0)

            score_all_subjects(loaded, reference_date=self.ref_date)
            summary = build_progress_summary(loaded)
            self.assertEqual(summary["total_subjects"], 1)
            self.assertEqual(summary["total_studied_hours"], 5.0)

            # Verify Activity 4 educational insertion sort matches rank_subjects on scores
            ranked = rank_subjects(loaded)
            ins_sorted = insertion_sort_subjects(loaded)
            self.assertEqual([s.name for s in ranked], [s.name for s in ins_sorted])
            comp = compare_ranking_strategies(loaded)
            self.assertEqual(len(comp["strategies"]), 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
