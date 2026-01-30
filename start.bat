@echo off
echo Starting AI SDR Outreach System...

REM Activate virtual environment
call venv\Scripts\activate

REM Start backend
start cmd /k "uvicorn backend.app.main:app --reload"

REM Wait for backend to boot
timeout /t 5 /nobreak

REM Start frontend
start cmd /k "streamlit run frontend/app.py"

REM Open browser
timeout /t 3 /nobreak
start http://localhost:8501

echo System started successfully 🚀
