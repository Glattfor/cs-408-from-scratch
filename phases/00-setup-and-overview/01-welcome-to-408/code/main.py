"""
Welcome to CS 408 — study-plan generator.

Lesson docs: phases/00-setup-and-overview/01-welcome-to-408/docs/en.md
"""

from __future__ import annotations

import json
from datetime import datetime, timedelta
from typing import Any


DEFAULT_WEEKS = 24
DEFAULT_HOURS_PER_WEEK = 15
PHASES = [
    ("00-setup-and-overview", 1),
    ("01-data-structures", 4),
    ("02-computer-organization", 4),
    ("03-operating-systems", 4),
    ("04-computer-networks", 4),
    ("05-from-scratch-labs", 4),
    ("06-exam-prep", 3),
]


def build_schedule(
    start_date: datetime,
    weeks: int = DEFAULT_WEEKS,
    hours_per_week: int = DEFAULT_HOURS_PER_WEEK,
) -> dict[str, Any]:
    """Return a study schedule as a JSON-serializable dictionary."""
    total_phase_weeks = sum(w for _, w in PHASES)
    scale = weeks / total_phase_weeks if total_phase_weeks else 1.0

    schedule: dict[str, Any] = {
        "start_date": start_date.strftime("%Y-%m-%d"),
        "total_weeks": weeks,
        "hours_per_week": hours_per_week,
        "total_hours": weeks * hours_per_week,
        "phases": [],
    }

    cursor = start_date
    for phase_name, phase_weeks in PHASES:
        allocated = max(1, round(phase_weeks * scale))
        end = cursor + timedelta(weeks=allocated, days=-1)
        schedule["phases"].append(
            {
                "phase": phase_name,
                "weeks": allocated,
                "start": cursor.strftime("%Y-%m-%d"),
                "end": end.strftime("%Y-%m-%d"),
                "hours": allocated * hours_per_week,
            }
        )
        cursor = end + timedelta(days=1)

    return schedule


def print_schedule(schedule: dict[str, Any]) -> None:
    """Print the schedule in a human-readable table."""
    print("CS 408 Study Plan")
    print(f"Start date: {schedule['start_date']}")
    print(f"Duration:   {schedule['total_weeks']} weeks")
    print(f"Effort:     {schedule['hours_per_week']} hours/week ({schedule['total_hours']} hours total)")
    print()
    print(f"{'Phase':<30} {'Weeks':>6} {'Start':>12} {'End':>12} {'Hours':>6}")
    print("-" * 70)
    for phase in schedule["phases"]:
        print(
            f"{phase['phase']:<30} {phase['weeks']:>6} "
            f"{phase['start']:>12} {phase['end']:>12} {phase['hours']:>6}"
        )


def main() -> None:
    start = datetime.now()
    schedule = build_schedule(start)
    print_schedule(schedule)
    # Also emit JSON for downstream tooling.
    print("\nJSON schedule:")
    print(json.dumps(schedule, indent=2))


if __name__ == "__main__":
    main()
