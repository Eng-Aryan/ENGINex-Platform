@echo off
echo ============================================
echo   TI Platform — Starting Server
echo ============================================
REM Optional: Add your Anthropic API key for full Claude BOQ AI
REM Leave empty to use built-in BOQ calculator (still works!)
set ANTHROPIC_API_KEY=
cd backend
python app.py
pause
