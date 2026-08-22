@echo off
title AI Resume Screening & Candidate Sorting System
echo ===================================================
echo   AI Resume Screening & Candidate Sorting System
echo ===================================================
echo.
echo Starting Streamlit Web App...
python -m streamlit run app.py
if %ERRORLEVEL% neq 0 (
    echo.
    echo Error starting Streamlit. Make sure dependencies are installed.
    echo Run: pip install -r requirements.txt
    pause
)
