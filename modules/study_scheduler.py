"""
Module 4: Study Schedule Allocation Engine
Assigned to: Team Member 4

Covers:
- Distributing a student's available daily study hours across ranked subjects
  proportionally to their Priority Scores.
- Generating concrete daily time-slot blocks (e.g., 09:00 - 11:00) with short breaks.
- Generating a multi-day forecast schedule (next 5 days) as urgency evolves.
"""

from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Dict, List, Optional

from modules.priority_scoring import score_all_subjects
from modules.subject_data import Subject
from modules.subject_ranking import rank_subjects


def _minutes_to_hhmm(total_minutes: int) -> str:
    hours = (total_minutes // 60) % 24
    minutes = total_minutes % 60
    return f"{hours:02d}:{minutes:02d}"


def allocate_daily_hours(
    ranked_subjects: List[Subject],
    available_hours: float,
) -> Dict[str, float]:
    """
    Distribute available_hours across active subjects proportional to priority_score.
    Rounds allocations to clean 0.25-hour (15-minute) increments while ensuring
    total allocated hours match available_hours as closely as possible.
    """
    if available_hours <= 0:
        return {s.subject_id: 0.0 for s in ranked_subjects}

    active = [s for s in ranked_subjects if s.days_remaining >= 0 and s.priority_score > 0]
    if not active:
        return {s.subject_id: 0.0 for s in ranked_subjects}

    total_score = sum(s.priority_score for s in active)
    allocations: Dict[str, float] = {s.subject_id: 0.0 for s in ranked_subjects}

    # Initial proportional allocation rounded to nearest 0.25 hr
    allocated_sum = 0.0
    for subj in active:
        raw_share = (subj.priority_score / total_score) * available_hours
        rounded_share = round(raw_share * 4) / 4.0
        # Ensure high-priority active subjects get at least 0.25 hr if available_hours allows
        if rounded_share == 0.0 and available_hours >= 0.5 and len(active) * 0.25 <= available_hours:
            rounded_share = 0.25
        allocations[subj.subject_id] = round(rounded_share, 2)
        allocated_sum += rounded_share

    # Adjust rounding drift on the highest-priority subject so total equals available_hours
    drift = round(available_hours - allocated_sum, 2)
    if active and abs(drift) >= 0.01:
        top_id = active[0].subject_id
        allocations[top_id] = round(max(0.0, allocations[top_id] + drift), 2)

    return allocations


def generate_daily_schedule(
    ranked_subjects: List[Subject],
    available_hours: float,
    start_time: str = "09:00",
    break_minutes: int = 15,
) -> List[Dict[str, object]]:
    """
    Generate a time-slotted study schedule for today from ranked subjects.
    Updates each Subject's `planned_hours` attribute in place.
    """
    if available_hours < 0:
        raise ValueError("Available study hours cannot be negative.")

    allocations = allocate_daily_hours(ranked_subjects, available_hours)

    try:
        start_dt = datetime.strptime(start_time.strip(), "%H:%M")
    except ValueError:
        start_dt = datetime.strptime("09:00", "%H:%M")

    current_minutes = start_dt.hour * 60 + start_dt.minute
    schedule_blocks: List[Dict[str, object]] = []

    for subj in ranked_subjects:
        hrs = allocations.get(subj.subject_id, 0.0)
        subj.planned_hours = hrs
        if hrs <= 0:
            continue

        duration_mins = int(round(hrs * 60))
        end_minutes = current_minutes + duration_mins

        schedule_blocks.append({
            "subject_id": subj.subject_id,
            "subject_name": subj.name,
            "priority_level": subj.priority_level,
            "priority_score": subj.priority_score,
            "allocated_hours": hrs,
            "duration_minutes": duration_mins,
            "start_time": _minutes_to_hhmm(current_minutes),
            "end_time": _minutes_to_hhmm(end_minutes),
            "focus_tip": _build_focus_tip(subj),
        })

        current_minutes = end_minutes + break_minutes

    return schedule_blocks


def _build_focus_tip(subj: Subject) -> str:
    """Return a concise study recommendation tailored to subject priority & difficulty."""
    if subj.priority_level == "Critical":
        return "High-intensity revision: solve past exam problems & review weak topics."
    if subj.priority_level == "High":
        return "Active recall & timed practice sets."
    if subj.difficulty >= 4:
        return "Concept deep-dive + worked examples."
    return "Steady reading and summary notes."


def generate_weekly_plan(
    subjects: List[Subject],
    available_daily_hours: float,
    days: int = 5,
    reference_date: Optional[date] = None,
) -> List[Dict[str, object]]:
    """
    Simulate the next N days of study scheduling as exams get closer each day.
    Useful for students and EL Activity 7 trend analysis.
    """
    base_date = reference_date or date.today()
    weekly_plan: List[Dict[str, object]] = []

    for offset in range(days):
        sim_date = base_date + timedelta(days=offset)
        # Clone subjects cleanly so simulation does not mutate live stored state
        clones = [
            Subject(
                subject_id=s.subject_id,
                name=s.name,
                exam_date=s.exam_date,
                difficulty=s.difficulty,
                hours_studied=s.hours_studied,
                target_hours=s.target_hours,
                planned_hours=s.planned_hours,
            )
            for s in subjects
        ]
        score_all_subjects(clones, reference_date=sim_date)
        ranked = rank_subjects(clones)
        allocs = allocate_daily_hours(ranked, available_daily_hours)

        day_entries = [
            {
                "subject_name": s.name,
                "priority_level": s.priority_level,
                "priority_score": s.priority_score,
                "hours": allocs.get(s.subject_id, 0.0),
            }
            for s in ranked
            if allocs.get(s.subject_id, 0.0) > 0
        ]
        weekly_plan.append({
            "date": sim_date.isoformat(),
            "day_label": sim_date.strftime("%a, %d %b"),
            "allocations": day_entries,
        })

    return weekly_plan
