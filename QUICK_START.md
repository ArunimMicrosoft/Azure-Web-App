# Quick Start Guide - New Authentication

## 🚀 Recommended Method: Azure CLI

### Step 1: Login to Azure CLI (One time)
```powershell
az login
```
This opens your browser and logs you into Azure. You only need to do this once!

### Step 2: Start the App
```powershell
cd "c:\Users\labadmin\Desktop\python-mini\Azure-Web-App"
streamlit run app.py
```

### Step 3: Connect in the App
1. In the sidebar, select **"Azure CLI (Recommended)"**
2. Click **"🔑 Connect to Azure"**
3. Wait a few seconds ⏱️
4. Done! ✅ No device code needed!

---

## 🌐 Alternative: Interactive Browser

### Step 1: Start the App
```powershell
streamlit run app.py
```

### Step 2: Connect
1. Select **"Interactive Browser"**
2. Click **"🔑 Connect to Azure"**
3. Browser opens automatically 🌐
4. Login with your Azure credentials
5. Done! ✅

---

## 📊 What You'll See

### Before Connection
```
🔐 Azure Authentication
Click below to authenticate using your Azure credentials

⚪ Azure CLI (Recommended)
⚪ Interactive Browser  
⚪ Environment Variables

[🔑 Connect to Azure]
```

### After Connection
```
✅ Connected to Azure
ℹ️ Tenant ID: Auto-detected

Select Subscription: [Dropdown with your subscriptions]

[🚪 Logout from Azure]
```

---

## 💡 Troubleshooting

### "Azure CLI authentication failed"
**Solution:** Run `az login` in your terminal first

```powershell
az login
```

### "No subscriptions found"
**Check:** 
1. You're logged into the correct Azure account
2. Your account has access to Azure subscriptions
3. Try running: `az account list`

### Browser doesn't open (Interactive method)
**Solution:** Try Azure CLI method instead, it's more reliable!

---

## 🎯 Which Method Should I Use?

| Situation | Recommended Method |
|-----------|-------------------|
| 🏠 Local development | **Azure CLI** |
| 👤 First time user | **Interactive Browser** |
| ☁️ Deployed app | **Environment Variables** |
| 🔁 Repeated use | **Azure CLI** |

---

## 📝 Notes

- All methods are secure and use official Azure Identity SDK
- No credentials are stored in the app
- Authentication tokens expire after 1 hour (auto-refreshed)
- You can logout and switch authentication methods anytime

---

**Need help?** Contact: arunimpandey2903@hotmail.com
