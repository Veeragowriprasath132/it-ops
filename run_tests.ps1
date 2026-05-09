# IT Ops Dashboard Test Runner for Windows
# Sets up environment and runs tests

$ProjectRoot = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ProjectRoot

Write-Host "🚀 IT Ops Dashboard Test Suite" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan

# Set UTF-8 encoding for Python output
$env:PYTHONIOENCODING = 'utf-8'

# Run tests
Write-Host "`n📝 Running connection tests...`n" -ForegroundColor Yellow
python scripts/test_connections.py

# Capture exit code
$exitCode = $LASTEXITCODE
Write-Host "`n✓ Tests completed with exit code: $exitCode" -ForegroundColor Green
