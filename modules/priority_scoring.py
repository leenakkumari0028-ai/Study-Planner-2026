"""
Module 2: Exam Urgency & Priority Scoring Engine
Assigned to: Team Member 2

Covers:
- Date calculation using Python's `datetime` library.
- Weighted Priority Scoring Formula (Urgency + Difficulty + Progress Gap = 0 to 100).
- EL Activity 5 (Decision Tree Design): Nested conditional logic classifying each
  subject into Critical / High / Medium / Low priority with clear justification.
"""

from __future__ import annotations

from datetime import date
from typing import Dict, List, Optional, Tuple

from modules.subject_data import Subject


def calculate_days_remaining(exam_date_str: str, reference_date: Optional[date] = None) -> int:
    """Return integer number of days from reference_date (default: today) to exam_date."""
    today = reference_date or date.today()
    exam_dt = date.fromisoformat(exam_date_str)
    return (exam_dt - today).days


def compute_urgency_component(days_remaining: int) -> Tuple[float, str]:
    """
    Map days remaining until the exam to an Urgency Score (max 50 pts) and label.
    Uses a piecewise threshold table so students can clearly explain the rule.
    """
    if days_remaining < 0:
        return 0.0, "Completed"
    if days_remaining <= 3:
        return 50.0, "Critical"
    if days_remaining <= 7:
        return 38.0, "High"
    if days_remaining <= 14:
        return 25.0, "Medium"
    return 12.0, "Low"


def classify_priority_decision_tree(
    days_remaining: int,
    difficulty: int,
    hours_studied: float,
    target_hours: float,
    score: float,
) -> Tuple[str, str]:
    """
    EL Activity 5: Explicit Decision Tree using nested if/elif/else control structures.
    Determines the final Priority Level and explains the exact decision path taken.
    """
    completion_ratio = (hours_studied / target_hours) if target_hours > 0 else 1.0

    # Branch 1: Exam date has already passed
    if days_remaining < 0:
        return "Completed", "Exam date has already passed; no active study priority."

    # Branch 2: Immediate exam window (0 to 3 days)
    if days_remaining <= 3:
        if difficulty >= 4 or completion_ratio < 0.75:
            return (
                "Critical",
                f"Exam in {days_remaining} day(s) with difficulty {difficulty}/5 and {int(completion_ratio * 100)}% prep.",
            )
        return (
            "High",
            f"Exam in {days_remaining} day(s), though syllabus progress is already {int(completion_ratio * 100)}%.",
        )

    # Branch 3: Short-term exam window (4 to 7 days)
    if days_remaining <= 7:
        if difficulty >= 4 and completion_ratio < 0.50:
            return (
                "Critical",
                f"Exam in {days_remaining} days, high difficulty ({difficulty}/5), and under 50% studied.",
            )
        if score >= 60 or difficulty >= 3:
            return (
                "High",
                f"Exam in {days_remaining} days with score {score}/100 requires focused sessions.",
            )
        return (
            "Medium",
            f"Exam in {days_remaining} days with manageable difficulty ({difficulty}/5).",
        )

    # Branch 4: Medium-term exam window (8 to 14 days)
    if days_remaining <= 14:
        if difficulty >= 4 and completion_ratio < 0.40:
            return (
                "High",
                f"Hard subject ({difficulty}/5) in {days_remaining} days with low initial progress.",
            )
        return (
            "Medium",
            f"Exam in {days_remaining} days; steady scheduled revision recommended.",
        )

    # Branch 5: Long-term exam window (> 14 days)
    if difficulty == 5 and completion_ratio < 0.25:
        return (
            "Medium",
            f"Exam is {days_remaining} days away, but 5/5 difficulty needs early momentum.",
        )
    return (
        "Low",
        f"Exam is {days_remaining} days away; maintain light baseline preparation.",
    )


def score_subject(subject: Subject, reference_date: Optional[date] = None) -> Subject:
    """
    Calculate Urgency, Difficulty, Progress Gap, Total Priority Score (0-100),
    and Priority Level for a single Subject object.
    """
    days_left = calculate_days_remaining(subject.exam_date, reference_date=reference_date)
    urgency_pts, urgency_label = compute_urgency_component(days_left)

    if days_left < 0:
        difficulty_pts = 0.0
        progress_gap_pts = 0.0
        total_score = 0.0
    else:
        # Difficulty contributes up to 30 points (difficulty 1..5 * 6)
        difficulty_pts = float(subject.difficulty * 6)

        # Progress Gap contributes up to 20 points based on remaining target prep
        remaining_ratio = max(
            0.0, (subject.target_hours - subject.hours_studied) / subject.target_hours
        )
        progress_gap_pts = round(min(1.0, remaining_ratio) * 20.0, 2)

        total_score = round(min(100.0, urgency_pts + difficulty_pts + progress_gap_pts), 2)

    priority_level, reason = classify_priority_decision_tree(
        days_remaining=days_left,
        difficulty=subject.difficulty,
        hours_studied=subject.hours_studied,
        target_hours=subject.target_hours,
        score=total_score,
    )

    subject.days_remaining = days_left
    subject.urgency_level = urgency_label
    subject.priority_score = total_score
    subject.priority_level = priority_level
    subject.decision_reason = reason
    subject.score_breakdown = {
        "urgency_points": urgency_pts,
        "difficulty_points": difficulty_pts,
        "progress_gap_points": progress_gap_pts,
        "total_score": total_score,
    }
    return subject


def score_all_subjects(
    subjects: List[Subject], reference_date: Optional[date] = None
) -> List[Subject]:
    """Score every subject in the provided list."""
    for subj in subjects:
        score_subject(subj, reference_date=reference_date)
    return subjects


def get_decision_tree_rules() -> List[Dict[str, str]]:
    """Return structured decision tree rules for documentation and UI display."""
    return [
        {
            "condition": "Days Remaining < 0",
            "sub_condition": "Exam already finished",
            "outcome": "Completed",
            "action": "0 hours allocated; archived in summary",
        },
        {
            "condition": "0 <= Days Remaining <= 3",
            "sub_condition": "Difficulty >= 4 OR Progress < 75%",
            "outcome": "Critical",
            "action": "Top slot allocation; highest priority weight",
        },
        {
            "condition": "0 <= Days Remaining <= 3",
            "sub_condition": "Difficulty <= 3 AND Progress >= 75%",
            "outcome": "High",
            "action": "Focused revision blocks to maintain readiness",
        },
        {
            "condition": "4 <= Days Remaining <= 7",
            "sub_condition": "Difficulty >= 4 AND Progress < 50%",
            "outcome": "Critical",
            "action": "Escalated to Critical to prevent last-minute cramming",
        },
        {
            "condition": "4 <= Days Remaining <= 7",
            "sub_condition": "Score >= 60 OR Difficulty >= 3",
            "outcome": "High",
            "action": "Substantial daily study block assigned",
        },
        {
            "condition": "8 <= Days Remaining <= 14",
            "sub_condition": "Difficulty >= 4 AND Progress < 40%",
            "outcome": "High",
            "action": "Early boost for difficult under-prepared subject",
        },
        {
            "condition": "8 <= Days Remaining <= 14",
            "sub_condition": "All other cases",
            "outcome": "Medium",
            "action": "Balanced regular study blocks",
        },
        {
            "condition": "Days Remaining > 14",
            "sub_condition": "Difficulty == 5 AND Progress < 25%",
            "outcome": "Medium",
            "action": "Early foundation building",
        },
        {
            "condition": "Days Remaining > 14",
            "sub_condition": "All other cases",
            "outcome": "Low",
            "action": "Light baseline review until exam nears",
        },
    ]
