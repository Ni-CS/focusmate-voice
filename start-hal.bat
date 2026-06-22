@echo off
cd /d "%~dp0"

echo Starting HAL 9000...

echo   Starting backend containers...
docker compose up -d

echo   Waiting for backend...
:waitloop
curl -s http://localhost:8000/ >nul 2>&1
if %errorlevel% neq 0 (
    timeout /t 2 /nobreak >nul
    goto waitloop
)
echo   Backend ready!

echo   Launching HAL 9000 desktop app...
cd electron && npx electron .