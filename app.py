"""
Main Application Server & CLI Runner
Project: Study Planner with Exam Priority Scoring (2026CSAE100)

Integrates all 5 team modules:
- Member 1: modules.subject_data (OOP models, validation, CSV persistence)
- Member 2: modules.priority_scoring (datetime urgency, scoring formula, decision tree)
- Member 3: modules.subject_ranking (multi-key sorting & algorithm comparison)
- Member 4: modules.study_scheduler (proportional time allocation & timetable)
- Member 5: modules.progress_tracker + app.py + frontend (analytics, charts & web UI)
"""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Dict, List
from urllib.parse import parse_qs, urlparse

from modules.priority_scoring import get_decision_tree_rules, score_all_subjects
from modules.progress_tracker import build_progress_summary, export_matplotlib_chart
from modules.study_scheduler import generate_daily_schedule, generate_weekly_plan
from modules.subject_data import Subject, SubjectStore, ValidationError
from modules.subject_ranking import compare_ranking_strategies, rank_subjects

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "subjects.csv"
FRONTEND_DIR = BASE_DIR / "frontend"
CHART_FILE = BASE_DIR / "docs" / "images" / "progress_chart.png"

DEFAULT_SAMPLE_SUBJECTS: List[Dict[str, object]] = [
    {"name": "Mathematics", "exam_date": "2026-11-30", "difficulty": 5, "hours_studied": 2.0, "target_hours": 15.0},
    {"name": "Physics", "exam_date": "2026-12-03", "difficulty": 4, "hours_studied": 5.0, "target_hours": 12.0},
    {"name": "Data Structures", "exam_date": "2026-12-05", "difficulty": 4, "hours_studied": 3.5, "target_hours": 12.0},
    {"name": "Python Programming", "exam_date": "2026-12-10", "difficulty": 2, "hours_studied": 8.0, "target_hours": 9.0},
    {"name": "Digital Logic", "exam_date": "2026-12-14", "difficulty": 3, "hours_studied": 4.0, "target_hours": 9.0},
]


def compute_full_dashboard_state(
    store: SubjectStore,
    available_hours: float = 6.0,
    start_time: str = "09:00",
    generate_chart: bool = False,
) -> Dict[str, object]:
    """Run the complete 5-module pipeline and return a unified JSON payload."""
    subjects = store.load_subjects()
    score_all_subjects(subjects)
    ranked = rank_subjects(subjects)
    schedule = generate_daily_schedule(ranked, available_hours=available_hours, start_time=start_time)
    store.save_subjects(ranked)

    weekly_plan = generate_weekly_plan(ranked, available_daily_hours=available_hours, days=5)
    progress = build_progress_summary(ranked)
    comparison = compare_ranking_strategies(ranked)
    rules = get_decision_tree_rules()

    if generate_chart:
        export_matplotlib_chart(ranked, CHART_FILE)

    return {
        "available_hours": available_hours,
        "start_time": start_time,
        "subjects": [s.to_dict() for s in ranked],
        "schedule": schedule,
        "weekly_plan": weekly_plan,
        "progress": progress,
        "algorithm_comparison": comparison,
        "decision_rules": rules,
    }


class StudyPlannerHandler(BaseHTTPRequestHandler):
    """HTTP Request Handler serving the HTML/CSS/JS frontend and JSON REST API."""

    store = SubjectStore(DATA_FILE)

    def log_message(self, format: str, *args: object) -> None:
        # Clean concise server logs
        print(f"[HTTP] {self.address_string()} - {format % args}")

    def _send_json(self, payload: object, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _read_json_body(self) -> Dict[str, object]:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        raw = self.rfile.read(length).decode("utf-8")
        return json.loads(raw)

    def _serve_static(self, rel_path: str) -> None:
        safe_rel = rel_path.lstrip("/") or "index.html"
        target = (FRONTEND_DIR / safe_rel).resolve()
        if not str(target).startswith(str(FRONTEND_DIR.resolve())) or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        mime_type, _ = mimetypes.guess_type(str(target))
        content = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{mime_type or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/api/dashboard":
            params = parse_qs(parsed.query)
            try:
                hours = float(params.get("hours", ["6.0"])[0])
                if hours < 0 or hours > 24:
                    raise ValueError("Daily study hours must be between 0 and 24.")
            except ValueError as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
                return

            start_time = params.get("start", ["09:00"])[0]
            data = compute_full_dashboard_state(
                self.store, available_hours=hours, start_time=start_time
            )
            self._send_json(data)
            return

        if parsed.path in ("/", "/index.html"):
            self._serve_static("index.html")
            return

        if parsed.path == "/favicon.ico":
            self.send_response(HTTPStatus.NO_CONTENT)
            self.end_headers()
            return

        self._serve_static(parsed.path)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            body = self._read_json_body()
        except json.JSONDecodeError:
            self._send_json({"error": "Invalid JSON body."}, HTTPStatus.BAD_REQUEST)
            return

        if parsed.path == "/api/subjects":
            try:
                subject = self.store.add_subject(body)
                self._send_json({"message": "Subject added.", "subject": subject.to_dict()}, HTTPStatus.CREATED)
            except (ValidationError, ValueError) as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return

        if parsed.path == "/api/log-hours":
            subject_id = str(body.get("subject_id", "")).strip()
            try:
                hours = float(body.get("hours", 0))
                updated = self.store.update_hours_studied(subject_id, hours)
                self._send_json({"message": "Study hours updated.", "subject": updated.to_dict()})
            except (ValidationError, ValueError) as exc:
                self._send_json({"error": str(exc)}, HTTPStatus.BAD_REQUEST)
            return

        if parsed.path == "/api/reset-sample":
            subjects = [
                Subject(
                    subject_id=str(item["name"]).lower().replace(" ", "_"),
                    name=str(item["name"]),
                    exam_date=str(item["exam_date"]),
                    difficulty=int(item["difficulty"]),
                    hours_studied=float(item["hours_studied"]),
                    target_hours=float(item["target_hours"]),
                )
                for item in DEFAULT_SAMPLE_SUBJECTS
            ]
            self.store.save_subjects(subjects)
            self._send_json({"message": "Sample dataset restored."})
            return

        self._send_json({"error": "Endpoint not found."}, HTTPStatus.NOT_FOUND)

    def do_DELETE(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path.startswith("/api/subjects/"):
            subject_id = parsed.path.split("/api/subjects/", 1)[1].strip()
            removed = self.store.delete_subject(subject_id)
            if not removed:
                self._send_json({"error": "Subject not found."}, HTTPStatus.NOT_FOUND)
                return
            self._send_json({"message": "Subject deleted."})
            return

        self._send_json({"error": "Endpoint not found."}, HTTPStatus.NOT_FOUND)


def run_cli_demo(hours: float = 6.0) -> None:
    """Run a clean terminal demo of the Study Planner pipeline."""
    store = SubjectStore(DATA_FILE)
    state = compute_full_dashboard_state(store, available_hours=hours, generate_chart=True)

    print("=" * 72)
    print("STUDY PLANNER WITH EXAM PRIORITY SCORING (CLI SUMMARY)")
    print("=" * 72)
    print(f"{'Rank':<5} {'Subject':<20} {'Days':<6} {'Diff':<6} {'Score':<8} {'Level':<10} {'Today'}")
    print("-" * 72)
    for idx, subj in enumerate(state["subjects"], start=1):
        print(
            f"{idx:<5} {subj['name']:<20} {subj['days_remaining']:<6} "
            f"{subj['difficulty']}/5   {subj['priority_score']:<8} "
            f"{subj['priority_level']:<10} {subj['planned_hours']}h"
        )
    print("\nTODAY'S GENERATED SCHEDULE:")
    for block in state["schedule"]:
        print(
            f"  {block['start_time']} - {block['end_time']} | "
            f"{block['subject_name']} ({block['allocated_hours']}h) [{block['priority_level']}]"
        )
    print("\nDATA INSIGHTS:")
    for insight in state["progress"]["insights"]:
        print(f"  - {insight}")


def main() -> None:
    env_port = os.environ.get("PORT")
    default_host = "0.0.0.0" if env_port else "127.0.0.1"
    default_port = int(env_port) if env_port else 8000

    parser = argparse.ArgumentParser(description="Study Planner with Exam Priority Scoring")
    parser.add_argument("--host", default=default_host, help="Web server host (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=default_port, help="Web server port (default: 8000)")
    parser.add_argument("--cli", action="store_true", help="Run terminal summary instead of web server")
    parser.add_argument("--hours", type=float, default=6.0, help="Available daily hours for CLI mode")
    parser.add_argument("--no-browser", action="store_true", help="Do not auto-open the browser")
    args = parser.parse_args()

    if args.cli:
        run_cli_demo(hours=args.hours)
        return

    server = ThreadingHTTPServer((args.host, args.port), StudyPlannerHandler)
    url = f"http://{args.host}:{args.port}"
    print(f"Study Planner Web App running at {url}")
    print("Press Ctrl+C to stop.")
    if not env_port and not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down server.")
        server.server_close()


if __name__ == "__main__":
    main()
