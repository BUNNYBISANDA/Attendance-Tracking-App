# Face Recognition Attendance System with Analytics

A Python 3.11+ CLI application for student attendance using face recognition, SQLite storage, and export-ready analytics for Power BI.

## Features
- CLI menu for camera check, student registration, face capture, training, attendance, and analytics export.
- SQLite as source of truth with duplicate-protected attendance (`UNIQUE(student_id, date, session)`).
- Preferred recognition backend: `face_recognition` embeddings.
- Automatic fallback to OpenCV LBPH if `face_recognition` is unavailable.
- Attendance session classification: Morning, Afternoon, Evening, Night.
- Analytics exports:
  - `exports/attendance_clean.csv`
  - `exports/analytics_summary.csv`
- Logging to `logs/app.log`.
- Minimal pytest suite for DB + analytics.

## Project Structure
```
src/
  main.py
  face_attendance/
    analytics.py
    camera.py
    config.py
    constants.py
    db.py
    logger.py
    models.py
    recognition.py

data/
  training_images/
  models/
exports/
logs/
tests/
```

## Setup
1. Create and activate a virtual environment:
   - Windows (PowerShell):
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - Linux/macOS:
     ```bash
     python -m venv .venv
     source .venv/bin/activate
     ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Configure environment:
   ```bash
   cp .env.example .env
   ```
   Update values if needed.

## Run
```bash
python -m src.main
```

## Test
```bash
python -m pytest
```

## Demo Walkthrough
1. Check camera (`[1]`).
2. Register student (`[2]`) with ID, name, and batch.
3. Capture faces (`[3]`) for that student.
4. Train model (`[4]`) only required for LBPH backend.
5. Take attendance (`[5]`) and press `q` to stop.
6. Export analytics (`[6]`) and open CSVs in Power BI.

## Notes
- If `face_recognition` cannot be installed on your machine, the app automatically switches to LBPH.
- No secrets are hardcoded; use `.env` for configuration.
