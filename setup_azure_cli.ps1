#!/usr/bin/env pwsh
# Azure CLI Setup Script
# This script helps you authenticate with Azure CLI for the inventory app

Write-Host ""
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "  Azure CLI Authentication Setup" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if Azure CLI is installed
Write-Host "Checking if Azure CLI is installed..." -ForegroundColor Yellow

$azInstalled = Get-Command az -ErrorAction SilentlyContinue

if (-not $azInstalled) {
    Write-Host "❌ Azure CLI is not installed" -ForegroundColor Red
    Write-Host ""
    Write-Host "Please install Azure CLI first:" -ForegroundColor Yellow
    Write-Host "  https://learn.microsoft.com/en-us/cli/azure/install-azure-cli-windows" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Or use PowerShell to install:" -ForegroundColor Yellow
    Write-Host "  winget install Microsoft.AzureCLI" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "After installation, run this script again." -ForegroundColor Yellow
    Write-Host ""
    Write-Host "Alternative: Use 'Interactive Browser' in the app (no CLI needed)" -ForegroundColor Green
    Write-Host ""
    exit 1
}

Write-Host "✅ Azure CLI is installed" -ForegroundColor Green
Write-Host ""

# Check if already logged in
Write-Host "Checking Azure CLI authentication status..." -ForegroundColor Yellow

$accountCheck = az account show 2>$null

if ($accountCheck) {
    Write-Host "✅ You are already logged into Azure CLI!" -ForegroundColor Green
    Write-Host ""
    $accountInfo = $accountCheck | ConvertFrom-Json
    Write-Host "Current Account Details:" -ForegroundColor Cyan
    Write-Host "  User: $($accountInfo.user.name)" -ForegroundColor White
    Write-Host "  Subscription: $($accountInfo.name)" -ForegroundColor White
    Write-Host "  Tenant: $($accountInfo.tenantId)" -ForegroundColor White
    Write-Host ""
    Write-Host "You're all set! You can now run the app:" -ForegroundColor Green
    Write-Host "  streamlit run app.py" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "In the app, select 'Azure CLI (Recommended)' and click 'Connect to Azure'" -ForegroundColor Yellow
    Write-Host ""
    exit 0
}

Write-Host "⚠️ Azure CLI is not authenticated" -ForegroundColor Yellow
Write-Host ""
Write-Host "Let's log you in to Azure..." -ForegroundColor Cyan
Write-Host ""
Write-Host "This will:" -ForegroundColor White
Write-Host "  1. Open your browser" -ForegroundColor Gray
Write-Host "  2. Ask you to login to Azure" -ForegroundColor Gray
Write-Host "  3. Save your session for future use" -ForegroundColor Gray
Write-Host ""

$response = Read-Host "Ready to login? (Y/N)"

if ($response -eq 'Y' -or $response -eq 'y') {
    Write-Host ""
    Write-Host "Opening browser for Azure authentication..." -ForegroundColor Yellow
    Write-Host ""
    
    # Run az login
    az login
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host ""
        Write-Host "========================================" -ForegroundColor Green
        Write-Host "  ✅ Successfully logged into Azure!" -ForegroundColor Green
        Write-Host "========================================" -ForegroundColor Green
        Write-Host ""
        
        # Show account details
        $accountInfo = az account show | ConvertFrom-Json
        Write-Host "Your Account:" -ForegroundColor Cyan
        Write-Host "  User: $($accountInfo.user.name)" -ForegroundColor White
        Write-Host "  Subscription: $($accountInfo.name)" -ForegroundColor White
        Write-Host ""
        
        # List all subscriptions
        Write-Host "Available Subscriptions:" -ForegroundColor Cyan
        az account list --query "[].{Name:name, ID:id, State:state}" --output table
        Write-Host ""
        
        Write-Host "Next Steps:" -ForegroundColor Yellow
        Write-Host "  1. Run the app: streamlit run app.py" -ForegroundColor White
        Write-Host "  2. Select 'Azure CLI (Recommended)'" -ForegroundColor White
        Write-Host "  3. Click 'Connect to Azure'" -ForegroundColor White
        Write-Host "  4. Start exploring your Azure resources! 🚀" -ForegroundColor White
        Write-Host ""
    } else {
        Write-Host ""
        Write-Host "❌ Login failed" -ForegroundColor Red
        Write-Host ""
        Write-Host "Please try again or use 'Interactive Browser' method in the app" -ForegroundColor Yellow
        Write-Host ""
    }
} else {
    Write-Host ""
    Write-Host "No problem! You can:" -ForegroundColor Cyan
    Write-Host "  • Run 'az login' manually anytime" -ForegroundColor White
    Write-Host "  • Use 'Interactive Browser' in the app (no CLI needed)" -ForegroundColor White
    Write-Host ""
}
