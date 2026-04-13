@echo off
cd backend
call "%~dp0\.venv\Scripts\activate.bat"
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
