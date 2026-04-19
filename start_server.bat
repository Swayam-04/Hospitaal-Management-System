@echo off
echo ========================================
echo Hospital Management System - Server
echo ========================================
echo.
echo Starting Flask server...
echo.
echo The server will be available at:
echo   http://localhost:5000
echo.
echo Default Admin Login:
echo   Email: admin@hospital.com
echo   Password: admin123
echo.
echo Press Ctrl+C to stop the server
echo ========================================
echo.

cd backend
python app.py
pause
