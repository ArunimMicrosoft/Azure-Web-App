"""
Quick test script to verify Azure authentication methods work
"""

print("Testing Azure Authentication Methods...\n")

try:
    print("1. Testing Azure CLI Credential...")
    from azure.identity import AzureCliCredential
    credential = AzureCliCredential()
    token = credential.get_token("https://management.azure.com/.default")
    print("✅ Azure CLI authentication works!")
    print(f"   Token obtained (expires: {token.expires_on})\n")
except Exception as e:
    print(f"❌ Azure CLI authentication failed: {e}")
    print("   💡 Run 'az login' first to use this method\n")

try:
    print("2. Testing Default Azure Credential...")
    from azure.identity import DefaultAzureCredential
    credential = DefaultAzureCredential()
    token = credential.get_token("https://management.azure.com/.default")
    print("✅ Default Azure Credential works!")
    print(f"   Token obtained (expires: {token.expires_on})\n")
except Exception as e:
    print(f"❌ Default Azure Credential failed: {e}\n")

print("3. Interactive Browser Credential")
print("   ℹ️  This will open a browser window when used in the app\n")

print("\nAuthentication test complete!")
print("\n💡 Recommendation: Use 'Azure CLI (Recommended)' option in the app")
print("   Just run 'az login' first, then start the Streamlit app")
