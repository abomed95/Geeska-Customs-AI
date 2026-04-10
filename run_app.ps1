$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
$pythonExe = "C:\gcai-py312\python.exe"

if (-not (Test-Path $pythonExe)) {
    throw "Environnement introuvable: $pythonExe"
}

Set-Location $projectRoot
& $pythonExe -m streamlit run app/main.py
