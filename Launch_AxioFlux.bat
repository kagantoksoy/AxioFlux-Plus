@echo off
setlocal
cd /d "%~dp0"

if exist ".venv\Scripts\python.exe" (
    set "PY_EXE=.venv\Scripts\python.exe"
) else (
    where python >nul 2>nul
    if %errorlevel%==0 (
        set "PY_EXE=python"
    ) else (
        set "PY_EXE=py"
    )
)

"%PY_EXE%" -c "import fastapi, uvicorn, numpy, pandas, pydantic" >nul 2>nul
if not %errorlevel%==0 (
    "%PY_EXE%" install_desktop_app.py
)

"%PY_EXE%" desktop_app.py
if not %errorlevel%==0 (
    echo.
    echo AxioFlux+ exited with an error. Check runtime.log for details.
    pause
)
endlocal