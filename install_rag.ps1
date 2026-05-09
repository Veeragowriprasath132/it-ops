# Install Script for IT Ops Dashboard with RAG AI Assistant
# Run this from: c:\Users\2388132\Downloads\IT-p\it-ops-insights

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  IT Ops Dashboard - Dependency Install" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if venv is activated
if ([string]::IsNullOrEmpty($env:VIRTUAL_ENV)) {
    Write-Host "ERROR: Virtual environment not activated!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please activate first:" -ForegroundColor Yellow
    Write-Host "  .\.venv\Scripts\Activate.ps1" -ForegroundColor White
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host "✓ Virtual environment: $env:VIRTUAL_ENV" -ForegroundColor Green
Write-Host ""
Write-Host "Installing dependencies from requirements.txt..." -ForegroundColor Cyan
Write-Host "This may take 3-5 minutes..." -ForegroundColor Yellow
Write-Host ""

# Install requirements
pip install -r requirements.txt

if ($LASTEXITCODE -ne 0) {
    Write-Host ""
    Write-Host "ERROR: Installation failed!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Troubleshooting:" -ForegroundColor Yellow
    Write-Host "  1. Make sure virtual environment is activated"
    Write-Host "  2. Check internet connection"
    Write-Host "  3. Try: pip install --upgrade pip"
    Write-Host "  4. Try: pip install --upgrade setuptools"
    Write-Host ""
    Read-Host "Press Enter to exit"
    exit 1
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "  Installation Complete!" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""

# Create data directory
Write-Host "Creating necessary directories..." -ForegroundColor Cyan
if (!(Test-Path "data\vector_db")) {
    New-Item -ItemType Directory -Path "data\vector_db" -Force | Out-Null
    Write-Host "✓ Created: data\vector_db" -ForegroundColor Green
}

Write-Host ""
Write-Host "📋 Next Steps:" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Configure environment (optional):" -ForegroundColor White
Write-Host "   - Create/update .env file" -ForegroundColor Gray
Write-Host "   - Add: OPENAI_API_KEY=sk-... (for OpenAI)" -ForegroundColor Gray
Write-Host ""
Write-Host "2. Start backend (Terminal 1):" -ForegroundColor White
Write-Host "   python -m uvicorn app.main:app --reload" -ForegroundColor Gray
Write-Host ""
Write-Host "3. Start frontend (Terminal 2):" -ForegroundColor White
Write-Host "   cd web" -ForegroundColor Gray
Write-Host "   python -m http.server 8080" -ForegroundColor Gray
Write-Host ""
Write-Host "4. Access dashboard:" -ForegroundColor White
Write-Host "   http://localhost:8080" -ForegroundColor Gray
Write-Host ""
Write-Host "5. Test RAG System:" -ForegroundColor White
Write-Host "   - Click 'AI Assistant' (🤖) tab" -ForegroundColor Gray
Write-Host "   - Upload a document" -ForegroundColor Gray
Write-Host "   - Ask a question" -ForegroundColor Gray
Write-Host ""

Write-Host "✅ All set! Ready to use RAG AI Assistant." -ForegroundColor Green
Write-Host ""
Read-Host "Press Enter to exit"
