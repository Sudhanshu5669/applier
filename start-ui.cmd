@echo off
rem Opens the Tailor UI (paste a JD, tailor and download a resume). Ctrl+C to stop.
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
".venv\Scripts\python.exe" -m applier2 serve --open
