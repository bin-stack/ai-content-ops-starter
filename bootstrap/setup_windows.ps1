$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

$Python = if ($env:PYTHON_BIN) { $env:PYTHON_BIN } else { "py" }

if ($Python -eq "py") {
    & py -3.12 -m venv .venv
} else {
    & $Python -m venv .venv
}

& .\.venv\Scripts\python.exe -m pip install --upgrade pip
& .\.venv\Scripts\python.exe -m pip install -r requirements.lock
& .\.venv\Scripts\python.exe -m pytest -q
& .\.venv\Scripts\python.exe bootstrap\verify_install.py

Write-Host ""
Write-Host "Core environment is ready. External tools marked MISSING or AUTH REQUIRED must be configured separately."

