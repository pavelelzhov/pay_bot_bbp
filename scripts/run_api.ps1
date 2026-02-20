$ErrorActionPreference = 'Stop'
.\.venv\Scripts\uvicorn app.api.main:app --host 0.0.0.0 --port 8000
