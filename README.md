# Student Performance Analysis System

A browser-based student marks management and analytics project built with Python, Flask, CSV, Matplotlib and ReportLab.

## Features
- Dashboard with student count, class average and topper
- Add, search, view, edit and delete student records
- Subject-wise marks and weak-subject identification
- Grade assignment and student ranking
- Analytics charts generated for the browser
- Individual student PDF and complete class PDF reports
- CSV file storage (no database setup required)

## Requirements
Python 3.10 or newer is recommended.

## Setup (macOS / VS Code)
1. Extract the ZIP file.
2. Open the extracted `Student_Performance_Analysis_Complete` folder in VS Code.
3. Open Terminal in VS Code.
4. Optional but recommended: create a virtual environment:
   `python3 -m venv .venv`
5. Activate it:
   `source .venv/bin/activate`
6. Install dependencies:
   `python3 -m pip install -r requirements.txt`
7. Run:
   `python3 app.py`
8. Open in Chrome:
   `http://127.0.0.1:5001`

Keep the terminal open while using the website. Press Ctrl+C to stop the server.

## Data
Student records are stored in `data/students.csv`. The supplied sample records are retained. Back up this file before making major changes.

## Project assumptions
- Subjects: Python, Mathematics, Physics, English, Electronics
- Grade bands: A >= 90, B >= 80, C >= 70, D >= 60, otherwise F
- A subject score below 40 is flagged as weak

These are implementation assumptions used in this project.

## Folder structure
- `app.py`: Flask website and routes
- `data_manager.py`: CSV storage and calculations
- `report_generator.py`: PDF reports
- `templates/`: HTML pages
- `static/css/style.css`: website styling
- `data/students.csv`: student records
- `graphs/`: reserved for generated graph files
- `reports/`: generated PDF reports
