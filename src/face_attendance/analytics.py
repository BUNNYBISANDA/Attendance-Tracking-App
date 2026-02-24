from __future__ import annotations

import csv
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from typing import Any


class AnalyticsService:
    def __init__(self, attendance_rows: list[dict[str, Any]], students_rows: list[dict[str, Any]]) -> None:
        self.attendance_rows = attendance_rows
        self.students_rows = students_rows

    def _recent_rows(self, days: int = 30) -> list[dict[str, Any]]:
        cutoff = date.today() - timedelta(days=days)
        recent: list[dict[str, Any]] = []
        for row in self.attendance_rows:
            row_date = datetime.strptime(row["date"], "%Y-%m-%d").date()
            if row_date >= cutoff:
                recent.append(row)
        return recent

    def attendance_rate_last_30_days(self) -> list[dict[str, Any]]:
        rows = self._recent_rows(30)
        grouped: dict[tuple[str, str], list[str]] = defaultdict(list)
        for row in rows:
            grouped[(row["student_id"], row.get("name", ""))].append(row["status"])

        output: list[dict[str, Any]] = []
        for (student_id, name), statuses in grouped.items():
            present = sum(1 for s in statuses if s.lower() == "present")
            rate = (present / len(statuses)) * 100 if statuses else 0.0
            output.append({"student_id": student_id, "name": name, "attendance_rate_30d": round(rate, 2)})
        return sorted(output, key=lambda x: x["attendance_rate_30d"], reverse=True)

    def daily_totals(self) -> list[dict[str, Any]]:
        counter = Counter(row["date"] for row in self.attendance_rows if row["status"].lower() == "present")
        return [{"date": d, "present_count": c} for d, c in sorted(counter.items())]

    def day_of_week_trend(self) -> list[dict[str, Any]]:
        counter: Counter[str] = Counter()
        for row in self.attendance_rows:
            if row["status"].lower() != "present":
                continue
            dow = datetime.strptime(row["date"], "%Y-%m-%d").strftime("%A")
            counter[dow] += 1
        return [{"day_of_week": d, "present_count": c} for d, c in counter.items()]

    def top_absentees(self) -> list[dict[str, Any]]:
        rates = self.attendance_rate_last_30_days()
        return sorted(rates, key=lambda x: x["attendance_rate_30d"])[:10]

    def streaks(self) -> list[dict[str, Any]]:
        per_student: dict[str, list[dict[str, Any]]] = defaultdict(list)
        for row in self.attendance_rows:
            per_student[row["student_id"]].append(row)

        output: list[dict[str, Any]] = []
        for student_id, rows in per_student.items():
            ordered = sorted(rows, key=lambda r: r["date"])
            statuses = [r["status"].lower() for r in ordered]
            present_streak = 0
            absent_streak = 0
            for status in reversed(statuses):
                if status == "present" and absent_streak == 0:
                    present_streak += 1
                elif status != "present" and present_streak == 0:
                    absent_streak += 1
                else:
                    break
            output.append(
                {
                    "student_id": student_id,
                    "current_present_streak": present_streak,
                    "current_absent_streak": absent_streak,
                }
            )
        return output

    def export_summary(self, output_path: str) -> None:
        rows: list[dict[str, Any]] = []
        for item in self.attendance_rate_last_30_days():
            rows.append({"metric": "attendance_rate_last_30_days", **item})
        for item in self.daily_totals():
            rows.append({"metric": "daily_totals", **item})
        for item in self.day_of_week_trend():
            rows.append({"metric": "day_of_week_trend", **item})
        for item in self.top_absentees():
            rows.append({"metric": "top_absentees", **item})
        for item in self.streaks():
            rows.append({"metric": "streaks", **item})

        fieldnames = sorted({k for row in rows for k in row.keys()}) if rows else ["metric"]
        with open(output_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
