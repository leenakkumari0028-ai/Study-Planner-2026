# Study Planner with Exam Priority Scoring

**Course:** Computational Thinking and Programming (`2026CSAE100`)  
**Institution:** Bennett University — School of Computer Science Engineering and Technology  
**Academic Year:** 2026–27

A modular Python + HTML/CSS/JS web application that helps students prioritize upcoming exams using a weighted multi-factor scoring formula (**Exam Urgency + Subject Difficulty + Study Progress Gap**), classifies urgency via an explicit **Decision Tree**, ranks subjects with deterministic tie-breaking, generates a **time-slotted daily & 5-day study schedule**, and tracks planned vs. actual study progress with visual analytics.

---

## Project Structure (Divided Across 5 Team Members)

```text
study_planner_project/
├── app.py                        # Python HTTP web server, JSON API & CLI runner (Member 5)
├── modules/
│   ├── __init__.py
│   ├── subject_data.py           # Member 1: OOP models (AcademicTask, Subject), validation & CSV persistence
│   ├── priority_scoring.py       # Member 2: datetime urgency, 0-100 priority formula & Decision Tree (EL-5)
│   ├── subject_ranking.py        # Member 3: multi-key ranking, Insertion Sort vs Timsort & EDF comparison (EL-4)
│   ├── study_scheduler.py        # Member 4: proportional daily hour allocation & 5-day forecast
│   └── progress_tracker.py       # Member 5: progress metrics, EL-7 insights & Matplotlib chart export
├── frontend/
│   ├── index.html                # Responsive 3-tab web dashboard
│   ├── styles.css                # Clean academic SaaS styling
│   └── app.js                    # Interactive forms, SVG charts & REST API calls
├── data/
│   └── subjects.csv              # Persistent CSV dataset
├── tests/
│   └── test_study_planner.py     # Unit & integration test suite (Normal, Boundary, Invalid cases)
└── docs/
    ├── Team_Code_And_Viva_Guide.pdf   # Simple 5-person code & viva explanation guide
    ├── Milestone2_Project_Report.pdf  # Complete Bennett University Milestone 2 report (with EL 3-7)
    ├── Milestone2_Project_Report.md   # Markdown version of the report
    └── images/                        # Real app screenshots & Matplotlib chart
```

---

## How to Run

### 1. Start the Web Application (Recommended)
```bash
python app.py
```
Then open **http://127.0.0.1:8000** in any web browser.  
*(Uses Python's built-in standard library `http.server`, `csv`, `json`, and `datetime` — zero extra setup required to launch the website.)*

### 2. Run Terminal Summary + Export Matplotlib Chart
```bash
python app.py --cli --hours 6.0
```

### 3. Run Automated Tests
```bash
python -m unittest discover -s tests -v
```

---

## Integrated Experiential Learning Activities (EL 3–7)
- **Activity 3 (Problem Decomposition):** 5 isolated modules with single-responsibility Python functions.
- **Activity 4 (Card Sorting & Algorithm Comparison):** Live comparison of Weighted Multi-Factor Ranking vs. Earliest-Deadline-First (EDF) vs. Hardest-First (`modules/subject_ranking.py`).
- **Activity 5 (Decision Tree Design):** Nested `if/elif/else` priority classification (`Critical`, `High`, `Medium`, `Low`, `Completed`) with reasoning (`modules/priority_scoring.py`).
- **Activity 6 (Object Modeling):** Encapsulation (`_attr` + `@property` validation) and Inheritance (`Subject(AcademicTask)`) (`modules/subject_data.py`).
- **Activity 7 (Data Interpretation):** Summary metrics, automated risk insights, SVG charts, and Matplotlib PNG export (`modules/progress_tracker.py`).
