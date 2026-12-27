$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Test-Path '.venv/Scripts/python.exe')) { throw 'Run install.cmd first.' }
& .venv/Scripts/python.exe -m uvicorn lite.api:app --host 127.0.0.1 --port 8000
if ($LASTEXITCODE -ne 0) { throw 'Startup failed. Run install.cmd or check port 8000.' }
