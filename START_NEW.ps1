#!/usr/bin/env pwsh
# Quick Start Script - Azure Inventory Utility
# Version: 3.1.0 (Hassle-Free Authentication)

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Azure Inventory Utility - Quick Start" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Azure CLI is installed
Write-Host "Checking prerequisites..." -ForegroundColor Yellow
$azInstalled = Get-Command az -ErrorAction SilentlyContinue

if ($azInstalled) {
    Write-Host "✅ Azure CLI is installed" -ForegroundColor Green
    
    # Check if user is logged in
    $azAccount = az account show 2>$null
    if ($azAccount) {
        Write-Host "✅ You are logged into Azure CLI" -ForegroundColor Green
        $accountInfo = $azAccount | ConvertFrom-Json
        Write-Host "   Account: $($accountInfo.user.name)" -ForegroundColor Gray
        Write-Host ""
        Write-Host "🎉 You're all set! Recommended: Use 'Azure CLI (Recommended)' in the app" -ForegroundColor Green
    } else {
        Write-Host "⚠️  You are not logged into Azure CLI" -ForegroundColor Yellow
        Write-Host ""
        Write-Host "Would you like to login now? (Recommended)" -ForegroundColor Cyan
        Write-Host "This will open your browser for authentication" -ForegroundColor Gray
        Write-Host ""
        $response = Read-Host "Login to Azure CLI? (Y/N)"
        
        if ($response -eq 'Y' -or $response -eq 'y') {
            Write-Host ""
            Write-Host "Running 'az login'..." -ForegroundColor Yellow
            az login
            Write-Host ""
            Write-Host "✅ Azure CLI login complete!" -ForegroundColor Green
        } else {
            Write-Host ""
            Write-Host "No problem! You can use 'Interactive Browser' option in the app instead" -ForegroundColor Cyan
        }
    }
} else {
    Write-Host "⚠️  Azure CLI is not installed" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "You can still use the app with 'Interactive Browser' authentication!" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "To install Azure CLI (optional):" -ForegroundColor Gray
    Write-Host "  https://learn.microsoft.com/en-us/cli/azure/install-azure-cli-windows" -ForegroundColor Gray
}

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Starting Azure Inventory Utility..." -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "📊 The app will open in your browser automatically" -ForegroundColor Yellow
Write-Host "🔐 In the sidebar, select your authentication method:" -ForegroundColor Yellow
Write-Host ""

if ($azInstalled -and $azAccount) {
    Write-Host "   ⭐ Azure CLI (Recommended) - You're logged in!" -ForegroundColor Green
} else {
    Write-Host "   🌐 Interactive Browser (Recommended for you)" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "Press Ctrl+C to stop the app" -ForegroundColor Gray
Write-Host ""

# Start the Streamlit app
streamlit run app.py
