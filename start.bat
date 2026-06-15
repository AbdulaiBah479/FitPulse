@echo off
echo.
echo  ===================================
echo   FitPulse API - Starting Server
echo  ===================================
echo.
echo  API will be available at:
echo  http://127.0.0.1:8000
echo  http://127.0.0.1:8000/docs  (Swagger UI)
echo.
echo  Keep this window open while using the app.
echo  Press CTRL+C to stop the server.
echo.
call venv\Scripts\activate
uvicorn app.main:app --reload
pause
