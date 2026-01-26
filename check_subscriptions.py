"""
Azure Subscription Diagnostic Tool
This script checks what subscriptions your Azure account has access to
"""

print("=" * 60)
print("Azure Subscription Diagnostic Tool")
print("=" * 60)
print()

# Test 1: Check Azure CLI authentication
print("Test 1: Checking Azure CLI authentication...")
try:
    from azure.identity import AzureCliCredential
    credential = AzureCliCredential()
    token = credential.get_token("https://management.azure.com/.default")
    print("✅ Azure CLI authentication successful")
    print(f"   Token expires: {token.expires_on}")
except Exception as e:
    print(f"❌ Azure CLI authentication failed: {e}")
    print("   💡 Run 'az login' to authenticate")
    print()
    print("=" * 60)
    exit(1)

print()

# Test 2: List subscriptions
print("Test 2: Fetching Azure subscriptions...")
try:
    from azure.mgmt.resource import SubscriptionClient
    
    sub_client = SubscriptionClient(credential)
    subscriptions = list(sub_client.subscriptions.list())
    
    print(f"✅ Found {len(subscriptions)} subscription(s)")
    print()
    
    if subscriptions:
        print("Subscription Details:")
        print("-" * 60)
        for i, sub in enumerate(subscriptions, 1):
            print(f"\n{i}. Subscription Name: {sub.display_name}")
            print(f"   Subscription ID: {sub.subscription_id}")
            if hasattr(sub, 'state'):
                print(f"   State: {sub.state}")
            if hasattr(sub, 'tenant_id'):
                print(f"   Tenant ID: {sub.tenant_id}")
            if hasattr(sub, 'subscription_policies'):
                policies = sub.subscription_policies
                if hasattr(policies, 'quota_id'):
                    print(f"   Quota ID: {policies.quota_id}")
                if hasattr(policies, 'spending_limit'):
                    print(f"   Spending Limit: {policies.spending_limit}")
    else:
        print("⚠️  No subscriptions found")
        print()
        print("Possible reasons:")
        print("  - Your account doesn't have any Azure subscriptions")
        print("  - You don't have permission to list subscriptions")
        print("  - You're logged into the wrong Azure account")
        print()
        print("💡 To check your account:")
        print("   az account show")
        print()
        print("💡 To list all subscriptions:")
        print("   az account list")
        
except Exception as e:
    print(f"❌ Error fetching subscriptions: {e}")
    print()
    import traceback
    print("Detailed error:")
    print(traceback.format_exc())

print()
print("=" * 60)

# Test 3: Check current Azure CLI account
print()
print("Test 3: Checking Azure CLI current account...")
try:
    import subprocess
    result = subprocess.run(['az', 'account', 'show'], 
                          capture_output=True, 
                          text=True, 
                          timeout=5)
    if result.returncode == 0:
        import json
        account_info = json.loads(result.stdout)
        print("✅ Azure CLI account information:")
        print(f"   Name: {account_info.get('name', 'N/A')}")
        print(f"   User: {account_info.get('user', {}).get('name', 'N/A')}")
        print(f"   Subscription ID: {account_info.get('id', 'N/A')}")
        print(f"   Tenant ID: {account_info.get('tenantId', 'N/A')}")
        print(f"   State: {account_info.get('state', 'N/A')}")
    else:
        print("❌ Could not get Azure CLI account info")
        print(result.stderr)
except Exception as e:
    print(f"⚠️  Could not check Azure CLI: {e}")

print()
print("=" * 60)

# Test 4: List all Azure CLI subscriptions
print()
print("Test 4: Listing all Azure CLI subscriptions...")
try:
    result = subprocess.run(['az', 'account', 'list'], 
                          capture_output=True, 
                          text=True, 
                          timeout=5)
    if result.returncode == 0:
        import json
        accounts = json.loads(result.stdout)
        print(f"✅ Found {len(accounts)} subscription(s) via Azure CLI")
        for i, acc in enumerate(accounts, 1):
            print(f"\n{i}. {acc.get('name', 'N/A')}")
            print(f"   ID: {acc.get('id', 'N/A')}")
            print(f"   State: {acc.get('state', 'N/A')}")
            print(f"   Is Default: {acc.get('isDefault', False)}")
    else:
        print("❌ Could not list subscriptions")
        print(result.stderr)
except Exception as e:
    print(f"⚠️  Could not list subscriptions: {e}")

print()
print("=" * 60)
print()
print("Summary:")
print("--------")
print("If you see subscriptions listed above, the Streamlit app should")
print("be able to access them too. If not, please:")
print()
print("1. Run: az login")
print("2. Verify: az account list")
print("3. Run the Streamlit app: streamlit run app.py")
print("4. Select 'Azure CLI (Recommended)' and click 'Connect to Azure'")
print()
print("If problems persist, use 'Interactive Browser' authentication method.")
print()
print("=" * 60)
