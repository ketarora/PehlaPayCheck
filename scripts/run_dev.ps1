# PehlaPaycheck — dev startup (Windows)
Write-Host "Starting API on http://127.0.0.1:8000" -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..'; uvicorn app.main:app --reload --port 8000"

Start-Sleep -Seconds 2

if (Test-Path "$PSScriptRoot\..\frontend\node_modules") {
    Write-Host "Starting frontend on http://localhost:3000" -ForegroundColor Green
    Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PSScriptRoot\..\frontend'; npm run dev"
} else {
    Write-Host "Run 'npm install' in frontend/ first, then npm run dev" -ForegroundColor Yellow
}
