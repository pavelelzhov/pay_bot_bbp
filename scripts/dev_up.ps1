$ErrorActionPreference = 'Stop'
docker compose up -d
.\scripts\migrate.ps1
.\scripts\seed.ps1
