$ErrorActionPreference = 'Stop'
.\.venv\Scripts\ruff check .
.\.venv\Scripts\mypy app
