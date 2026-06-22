"""Tests for the welcome-to-408 study-plan generator."""

import unittest
from datetime import datetime, timedelta

from main import build_schedule, DEFAULT_WEEKS, DEFAULT_HOURS_PER_WEEK, PHASES


class TestStudyPlan(unittest.TestCase):
    def test_schedule_has_correct_total_weeks(self) -> None:
        start = datetime(2026, 6, 22)
        schedule = build_schedule(start, weeks=24)
        self.assertEqual(schedule["total_weeks"], 24)

    def test_schedule_total_hours(self) -> None:
        start = datetime(2026, 6, 22)
        schedule = build_schedule(start, weeks=24, hours_per_week=15)
        self.assertEqual(schedule["total_hours"], 360)

    def test_schedule_contains_all_phases(self) -> None:
        start = datetime(2026, 6, 22)
        schedule = build_schedule(start)
        phase_names = [p["phase"] for p in schedule["phases"]]
        self.assertEqual(len(phase_names), len(PHASES))
        for expected, actual in zip(PHASES, schedule["phases"]):
            self.assertEqual(expected[0], actual["phase"])

    def test_start_date_formatted(self) -> None:
        start = datetime(2026, 6, 22)
        schedule = build_schedule(start)
        self.assertEqual(schedule["start_date"], "2026-06-22")

    def test_phase_weeks_are_positive(self) -> None:
        start = datetime(2026, 6, 22)
        schedule = build_schedule(start, weeks=10)
        for phase in schedule["phases"]:
            self.assertGreaterEqual(phase["weeks"], 1)

    def test_default_parameters(self) -> None:
        start = datetime(2026, 6, 22)
        schedule = build_schedule(start)
        self.assertEqual(schedule["total_weeks"], DEFAULT_WEEKS)
        self.assertEqual(schedule["hours_per_week"], DEFAULT_HOURS_PER_WEEK)

    def test_chronological_order(self) -> None:
        start = datetime(2026, 6, 22)
        schedule = build_schedule(start)
        for i in range(1, len(schedule["phases"])):
            prev_end = datetime.strptime(schedule["phases"][i - 1]["end"], "%Y-%m-%d")
            curr_start = datetime.strptime(schedule["phases"][i]["start"], "%Y-%m-%d")
            self.assertEqual(curr_start, prev_end + timedelta(days=1))


if __name__ == "__main__":
    unittest.main()
