# Start API server in background
Write-Host "Starting API server..." -ForegroundColor Cyan
$serverJob = Start-Job -ScriptBlock {
    Set-Location "C:\Users\jaiku\Music\ai_study_companaion_Edumentor"
    python -m uvicorn src.main_v2:app --host 127.0.0.1 --port 8000
}

# Wait for server to start
Write-Host "Waiting for server to start..." -ForegroundColor Yellow
Start-Sleep -Seconds 5

# Run authentication tests
Write-Host "`nRunning authentication tests..." -ForegroundColor Cyan
python scripts/test_authentication.py

# Stop server
Write-Host "`nStopping API server..." -ForegroundColor Cyan
Stop-Job -Job $serverJob
Remove-Job -Job $serverJob

Write-Host "`nTests complete!" -ForegroundColor Green
