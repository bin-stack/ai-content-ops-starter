@echo off
cd /d "%~dp0"
set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Python\Python312\python.exe"
if not exist "%PYTHON_EXE%" (
  set "PYTHON_EXE=python"
)
echo Installing dependencies...
"%PYTHON_EXE%" -m pip install -r requirements.txt
if errorlevel 1 (
  echo.
  echo Failed to install dependencies. Please check Python installation.
  pause
  exit /b 1
)
echo.
echo Running tests...
"%PYTHON_EXE%" -m pytest -q
set TEST_RESULT=%errorlevel%
echo.
if %TEST_RESULT%==0 (
  echo Tests passed.
) else (
  echo Tests failed with code %TEST_RESULT%.
)
pause
exit /b %TEST_RESULT%
