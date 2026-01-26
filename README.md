# Azure Inventory Utility - Web Application

Modern web dashboard to discover, export and monitor your entire Azure estate — VMs, resource groups, backups, app services, gateways, public IPs, SQL, Advisor recommendations and more.

## ✨ Features

- 🔐 **Hassle-free Azure authentication** - No device codes! Use Azure CLI, Interactive Browser, or Default credentials
- 📊 Comprehensive resource views: VMs, NSGs, App Services, Storage, Public IPs, App Gateways, SQL
- 🔄 VM Backups with Recovery Services Vaults status
- 📈 Azure Resource Graph (KQL) explorer + Azure Monitor alerts & metrics
- 🔍 Real-time search/filter across all tables
- 📥 Export to CSV/PDF with branded reports
- 🎨 Responsive Google-themed interface

## 🚀 Quick Start

### Method 1: Azure CLI (Recommended)

```powershell
# 1. Login to Azure CLI first
az login

# 2. Navigate to project
cd "c:\Users\labadmin\Desktop\python-mini\Azure-Web-App"

# 3. Install dependencies (first time only)
pip install -r requirements.txt

# 4. Run the app
streamlit run app.py
```

### Method 2: Interactive Browser

Just run the app and select "Interactive Browser" - it will open your browser automatically!

```powershell
cd "c:\Users\labadmin\Desktop\python-mini\Azure-Web-App"
streamlit run app.py
```

App opens automatically at `http://localhost:8501`

## 🔐 Authentication Options

The app now supports **3 hassle-free authentication methods**:

### 1. **Azure CLI** (Recommended) ⭐
- Run `az login` in your terminal first
- Select "Azure CLI (Recommended)" in the app
- Click "Connect to Azure" - **No device code needed!**
- Perfect for local development

### 2. **Interactive Browser**
- Select "Interactive Browser" in the app
- Click "Connect to Azure"
- Browser opens automatically for authentication
- Great for first-time users

### 3. **Environment Variables / Managed Identity**
- Select "Environment Variables" in the app
- Uses existing Azure credentials from your environment
- Perfect for deployed applications

## 📖 Features Overview

| Feature | Description |
|---------|-------------|
| 🏠 Dashboard | Quick metrics for RGs, VMs, Storage, Public IPs |
| 📁 Resource Groups | List all resource groups with export |
| 💻 Virtual Machines | Live VM status (power state) + export |
| 🔒 NSGs | Network Security Groups listing |
| 🌐 App Services | Web apps with state and hostnames |
| 💾 Storage Accounts | Storage accounts with SKU/Kind |
| 🌍 Public IPs | IP addresses with SKU info |
| 🚪 Application Gateways | Gateways with health and frontend IPs |
| 🗄️ SQL Servers | SQL servers with database lists |
| 💰 Azure Advisor | Cost recommendations with savings |
| 🔄 VM Backups | Recovery Services Vaults backup status |
| 📊 Resource Graph | Custom KQL query explorer |
| 🚨 Monitor Alerts | Activity log alerts (last 7 days) |
| 📈 Monitor Metrics | Resource metrics by ID |

## 🐳 Docker Deployment

```powershell
# Build
docker build -t azure-inventory-web .

# Run
docker run -p 8501:8501 azure-inventory-web
```

## 🛠️ Troubleshooting

**Auth fails:** Verify Tenant ID and permissions  
**No resources:** Check subscription selection  
**Module errors:** Run `pip install -r requirements.txt`

## 📊 Comparison with Desktop App

| Aspect | Desktop (Tkinter) | Web (Streamlit) |
|--------|-------------------|-----------------|
| Auth | InteractiveBrowser | DeviceCode |
| Access | Local only | Any browser |
| Updates | Reinstall | Refresh page |
| Deployment | EXE file | Web server |

## 📧 Support

**Email:** arunimpandey2903@hotmail.com  
**Version:** 3.0.0 (Web)  
**Author:** Arunim Pandey  
**Date:** January 2026
