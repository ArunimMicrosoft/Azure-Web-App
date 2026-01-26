#!/usr/bin/env pwsh
# Quick Test & Start Script for Azure Inventory Utility

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host " Azure Inventory Utility - Quick Start" -ForegroundColor Cyan  
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "🎯 What to Expect:" -ForegroundColor Yellow
Write-Host "  1. App opens in your browser" -ForegroundColor White
Write-Host "  2. You'll see a WELCOME PAGE with instructions" -ForegroundColor White
Write-Host "  3. Choose authentication method in sidebar" -ForegroundColor White
Write-Host "  4. After login, you'll see ALL your subscriptions" -ForegroundColor White
Write-Host "  5. Select a subscription to access resources" -ForegroundColor White
Write-Host ""

Write-Host "📋 Authentication Options:" -ForegroundColor Yellow
Write-Host "  • Azure CLI (Recommended): Run 'az login' first" -ForegroundColor Gray
Write-Host "  • Interactive Browser: Works immediately (RECOMMENDED FOR NOW)" -ForegroundColor Green
Write-Host "  • Environment Variables: For production use" -ForegroundColor Gray
Write-Host ""

Write-Host "💡 Recommended for Testing:" -ForegroundColor Cyan
Write-Host "   Use 'Interactive Browser' - it will open browser automatically!" -ForegroundColor Green
Write-Host ""

Write-Host "🐛 Debug Features Available:" -ForegroundColor Yellow
Write-Host "  • Subscription count shown after login" -ForegroundColor White
Write-Host "  • Debug panel in sidebar (expandable)" -ForegroundColor White
Write-Host "  • Detailed error messages" -ForegroundColor White
Write-Host ""

$response = Read-Host "Ready to start the app? (Y/N)"

if ($response -eq 'Y' -or $response -eq 'y') {
    Write-Host ""
    Write-Host "🚀 Starting Azure Inventory Utility..." -ForegroundColor Green
    Write-Host ""
    Write-Host "📍 The app will open at: http://localhost:8501" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "👀 Look for:" -ForegroundColor Yellow
    Write-Host "   1. Welcome page with '👋 Azure Inventory Utility'" -ForegroundColor White
    Write-Host "   2. Sidebar with authentication options" -ForegroundColor White
    Write-Host "   3. After login: Navigation menu with all services" -ForegroundColor White
    Write-Host ""
    Write-Host "Press Ctrl+C to stop the app" -ForegroundColor Gray
    Write-Host ""
    
    streamlit run app.py
} else {
    Write-Host ""
    Write-Host "No problem! When ready, run:" -ForegroundColor Cyan
    Write-Host "   streamlit run app.py" -ForegroundColor White
    Write-Host ""
}
