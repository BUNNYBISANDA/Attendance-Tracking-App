# PLANS.md

Milestone 1 — Project scaffold
- src/ structure
- requirements.txt
- config + constants
- README skeleton

Milestone 2 — Database layer (SQLite)
- students table
- attendance table
- db module with CRUD

Milestone 3 — Face pipeline
- capture faces per student into data/training_images/<id>/
- training step if using LBPH
- recognize step with confidence threshold
- anti-duplicate session logic

Milestone 4 — Analytics
- attendance rate per student
- daily totals
- day-of-week trend
- streaks
- export clean CSV for Power BI

Milestone 5 — Polishing
- logging
- error handling
- tests
- final README
