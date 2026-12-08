# Mini CRM and Effort Tracker

Track clients and tasks, and flag tasks whose effort variance falls outside control limits.

**Stack:** Python, FastAPI, SQLite, HTML/CSS/JavaScript, pytest, GitHub Actions

## Run
    pip install -r requirements.txt
    python -m uvicorn main:app --reload

App: http://127.0.0.1:8000  |  API docs: http://127.0.0.1:8000/docs

## Test
    python -m pytest

## Method
- Variance % = (actual - estimated) / estimated * 100
- Individuals control chart: mean +/- 2.66 * average moving range
- Limits are only indicative with few data points.
