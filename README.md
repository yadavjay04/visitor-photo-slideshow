# Visitor Photo Slideshow (MemoryWall)

A beginner-friendly Flask web app where visitors upload photos with consent, photos appear on a display slideshow, and visitors can manage photos from the same browser.

## Features
- Visitor upload with consent
- JPG/JPEG, PNG and WEBP image validation using Pillow
- 5 MB per-photo limit and up to 10 files per request
- Browser visitor token for returning visitors
- TV display slideshow and fullscreen button
- Photo removal
- SQLite records and locally stored photo files

## Run on Windows
1. Install Python 3.10+.
2. Open this folder in VS Code and its terminal.
3. `python -m venv venv`
4. `.\venv\Scripts\Activate.ps1`
5. `python -m pip install -r requirements.txt`
6. `python app.py`
7. Open http://127.0.0.1:5000 (upload page), or http://127.0.0.1:5000/display (TV display).

## Pages
- `/`: Upload
- `/display`: Slideshow
- `/my-photos`: Visitor photo management

## Notes
Local development only. Before production deployment, configure secure secret handling, persistent storage, HTTPS, stricter content security and access controls, moderation, rate limits, and robust identity/photo deletion workflows.

See ASSUMPTIONS.md, ARCHITECTURE.md, AI_LOG.md and TEST_PLAN.md.
