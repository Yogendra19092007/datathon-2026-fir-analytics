# Datathon 2026 — Synthetic FIR Analytics Dashboard

Academic prototype for crime-analysis dashboards, with a synthetic data-generation script and relational database schema. Not an official police system.

## Project scope
Interactive map and charts; synthetic Karnataka crime records; PostgreSQL DDL; DOM-based test runner.

## Files
- `generate_data.py`
- `index.html`
- `package-lock.json`
- `package.json`
- `police_fir_system.sql`
- `test_runner.js`

## Running the project
Run python generate_data.py, follow the generator output and serve the folder with python -m http.server 8000. The browser loads external mapping and chart libraries. Run npm ci and node test_runner.js for the experimental DOM test. Real FIR records and personal data are not included.

## Publication notes
Selected project artifacts are reproduced from the original academic workspace. Reports containing student information, third-party publications, credentials, redundant files and private datasets remain in the source archive. Original Drive files were not modified. No execution or physical validation is claimed.
