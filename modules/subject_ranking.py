"""
Module 3: Subject Ranking & Algorithmic Comparison
Assigned to: Team Member 3

Covers:
- Multi-key ranking of scored subjects from highest priority to lowest.
- Deterministic tie-breaking (Score DESC -> Days Remaining ASC -> Difficulty DESC -> Hours Studied ASC).
- EL Activity 4 (Card Sorting & Algorithm Comparison):
  Compares our Weighted Multi-Factor Ranking against Earliest-Deadline-First (EDF)
  and Hardest-Subject-First approaches, plus Insertion Sort vs Python Timsort.
"""

from __future__ import annotations

from typing import Dict, List

from modules.subject_data import Subject


def rank_subjects(subjects: List[Subject]) -> List[Subject]:
    """
    Rank subjects from highest priority to lowest priority using multi-key sorting.
    Tie-breakers when scores match:
      1. Earlier exam (fewer days_remaining)
      2. Higher difficulty
      3. Fewer hours studied so far
      4. Alphabetical subject name
    """
    active = [s for s in subjects if s.days_remaining >= 0]
    completed = [s for s in subjects if s.days_remaining < 0]

    ranked_active = sorted(
        active,
        key=lambda s: (
            -s.priority_score,
            s.days_remaining,
            -s.difficulty,
            s.hours_studied,
            s.name.lower(),
        ),
    )
    return ranked_active + completed


def insertion_sort_subjects(subjects: List[Subject]) -> List[Subject]:
    """
    Manual Insertion Sort implementation (educational comparison vs Python built-in Timsort).
    Demonstrates explicit loop and conditional swapping on priority_score.
    """
    items = list(subjects)
    for i in range(1, len(items)):
        current = items[i]
        j = i - 1
        while j >= 0 and (
            items[j].priority_score < current.priority_score
            or (
                items[j].priority_score == current.priority_score
                and items[j].days_remaining > current.days_remaining
            )
        ):
            items[j + 1] = items[j]
            j -= 1
        items[j + 1] = current
    return items


def compare_ranking_strategies(subjects: List[Subject]) -> Dict[str, object]:
    """
    EL Activity 4: Compare three prioritization strategies on the current subject list:
      1. Weighted Multi-Factor Ranking (Our Chosen Approach)
      2. Earliest-Deadline-First (EDF - ignores difficulty & study progress)
      3. Hardest-First (ignores exam urgency)
    """
    active = [s for s in subjects if s.days_remaining >= 0]

    weighted = rank_subjects(active)
    edf = sorted(active, key=lambda s: (s.days_remaining, -s.difficulty))
    hardest = sorted(active, key=lambda s: (-s.difficulty, s.days_remaining))

    return {
        "strategies": [
            {
                "name": "Weighted Multi-Factor (Chosen)",
                "order": [s.name for s in weighted],
                "top_subject": weighted[0].name if weighted else "None",
                "strength": "Balances exam urgency, difficulty, and existing study progress.",
                "limitation": "Requires choosing sensible weights (50 / 30 / 20).",
            },
            {
                "name": "Earliest-Deadline-First (EDF)",
                "order": [s.name for s in edf],
                "top_subject": edf[0].name if edf else "None",
                "strength": "Simple to compute; never misses the nearest exam.",
                "limitation": "May waste time on an easy, already-prepared exam while ignoring a tough exam 4 days later.",
            },
            {
                "name": "Hardest-Subject-First",
                "order": [s.name for s in hardest],
                "top_subject": hardest[0].name if hardest else "None",
                "strength": "Gives heavy focus to difficult topics.",
                "limitation": "Can neglect an urgent easier exam happening tomorrow.",
            },
        ],
        "sorting_comparison": {
            "chosen_sort": "Python Timsort (sorted() with multi-key tuple) — O(n log n)",
            "alternative_sort": "Insertion Sort (implemented in insertion_sort_subjects) — O(n^2)",
            "reason": "Timsort is stable, built into Python, handles multi-attribute tie-breaking cleanly, and scales better for large task lists.",
        },
    }
