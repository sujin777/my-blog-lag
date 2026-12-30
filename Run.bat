@echo off
cd /d "%~dp0"

echo [1/3] Building static blog and AI exports...
python build.py
if errorlevel 1 (
  echo [ERROR] build.py failed.
  pause
  exit /b 1
)

echo [2/3] Starting local preview server (UTF-8) on http://127.0.0.1:8000 ...
start "MyIdeaLabServer" /min python serve.py
timeout /t 1 /nobreak >nul

echo [3/3] Opening site in ELDO browser...
where cab >nul 2>&1
if %errorlevel%==0 (
  cab open http://127.0.0.1:8000
  if %errorlevel%==0 goto :done
)

where eldo >nul 2>&1
if %errorlevel%==0 (
  eldo start http://127.0.0.1:8000
  goto :done
)

echo [WARN] ELDO CLI not found in PATH. Open http://127.0.0.1:8000 manually.

:done
echo [OK] Preview ready at http://127.0.0.1:8000
pause
