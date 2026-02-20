$ErrorActionPreference = 'Stop'
.\.venv\Scripts\alembic -c app/db/alembic.ini upgrade head
