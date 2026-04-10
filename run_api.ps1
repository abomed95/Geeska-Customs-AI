$ErrorActionPreference = "Stop"

$python = "C:\gcai-py312\python.exe"

if (-not (Test-Path $python)) {
    throw "Runtime introuvable: $python"
}

& $python -m uvicorn app.api.main:app --host 127.0.0.1 --port 8000 --reload
