#!/usr/bin/env bash
set -e
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m app.etl.ingest
python -m uvicorn app.main:app --reload --port 8000
