# Windows PowerShell one-click: venv + ingest + api
$ErrorActionPreference = "Stop"
$venv = ".\.venv\Scripts\Activate.ps1"
if (-not (Test-Path $venv)) { python -m venv .venv }
& $venv
pip install -r requirements.txt
python -m app.etl.ingest
python -m uvicorn app.main:app --reload --port 8000
