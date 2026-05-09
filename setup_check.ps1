# Setup verification - Simple
Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  IT Ops Dashboard - Ready to Go!"
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Start 2 terminals and run:" -ForegroundColor Yellow
Write-Host ""
Write-Host "Terminal 1 (Backend on port 8000):" -ForegroundColor White
Write-Host "  cd c:\Users\2388132\Downloads\IT-p\it-ops-insights" -ForegroundColor Gray
Write-Host "  .\.venv\Scripts\Activate.ps1" -ForegroundColor Gray
Write-Host "  python -m uvicorn app.main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "Terminal 2 (Frontend on port 8080):" -ForegroundColor White
Write-Host "  cd c:\Users\2388132\Downloads\IT-p\it-ops-insights\web" -ForegroundColor Gray
Write-Host "  python -m http.server 8080" -ForegroundColor Gray
Write-Host ""
Write-Host "Then open browser:" -ForegroundColor Yellow
Write-Host "  http://localhost:8080" -ForegroundColor Gray
Write-Host ""
Write-Host "Click 'AI Assistant' tab to test RAG system" -ForegroundColor Green
Write-Host """
