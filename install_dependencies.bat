@echo off
echo ============================================
echo   TI Platform — Install Dependencies
echo ============================================
python -m pip install flask flask-cors anthropic python-dotenv Pillow --user
echo.
echo Done! Run: start_server.bat
pause
