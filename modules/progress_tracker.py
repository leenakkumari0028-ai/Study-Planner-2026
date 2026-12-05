"""
Module 5: Progress Tracking, Data Interpretation & Visualization
Assigned to: Team Member 5

Covers:
- Comparing planned/target study hours with actual studied hours.
- Generating summary statistics, adherence status, and actionable insights.
- EL Activity 7 (Data Interpretation Challenge): Summary tables, data patterns,
  and Matplotlib chart generation (`static/progress_chart.png`).
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, List, Optional

from modules.subject_data import Subject


def build_progress_summary(subjects: List[Subject]) -> Dict[str, object]:
    """
    Compute subject-wise and overall progress metrics comparing
    target/planned hours against actual hours studied.
    """
    records: List[Dict[str, object]] = []
    total_target = 0.0
    total_studied = 0.0
    total_planned_today = 0.0

    for subj in subjects:
        completion_pct = round(
            min(100.0, (subj.hours_studied / subj.target_hours) * 100.0), 1
        ) if subj.target_hours > 0 else 100.0

        variance_hours = round(subj.hours_studied - subj.target_hours, 2)
        if subj.days_remaining < 0:
            status = "Exam Over"
        elif completion_pct >= 80.0:
            status = "On Track"
        elif completion_pct >= 45.0:
            status = "In Progress"
        else:
            status = "Needs Attention"

        total_target += subj.target_hours
        total_studied += subj.hours_studied
        total_planned_today += subj.planned_hours

        records.append({
            "subject_id": subj.subject_id,
            "name": subj.name,
            "exam_date": subj.exam_date,
            "days_remaining": subj.days_remaining,
            "difficulty": subj.difficulty,
            "priority_score": subj.priority_score,
            "priority_level": subj.priority_level,
            "hours_studied": subj.hours_studied,
            "target_hours": subj.target_hours,
            "planned_today": subj.planned_hours,
            "remaining_hours": subj.remaining_target_hours(),
            "completion_pct": completion_pct,
            "variance_hours": variance_hours,
            "status": status,
        })

    overall_completion = (
        round(min(100.0, (total_studied / total_target) * 100.0), 1)
        if total_target > 0
        else 0.0
    )

    insights = generate_data_insights(records, overall_completion)

    return {
        "total_subjects": len(subjects),
        "total_target_hours": round(total_target, 2),
        "total_studied_hours": round(total_studied, 2),
        "total_planned_today": round(total_planned_today, 2),
        "overall_completion_pct": overall_completion,
        "records": records,
        "insights": insights,
    }


def generate_data_insights(
    records: List[Dict[str, object]],
    overall_completion: float,
) -> List[str]:
    """
    EL Activity 7: Extract meaningful patterns and data-driven study insights
    from the computed summary table.
    """
    if not records:
        return ["Add at least one subject to generate study data insights."]

    insights: List[str] = []

    active = [r for r in records if int(r["days_remaining"]) >= 0]
    if active:
        top = max(active, key=lambda r: float(r["priority_score"]))
        insights.append(
            f"Highest immediate risk: {top['name']} (Priority Score {top['priority_score']}/100, "
            f"{top['days_remaining']} day(s) left, {top['completion_pct']}% prepared)."
        )

        under_prepared = [
            r for r in active if float(r["completion_pct"]) < 50.0 and int(r["difficulty"]) >= 4
        ]
        if under_prepared:
            names = ", ".join(str(r["name"]) for r in under_prepared)
            insights.append(
                f"High-difficulty gap alert: {names} have difficulty >= 4/5 and are below 50% target hours."
            )

        best_prep = max(active, key=lambda r: float(r["completion_pct"]))
        insights.append(
            f"Strongest preparation: {best_prep['name']} is at {best_prep['completion_pct']}% of its target goal."
        )

    insights.append(
        f"Overall semester readiness stands at {overall_completion}% across {len(records)} subject(s)."
    )
    return insights


def export_matplotlib_chart(subjects: List[Subject], output_path: Path) -> Optional[Path]:
    """
    Generate a clean 2-panel Matplotlib visualization for Milestone 2 Report & Activity 7:
    Panel 1: Priority Score per Subject (bar chart)
    Panel 2: Actual Studied vs Target Hours (grouped bar chart)
    Returns output_path if Matplotlib succeeds, else None.
    """
    try:
        import os
        import tempfile
        os.environ.setdefault("MPLCONFIGDIR", str(Path(tempfile.gettempdir()) / "mpl_cache"))
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return None

    if not subjects:
        return None

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    names = [s.name for s in subjects]
    scores = [s.priority_score for s in subjects]
    studied = [s.hours_studied for s in subjects]
    targets = [s.target_hours for s in subjects]

    color_map = {
        "Critical": "#dc2626",
        "High": "#ea580c",
        "Medium": "#2563eb",
        "Low": "#16a34a",
        "Completed": "#64748b",
    }
    bar_colors = [color_map.get(s.priority_level, "#2563eb") for s in subjects]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.5, 4.4), dpi=150)
    fig.patch.set_facecolor("#ffffff")

    # Left chart: Priority Score
    bars1 = ax1.barh(names[::-1], scores[::-1], color=bar_colors[::-1], height=0.55)
    ax1.set_xlim(0, 110)
    ax1.set_xlabel("Priority Score (0-100)", fontsize=10, fontweight="bold")
    ax1.set_title("Exam Priority Score by Subject", fontsize=11, fontweight="bold", pad=10)
    ax1.grid(axis="x", linestyle="--", alpha=0.35)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    for bar in bars1:
        w = bar.get_width()
        ax1.text(w + 1.8, bar.get_y() + bar.get_height() / 2, f"{w:.1f}", va="center", fontsize=8.5)

    # Right chart: Actual vs Target Hours
    x = list(range(len(names)))
    width = 0.36
    ax2.bar([i - width / 2 for i in x], targets, width=width, label="Target Hours", color="#94a3b8")
    ax2.bar([i + width / 2 for i in x], studied, width=width, label="Actual Studied", color="#4f46e5")
    ax2.set_xticks(x)
    ax2.set_xticklabels(names, rotation=20, ha="right", fontsize=8.5)
    ax2.set_ylabel("Hours", fontsize=10, fontweight="bold")
    ax2.set_title("Study Progress: Target vs Actual Hours", fontsize=11, fontweight="bold", pad=10)
    ax2.legend(frameon=False, fontsize=8.5)
    ax2.grid(axis="y", linestyle="--", alpha=0.35)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    plt.tight_layout()
    plt.savefig(output_path, bbox_inches="tight")
    plt.close(fig)
    return output_path
