from face_attendance.analytics import AnalyticsService


def test_analytics_outputs_non_empty():
    attendance_rows = [
        {"student_id": "S1", "name": "Alice", "date": "2099-01-01", "status": "Present"},
        {"student_id": "S1", "name": "Alice", "date": "2099-01-02", "status": "Absent"},
        {"student_id": "S2", "name": "Bob", "date": "2099-01-01", "status": "Present"},
    ]
    students_rows = [
        {"student_id": "S1", "name": "Alice", "batch": "A"},
        {"student_id": "S2", "name": "Bob", "batch": "A"},
    ]

    analytics = AnalyticsService(attendance_rows, students_rows)

    rates = analytics.attendance_rate_last_30_days()
    daily = analytics.daily_totals()
    trend = analytics.day_of_week_trend()
    streaks = analytics.streaks()

    assert len(rates) == 2
    assert len(daily) >= 1
    assert len(trend) >= 1
    assert len(streaks) == 2
