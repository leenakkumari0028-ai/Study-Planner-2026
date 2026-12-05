# BENNETT UNIVERSITY
**School of Computer Science Engineering and Technology**  
**Course:** Computational Thinking and Programming (`2026CSAE100`)  
**Academic Year:** 2026–27  

## PYTHON PROJECT REPORT (MILESTONE 2)
### Project Title: Study Planner with Exam Priority Scoring

| Team Role | Student Name | Enrollment Number | Batch / Section |
|---|---|---|---|
| Member 1 (Subject Data & OOP) | [Student Name 1] | [Enrollment No. 1] | [Batch / Section] |
| Member 2 (Priority Scoring & Decision Tree) | [Student Name 2] | [Enrollment No. 2] | [Batch / Section] |
| Member 3 (Subject Ranking & Comparison) | [Student Name 3] | [Enrollment No. 3] | [Batch / Section] |
| Member 4 (Study Schedule Allocation) | [Student Name 4] | [Enrollment No. 4] | [Batch / Section] |
| Member 5 (Progress Analytics & Web UI) | [Student Name 5] | [Enrollment No. 5] | [Batch / Section] |

---

## 1. Problem Statement
- **What is the problem?** During examination periods, students simultaneously manage multiple subjects with different exam dates, varying difficulty levels, and unequal preparation progress. Without a structured prioritization method, students often spend excessive time on easier or distant subjects while neglecting urgent, high-difficulty courses.
- **Who faces this problem?** University and school students preparing for multiple concurrent examinations under limited daily study hours.
- **Why is it useful to solve this problem?** Automating priority scoring and daily time allocation eliminates guesswork, reduces last-minute cramming, balances effort across subjects, and provides visual feedback on preparation readiness.

## 2. Project Objectives
1. Calculate an objective 0–100 priority score for each subject using exam urgency, difficulty level (1–5), and study progress gap.
2. Classify each subject into priority tiers (*Critical, High, Medium, Low, Completed*) using an explicit Decision Tree and rank them deterministically.
3. Generate a daily study schedule with time slots and breaks based on available study hours, plus a 5-day dynamic forecast.
4. Track target vs. actual study hours with persistent CSV file storage and input validation.
5. Deliver an interactive HTML/CSS/JS web dashboard backed by modular Python code, visual charts, and automated insights.

## 3. Main Features / Modules
| S. No. | Module / Feature | File | Description |
|---|---|---|---|
| 1 | Subject Data & OOP Store | `modules/subject_data.py` | Models `AcademicTask` and `Subject` with encapsulated validation and CSV persistence (`data/subjects.csv`). |
| 2 | Priority Scoring & Decision Tree | `modules/priority_scoring.py` | Computes days remaining via `datetime`, calculates 50/30/20 score, and assigns priority levels via nested conditionals. |
| 3 | Subject Ranking & Comparison | `modules/subject_ranking.py` | Ranks subjects with multi-key tie-breaking and benchmarks Weighted Ranking against EDF, Hardest-First, and Insertion Sort. |
| 4 | Study Schedule Generator | `modules/study_scheduler.py` | Allocates available hours proportionally in 0.25h increments, builds daily time slots with breaks, and forecasts 5 days. |
| 5 | Progress Tracking & Web UI | `modules/progress_tracker.py`, `app.py`, `frontend/` | Tracks planned vs. actual hours, generates EL-7 insights & Matplotlib charts, and serves an interactive web app. |

## 4. Algorithm / Flowchart / Program Design
```text
Start
1. Load subject records (name, exam_date, difficulty, hours_studied, target_hours) from data/subjects.csv.
2. Read available_daily_hours and start_time from the user.
3. For each subject:
   a. days_remaining = exam_date - today_date
   b. Compute urgency_points (0-50), difficulty_points (difficulty * 6), progress_gap_points (0-20)
   c. total_score = min(100, urgency_points + difficulty_points + progress_gap_points)
   d. Classify Critical / High / Medium / Low / Completed via Decision Tree
4. Rank active subjects by (-total_score, days_remaining, -difficulty, hours_studied).
5. Allocate available_daily_hours proportionally (rounded to 0.25h) and build time slots with 15-min breaks.
6. Compute progress summary, insights, and render Web Dashboard + Matplotlib charts.
Stop
```

## 5. Python Concepts Used
| Python Concept | Where / How It Is Used |
|---|---|
| Variables and Data Types | Strings (names, ISO dates), ints (difficulty, days), floats (hours, scores), booleans. |
| Conditional Statements | Urgency piecewise thresholds and nested Decision Tree in `priority_scoring.py`. |
| Loops | `for` loops across subjects, CSV rows, and 5-day forecast; `while` loop in Insertion Sort. |
| Lists / Tuples / Sets / Dictionaries | Subject lists, tuple sort keys, sets for unique IDs, dicts for JSON responses and schedule blocks. |
| Functions & OOP | Modular functions across 5 files; `AcademicTask`, `Subject(AcademicTask)`, and `SubjectStore`. |
| File Handling | `csv.DictReader` / `csv.DictWriter` reading and saving `data/subjects.csv`. |
| Exception Handling | Custom `ValidationError` and `try/except` blocks for bad dates, invalid numbers, and JSON errors. |
| Libraries Used | `datetime`, `csv`, `json`, `http.server`, `matplotlib`, `unittest`. |

## 6. Computational Feature
- **Urgency (50 pts):** `<=3d: 50`, `4-7d: 38`, `8-14d: 25`, `>14d: 12`, `<0d: 0`.
- **Difficulty (30 pts):** `difficulty * 6`.
- **Progress Gap (20 pts):** `min(1.0, (target_hours - hours_studied) / target_hours) * 20`.
- **Proportional Allocation:** `(subject_score / total_active_score) * available_hours`, rounded to 0.25h increments with drift correction on Rank #1.

---

## 7. Experiential Learning Activity 3: Problem Decomposition Workshop
| Sub-Problem | Python Module | Isolated Python Functions / Classes |
|---|---|---|
| Validating & persisting subject data | `modules/subject_data.py` | `AcademicTask`, `Subject`, `SubjectStore.load_subjects()`, `add_subject()`, `update_hours_studied()` |
| Measuring urgency & priority score | `modules/priority_scoring.py` | `calculate_days_remaining()`, `compute_urgency_component()`, `score_subject()`, `classify_priority_decision_tree()` |
| Ordering subjects & breaking ties | `modules/subject_ranking.py` | `rank_subjects()`, `insertion_sort_subjects()`, `compare_ranking_strategies()` |
| Distributing daily study hours | `modules/study_scheduler.py` | `allocate_daily_hours()`, `generate_daily_schedule()`, `generate_weekly_plan()` |
| Analyzing readiness & visualizing | `modules/progress_tracker.py` | `build_progress_summary()`, `generate_data_insights()`, `export_matplotlib_chart()` |

## 8. Experiential Learning Activity 4: Card Sorting Activity & Algorithm Comparison
| Algorithm / Strategy | Ranking Order on Sample Data | Strength | Verdict |
|---|---|---|---|
| Weighted Multi-Factor (Chosen) | Math (97.33) > Physics (73.67) > DS (63.17) > Digital Logic (41.11) > Python (39.22) | Balances urgency, difficulty, and study gap | **Selected** (Timsort `O(n log n)`) |
| Earliest-Deadline-First (EDF) | Math > Physics > DS > Python > Digital Logic | Simple date-only sort | Rejected (ignores readiness & difficulty) |
| Hardest-Subject-First | Math > Physics > DS > Digital Logic > Python | Prioritizes tough topics | Rejected (ignores exam proximity) |

## 9. Experiential Learning Activity 5: Decision Tree Design
Nested `if/elif/else` branches in `classify_priority_decision_tree()`:
- `days < 0` -> **Completed**
- `0 <= days <= 3`: `difficulty >= 4 or completion < 75%` -> **Critical**, else **High**
- `4 <= days <= 7`: `difficulty >= 4 and completion < 50%` -> **Critical**; `score >= 60 or difficulty >= 3` -> **High**; else **Medium**
- `8 <= days <= 14`: `difficulty >= 4 and completion < 40%` -> **High**, else **Medium**
- `days > 14`: `difficulty == 5 and completion < 25%` -> **Medium**, else **Low**

## 10. Experiential Learning Activity 6: Object Modeling with Paper Cards
- **`AcademicTask` (Base Class):** Encapsulates `_name`, `_exam_date`, `_difficulty`, `_hours_studied` with `@property` validation setters; provides `get_exam_date_obj()` and `summary_label()`.
- **`Subject(AcademicTask)` (Subclass):** Inherits base attributes via `super().__init__()` and adds `subject_id`, `_target_hours`, `planned_hours`, `priority_score`, `priority_level`, `decision_reason`, `remaining_target_hours()`, `to_dict()`, `from_dict()`.
- **`SubjectStore`:** Collaborates with `Subject` to persist CSV records.

## 11. Experiential Learning Activity 7: Data Interpretation Challenge
| Rank | Subject | Days Left | Difficulty | Studied / Target | Completion % | Priority Score | Level | Today Planned |
|---|---|---|---|---|---|---|---|---|
| #1 | Mathematics | 3 | 5/5 | 2.0 / 15.0 h | 13.3% | 97.33 | Critical | 1.75 h |
| #2 | Physics | 6 | 4/5 | 5.0 / 12.0 h | 41.7% | 73.67 | Critical | 1.50 h |
| #3 | Data Structures | 8 | 4/5 | 3.5 / 12.0 h | 29.2% | 63.17 | High | 1.25 h |
| #4 | Digital Logic | 17 | 3/5 | 4.0 / 9.0 h | 44.4% | 41.11 | Low | 0.75 h |
| #5 | Python Programming | 13 | 2/5 | 8.0 / 9.0 h | 88.9% | 39.22 | Medium | 0.75 h |

**Key Insights:**
1. Mathematics and Physics receive 54.2% (3.25h / 6.0h) of today's study budget due to imminent exams and high difficulty.
2. Mathematics (13.3%), Data Structures (29.2%), and Physics (41.7%) trigger high-difficulty progress gap alerts.
3. Python Programming (88.9% ready, difficulty 2/5) is safely deprioritized below Digital Logic (44.4% ready).
4. Overall semester readiness is 39.5% (22.5h / 57.0h).

---

## 12. Important Outputs / Screenshots
See embedded screenshots in `docs/Milestone2_Project_Report.pdf` (`docs/images/screenshot_planner.png`, `docs/images/screenshot_progress.png`, `docs/images/screenshot_logic.png`, and `docs/images/progress_chart.png`).

## 13. Testing
Executed `python -m unittest discover -s tests -v` (6/6 tests passed in 0.007s):
1. **Normal:** Urgent hard subject outranks distant easy subject — **Pass**
2. **Boundary:** Exam today (`0` days left) and `0.0` available hours — **Pass**
3. **Boundary:** Past exam assigned `Completed` and `0.0` score — **Pass**
4. **Invalid Input:** Bad date format, difficulty `6`, negative hours raise `ValidationError` — **Pass**
5. **Normal:** Daily schedule sums to exact `6.0` hours starting at `09:00` — **Pass**
6. **Integration:** `Subject` inherits `AcademicTask`, persists CSV updates, matches Insertion Sort — **Pass**

## 14. Team Member Contributions
- **Member 1:** `modules/subject_data.py` & EL Activity 6 (OOP models, validation, CSV persistence)
- **Member 2:** `modules/priority_scoring.py` & EL Activity 5 (Urgency, scoring formula, Decision Tree)
- **Member 3:** `modules/subject_ranking.py` & EL Activity 4 (Multi-key ranking, Insertion Sort vs Timsort, EDF comparison)
- **Member 4:** `modules/study_scheduler.py` & EL Activity 3 (Proportional scheduler, time slots, 5-day forecast)
- **Member 5:** `modules/progress_tracker.py`, `app.py`, `frontend/`, `tests/` & EL Activity 7 (Progress summary, Matplotlib chart, web dashboard)

## 15. Challenges Faced and Learning
- Fixed 15-minute rounding drift in proportional hour allocation by adjusting drift on the top-ranked active subject.
- Learned modular Python architecture, OOP inheritance/encapsulation, unit testing, and connecting a Python backend to an HTML/CSS/JS frontend.

## 16. Conclusion and Future Improvements
The project fulfills all Milestone 1 & 2 goals with a working web app, clean 5-person modular architecture, automated tests, and integrated EL Activities 3–7. Future enhancements include browser notifications and topic-level syllabus checklists.

## 17. References / Acknowledgements
1. Python 3 Standard Library Documentation (`datetime`, `csv`, `http.server`, `unittest`)
2. Matplotlib Documentation
3. Bennett University 2026CSAE100 Course & EL Activity Guidelines

**Declaration:** We confirm that we understand the submitted project and have acknowledged the external resources used during development.
