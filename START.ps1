# Azure Inventory Utility - Web Application
# Quick Startup Guide

Write-Host "🚀 Azure Inventory Utility - Web App" -ForegroundColor Cyan
Write-Host "Version 3.0.0 | January 2026" -ForegroundColor Yellow
Write-Host "==========================================`n" -ForegroundColor Cyan

# Check dependencies
Write-Host "Checking dependencies..." -ForegroundColor Yellow
try {
    $null = python -c "import streamlit" 2>&1
    Write-Host "✓ Streamlit installed" -ForegroundColor Green
} catch {
    Write-Host "✗ Installing dependencies..." -ForegroundColor Red
    pip install -r requirements.txt
}

Write-Host "`nStarting application..." -ForegroundColor Cyan
Write-Host "Browser will open at: http://localhost:8501`n" -ForegroundColor Green

streamlit run app.py
