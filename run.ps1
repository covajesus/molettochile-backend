# Levanta FastAPI en el puerto 9894
Set-Location $PSScriptRoot
python -m uvicorn app.main:app --host 127.0.0.1 --port 9894 --reload
