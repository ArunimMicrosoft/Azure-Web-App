"""
Azure Inventory Utility - Web Application
Modern web interface to discover, export and monitor your entire Azure estate
Built with Streamlit for fast, interactive cloud resource management

Version: 3.0.0 (Web)
Author: Arunim Pandey
Support: arunimpandey2903@hotmail.com
"""

import streamlit as st
from azure.identity import DefaultAzureCredential, InteractiveBrowserCredential
from azure.mgmt.resource import SubscriptionClient, ResourceManagementClient
from azure.mgmt.compute import ComputeManagementClient
from azure.mgmt.network import NetworkManagementClient
from azure.mgmt.storage import StorageManagementClient
from azure.mgmt.web import WebSiteManagementClient
from azure.mgmt.sql import SqlManagementClient
from azure.mgmt.monitor import MonitorManagementClient
from azure.mgmt.advisor import AdvisorManagementClient
from azure.mgmt.recoveryservices import RecoveryServicesClient
from azure.mgmt.recoveryservicesbackup import RecoveryServicesBackupClient
from azure.mgmt.resourcegraph import ResourceGraphClient
from azure.mgmt.resourcegraph.models import QueryRequest
import pandas as pd
import traceback
import datetime
from datetime import timedelta, timezone
import io
import base64
import time
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Table as PDFTable, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
# Add missing exception import
from azure.identity import CredentialUnavailableError

# Helper function to generate PDF reports (moved near top to avoid NameError during view rendering)
def generate_pdf_report(df, title):
    """Generate a branded PDF report from a DataFrame"""
    import io as _io
    from reportlab.platypus import SimpleDocTemplate as _SimpleDocTemplate, Table as _PDFTable, TableStyle as _TableStyle, Paragraph as _Paragraph, Spacer as _Spacer
    buffer = _io.BytesIO()
    doc = _SimpleDocTemplate(buffer, pagesize=A4)
    data = [df.columns.tolist()] + df.values.tolist()
    pdf_table = _PDFTable(data)
    pdf_table.setStyle(_TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#34A853")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 12),
        ("FONTSIZE", (0, 1), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, 0), 10),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#eaf4fb")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#34A853")),
    ]))
    styles = getSampleStyleSheet()
    elements = []
    title_para = _Paragraph(f"<b>{title}</b>", styles["Title"]) 
    elements.append(title_para)
    elements.append(_Spacer(1, 12))
    date_para = _Paragraph(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"]) 
    elements.append(date_para)
    elements.append(_Spacer(1, 12))
    elements.append(pdf_table)
    elements.append(_Spacer(1, 12))
    footer_para = _Paragraph(
        "© Azure Inventory Utility | Built by Arunim Pandey | Version 3.0.0 (Web) | Support: arunimpandey2903@hotmail.com",
        styles["Normal"]
    )
    elements.append(footer_para)
    doc.build(elements)
    buffer.seek(0)
    return buffer

# Page configuration
st.set_page_config(
    page_title="Azure Inventory Utility",
    page_icon="☁️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Google-themed styling
st.markdown("""
<style>
    /* Google color palette */
    :root {
        --google-blue: #4285F4;
        --google-red: #EA4335;
        --google-yellow: #FBBC05;
        --google-green: #34A853;
        --google-gray: #E1E1E1;
    }
    
    /* Header styling */
    .main-header {
        background: linear-gradient(90deg, #4285F4 0%, #34A853 100%);
        padding: 20px;
        border-radius: 0px;
        text-align: center;
        margin-bottom: 20px;
    }
    
    .main-header h1 {
        color: white;
        margin: 0;
        font-size: 32px;
        font-weight: bold;
    }
    
    /* Footer styling */
    .main-footer {
        background: linear-gradient(90deg, #EA4335 0%, #FBBC05 100%);
        padding: 15px;
        text-align: center;
        margin-top: 30px;
        border-radius: 0px;
        color: white;
        font-size: 12px;
        font-weight: bold;
    }
    
    /* Sidebar styling */
    .css-1d391kg {
        background-color: #f8fbff;
    }
    
    /* Button styling */
    .stButton>button {
        width: 100%;
        background-color: #4285F4;
        color: white;
        border: none;
        padding: 10px;
        font-weight: bold;
        border-radius: 4px;
    }
    
    .stButton>button:hover {
        background-color: #3367D6;
    }
    
    /* Dataframe styling */
    .dataframe {
        font-size: 12px;
    }
    
    /* Info boxes */
    .info-box {
        background-color: #e8f5e9;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #34A853;
        margin: 10px 0;
    }
    
    /* Warning boxes */
    .warning-box {
        background-color: #fff3e0;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #FBBC05;
        margin: 10px 0;
    }
    
    /* Error boxes */
    .error-box {
        background-color: #ffebee;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #EA4335;
        margin: 10px 0;
    }
    
    /* Metrics styling */
    .stMetric {
        background-color: #f8fbff;
        padding: 10px;
        border-radius: 5px;
        border: 1px solid #e0e0e0;
    }
</style>
""", unsafe_allow_html=True)

# Initialize session state
def init_session_state():
    if 'credential' not in st.session_state:
        st.session_state.credential = None
    if 'subscriptions' not in st.session_state:
        st.session_state.subscriptions = []
    if 'selected_subscription_id' not in st.session_state:
        st.session_state.selected_subscription_id = None
    if 'selected_subscription_name' not in st.session_state:
        st.session_state.selected_subscription_name = None
    if 'tenant_id' not in st.session_state:
        st.session_state.tenant_id = None
    if 'user_email' not in st.session_state:
        st.session_state.user_email = None
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'menu_option' not in st.session_state:
        st.session_state.menu_option = "🏠 Dashboard"

init_session_state()

# Header
st.markdown('<div class="main-header"><h1>☁️ Azure Inventory Utility</h1></div>', unsafe_allow_html=True)

# Sidebar for navigation and authentication
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/a/a8/Microsoft_Azure_Logo.svg", width=150)
    st.markdown("## Navigation")
      # Authentication section
    st.markdown("### 🔐 Azure Authentication")
    
    if not st.session_state.authenticated:
        st.info("Choose your preferred authentication method below")
        
        # Check if Azure CLI is available
        import subprocess
        try:
            result = subprocess.run(['az', 'account', 'show'], 
                                  capture_output=True, 
                                  text=True, 
                                  timeout=3)
            if result.returncode == 0:
                st.success("✅ Azure CLI is authenticated")
                default_method = 0  # Azure CLI
            else:
                st.warning("⚠️ Azure CLI: Not logged in. Run `az login` or use Interactive Browser")
                default_method = 1  # Interactive Browser
        except (FileNotFoundError, subprocess.TimeoutExpired):
            st.warning("⚠️ Azure CLI: Not installed. Use Interactive Browser instead")
            default_method = 1  # Interactive Browser
        except:
            default_method = 0  # Default to Azure CLI
        
        auth_method = st.radio(
            "Authentication Method",
            ["Azure CLI (Recommended)", "Interactive Browser", "Environment Variables"],
            index=default_method,
            help="Choose your preferred authentication method"
        )
        
        # Optional tenant/client inputs for Interactive Browser
        tenant_id_input = None
        client_id_input = None
        if auth_method == "Interactive Browser":
            with st.expander("Advanced: Tenant/Client settings (optional)"):
                tenant_id_input = st.text_input("Tenant ID (Directory ID)", placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx")
                client_id_input = st.text_input("Client ID (App ID)", placeholder="Optional - defaults to public client")
                st.caption("Provide Tenant ID if your account spans multiple directories. This helps list subscriptions correctly.")
        
        if st.button("🔑 Connect to Azure", use_container_width=True):
            with st.spinner("Authenticating with Azure..."):
                try:
                    # Use different credential based on selection
                    if auth_method == "Azure CLI (Recommended)":
                        # This uses 'az login' credentials - no device code needed!
                        from azure.identity import AzureCliCredential
                        from azure.identity import CredentialUnavailableError
                        try:
                            credential = AzureCliCredential()
                            # Test if Azure CLI is authenticated
                            test_token = credential.get_token("https://management.azure.com/.default")
                            auth_msg = "Using Azure CLI credentials"
                        except CredentialUnavailableError:
                            st.error("❌ Azure CLI is not authenticated")
                            st.warning("💡 Please run the following command in your terminal:")
                            st.code("az login", language="bash")
                            st.info("After running 'az login', come back and click 'Connect to Azure' again.")
                            st.stop()
                    elif auth_method == "Interactive Browser":
                        # Opens browser automatically - better UX than device code
                        # Respect optional tenant/client inputs for cross-tenant scenarios
                        ibc_kwargs = {
                            "redirect_uri": "http://localhost:8400"
                        }
                        if tenant_id_input:
                            ibc_kwargs["tenant_id"] = tenant_id_input.strip()
                        if client_id_input:
                            ibc_kwargs["client_id"] = client_id_input.strip()
                        credential = InteractiveBrowserCredential(**ibc_kwargs)
                        auth_msg = "Opening browser for authentication..."
                    else:
                        # Uses environment variables or managed identity
                        credential = DefaultAzureCredential()
                        auth_msg = "Using default Azure credentials"
                    
                    st.info(auth_msg)
                    # Test the credential by getting subscriptions
                    sub_client = SubscriptionClient(credential)
                    subscriptions = list(sub_client.subscriptions.list())
                    
                    # Fallback: if no subscriptions returned, try enumerating tenants and re-auth per tenant
                    if not subscriptions:
                        try:
                            tenants = list(sub_client.tenants.list())
                        except Exception:
                            tenants = []
                        if tenants and auth_method == "Interactive Browser":
                            all_subs = []
                            for t in tenants:
                                try:
                                    t_id = getattr(t, 'tenant_id', None) or getattr(t, 'id', None)
                                    if not t_id:
                                        continue
                                    # Recreate credential scoped to this tenant
                                    ibc_kwargs_t = {"redirect_uri": "http://localhost:8400", "tenant_id": t_id}
                                    if client_id_input:
                                        ibc_kwargs_t["client_id"] = client_id_input.strip()
                                    cred_t = InteractiveBrowserCredential(**ibc_kwargs_t)
                                    subs_t = list(SubscriptionClient(cred_t).subscriptions.list())
                                    all_subs.extend(subs_t)
                                except Exception:
                                    continue
                            subscriptions = all_subs
                    
                    if subscriptions:
                        st.session_state.credential = credential
                        st.session_state.subscriptions = subscriptions
                        # Try set tenant id from first subscription tenant if available
                        try:
                            st.session_state.tenant_id = getattr(subscriptions[0], 'tenant_id', None) or tenant_id_input or "Auto-detected"
                        except Exception:
                            st.session_state.tenant_id = tenant_id_input or "Auto-detected"
                        st.session_state.authenticated = True
                        
                        # Try to get user email from token claims
                        try:
                            token = credential.get_token("https://management.azure.com/.default")
                            st.session_state.user_email = "User authenticated"
                        except:
                            st.session_state.user_email = "N/A"
                        
                        st.success(f"✅ Successfully connected to Azure! Found {len(subscriptions)} subscription(s)")
                        st.balloons()
                        st.rerun()
                    else:
                        st.error("❌ No subscriptions found.")
                        st.warning("Your account may be in a different tenant or not have access to any subscriptions.")
                        if auth_method == "Interactive Browser":
                            st.info("💡 Tip: Enter your Tenant ID in the Advanced settings and try again.")
                        st.markdown("- You have an active Azure subscription")
                        st.markdown("- Your account has appropriate permissions")
                        st.markdown("- You're logged into the correct Azure account/tenant")
                except CredentialUnavailableError as e:
                    st.error(f"❌ Authentication failed: Azure CLI is not set up")
                    st.warning("💡 Please run this command in your terminal:")
                    st.code("az login", language="bash")
                    st.info("**Alternative:** Try using 'Interactive Browser' authentication method instead!")
                except Exception as e:
                    st.error(f"❌ Authentication failed: {str(e)}")
                    if "az login" in str(e) or "Please run 'az login'" in str(e):
                        st.warning("💡 Please run this command in your terminal:")
                        st.code("az login", language="bash")
                        st.info("**Alternative:** Try using 'Interactive Browser' authentication method instead!")
                    elif "AADSTS" in str(e) or "interactive" in str(e).lower():
                        st.warning("💡 Interactive authentication required. Please try:")
                        st.markdown("- Use **Interactive Browser** method instead, OR")
                        st.markdown("- Run `az login` in your terminal first")
                    else:
                        with st.expander("🔍 Show detailed error"):
                            st.code(traceback.format_exc())
    else:
        # Show authenticated user info
        st.success("✅ Connected to Azure")
        st.info(f"**Tenant:** {st.session_state.tenant_id}")
          # Subscription selector
        if st.session_state.subscriptions:
            st.markdown(f"**📊 Found {len(st.session_state.subscriptions)} subscription(s)**")
            
            # Create detailed subscription list
            sub_options = []
            for sub in st.session_state.subscriptions:
                # Get subscription state if available
                state = getattr(sub, 'state', 'Unknown')
                sub_display = f"{sub.display_name} ({sub.subscription_id[:13]}...)"
                if hasattr(sub, 'state') and sub.state:
                    sub_display += f" [{state}]"
                sub_options.append(sub_display)
            
            selected_sub = st.selectbox(
                "Select Subscription",
                sub_options,
                help="Choose which Azure subscription to query"
            )
            
            if selected_sub:
                idx = sub_options.index(selected_sub)
                st.session_state.selected_subscription_id = st.session_state.subscriptions[idx].subscription_id
                st.session_state.selected_subscription_name = st.session_state.subscriptions[idx].display_name
                
                # Show current selection
                st.success(f"📍 Using: {st.session_state.selected_subscription_name}")
                
                # Show subscription details
                with st.expander("📋 Subscription Details"):
                    selected = st.session_state.subscriptions[idx]
                    st.markdown(f"**Name:** {selected.display_name}")
                    st.markdown(f"**ID:** `{selected.subscription_id}`")
                    if hasattr(selected, 'state'):
                        st.markdown(f"**State:** {selected.state}")
                    if hasattr(selected, 'tenant_id'):
                        st.markdown(f"**Tenant ID:** `{selected.tenant_id}`")
            else:
                # Auto-select first subscription if none selected
                if not st.session_state.selected_subscription_id and st.session_state.subscriptions:
                    st.session_state.selected_subscription_id = st.session_state.subscriptions[0].subscription_id
                    st.session_state.selected_subscription_name = st.session_state.subscriptions[0].display_name
                    st.rerun()
        else:
            st.warning("No subscriptions available. Please re-authenticate.")
        
        if st.button("🚪 Logout from Azure", use_container_width=True):
            st.session_state.credential = None
            st.session_state.subscriptions = []
            st.session_state.selected_subscription_id = None
            st.session_state.selected_subscription_name = None
            st.session_state.tenant_id = None
            st.session_state.authenticated = False
            st.success("Logged out successfully!")
            st.rerun()
        
        # Debug panel (expandable)
        with st.expander("🔍 Debug Info"):
            st.markdown(f"**Authenticated:** {st.session_state.authenticated}")
            st.markdown(f"**Subscriptions Count:** {len(st.session_state.subscriptions) if st.session_state.subscriptions else 0}")
            st.markdown(f"**Selected Sub ID:** {st.session_state.selected_subscription_id or 'None'}")
            st.markdown(f"**Selected Sub Name:** {st.session_state.selected_subscription_name or 'None'}")
            if st.session_state.subscriptions:
                st.markdown("**All Subscriptions:**")
                for i, sub in enumerate(st.session_state.subscriptions):
                    st.text(f"{i+1}. {sub.display_name} - {sub.subscription_id}")
    
    st.markdown("---")
    
    # Navigation menu
    if st.session_state.authenticated:
        st.markdown("### 📋 Resource Management")
        # Enterprise-grade buttons instead of radio
        nav_items = [
            "🏠 Dashboard",
            "📁 Resource Groups",
            "💻 Virtual Machines",
            "🔒 Network Security Groups",
            "🌐 App Services",
            "💾 Storage Accounts",
            "🌍 Public IP Addresses",
            "🚪 Application Gateways",
            "🗄️ SQL Servers & Databases",
            "💰 Azure Advisor (Cost)",
            "🔄 VM Backups",
            "📊 Resource Graph Explorer",
            "🚨 Azure Monitor Alerts",
            "📈 Azure Monitor Metrics",
            "📖 Technical Documentation"
        ]
        for item in nav_items:
            if st.button(item, use_container_width=True):
                st.session_state.menu_option = item
        menu_option = st.session_state.menu_option
    else:
        menu_option = "🏠 Dashboard"
        st.info("Please connect to Azure to access resources.")

# Main content area
if not st.session_state.authenticated:
    # Welcome screen
    st.markdown("""
    ## Welcome to Azure Inventory Utility! 👋
    
    A fast, friendly web dashboard to discover, export and monitor your entire Azure estate — VMs, resource groups, 
    backups, app services, gateways, public IPs, SQL, Advisor recommendations and more.
    
    ### 🚀 Getting Started
    
    1. **Connect to Azure**: Choose your authentication method in the sidebar
       - **Azure CLI** (Recommended): Run `az login` in your terminal first, then click connect
       - **Interactive Browser**: Automatically opens your browser for authentication
       - **Environment Variables**: Uses existing Azure credentials from your environment
    2. **Select Subscription**: Choose which subscription to query
    3. **Explore Resources**: Use the navigation menu to view different resource types
    4. **Export Data**: Download CSV or PDF reports for any resource list
    
    ### ✨ Key Features
    
    - **Hassle-free Azure login** with multiple authentication options (no device codes!)
    - **List and export**: Resource Groups, VMs, NSGs, App Services, Storage, Public IPs, Application Gateways, SQL
    - **VM Backups view** with Recovery Services Vaults and protection status
    - **Azure Resource Graph (KQL)** explorer with editable queries
    - **Azure Monitor** alerts and metrics
    - **Table search/filter** across all results
    - **Downloadable PDF/CSV reports** with branded styling
    
    ### 🔐 Authentication & Security
    
    This app uses **Azure Identity SDK** with multiple authentication methods:
    - **Azure CLI**: Uses your existing `az login` session (recommended for local development)
    - **Interactive Browser**: Opens browser automatically for seamless authentication
    - **Default Credential**: Tries multiple methods automatically (managed identity, environment variables, etc.)
    
    No credentials are stored locally. All operations are read-only queries via Azure Management APIs.
    
    ### 💡 Quick Tip
    
    For the best experience, run `az login` in your terminal before using this app, then select "Azure CLI" authentication.
    
    ### 📧 Support
    
    For questions or issues, contact: **arunimpandey2903@hotmail.com**
    """)

elif menu_option == "🏠 Dashboard":
    st.markdown("## 📊 Azure Dashboard")
    
    if st.session_state.selected_subscription_id:
        st.info(f"**Subscription:** {st.session_state.selected_subscription_name}")
        
        # Show quick stats
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            with st.spinner("Counting..."):
                try:
                    rg_client = ResourceManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                    rg_count = len(list(rg_client.resource_groups.list()))
                    st.metric("Resource Groups", rg_count)
                except:
                    st.metric("Resource Groups", "Error")
        
        with col2:
            with st.spinner("Counting..."):
                try:
                    compute_client = ComputeManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                    vm_count = len(list(compute_client.virtual_machines.list_all()))
                    st.metric("Virtual Machines", vm_count)
                except:
                    st.metric("Virtual Machines", "Error")
        
        with col3:
            with st.spinner("Counting..."):
                try:
                    storage_client = StorageManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                    storage_count = len(list(storage_client.storage_accounts.list()))
                    st.metric("Storage Accounts", storage_count)
                except:
                    st.metric("Storage Accounts", "Error")
        
        with col4:
            with st.spinner("Counting..."):
                try:
                    network_client = NetworkManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                    ip_count = len(list(network_client.public_ip_addresses.list_all()))
                    st.metric("Public IPs", ip_count)
                except:
                    st.metric("Public IPs", "Error")
        
        st.markdown("---")
        st.markdown("### Quick Actions")
        st.markdown("Use the navigation menu on the left to explore your Azure resources.")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "📁 Resource Groups":
    st.markdown("## 📁 Resource Groups")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching resource groups..."):
            try:
                rg_client = ResourceManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                resource_groups = list(rg_client.resource_groups.list())
                
                if resource_groups:
                    # Create DataFrame
                    df_data = []
                    for rg in resource_groups:
                        df_data.append({
                            "Name": rg.name,
                            "Location": rg.location,
                            "ID": rg.id
                        })
                    
                    df = pd.DataFrame(df_data)
                    
                    # Search filter (optimized lowercase contains)
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        search_l = search.lower()
                        df = df[df['Name'].str.lower().str.contains(search_l, na=False)]
                    
                    st.success(f"Total: {len(df)} Resource Groups")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    # Download buttons
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"resource_groups_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        # PDF export
                        pdf_buffer = generate_pdf_report(df, "Resource Groups Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"resource_groups_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No resource groups found.")
            except Exception as e:
                st.error(f"Error fetching resource groups: {str(e)}")
                st.error(traceback.format_exc())
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "💻 Virtual Machines":
    st.markdown("## 💻 Virtual Machines")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching virtual machines..."):
            try:
                compute_client = ComputeManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                vms = list(compute_client.virtual_machines.list_all())
                
                if vms:
                    df_data = []
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    for idx, vm in enumerate(vms):
                        status_text.text(f"Processing VM {idx+1}/{len(vms)}: {getattr(vm, 'name', '-')}")
                        progress_bar.progress((idx + 1) / len(vms))
                        
                        # Resource group name safely
                        rg_name = "Unknown"
                        try:
                            if getattr(vm, 'id', None) and '/resourceGroups/' in vm.id:
                                rg_name = vm.id.split('/resourceGroups/')[1].split('/')[0]
                        except Exception:
                            rg_name = "Unknown"
                        
                        # Get power state safely
                        power_state = "Unknown"
                        try:
                            if hasattr(compute_client.virtual_machines, 'instance_view') and getattr(vm, 'name', None) and rg_name != "Unknown":
                                iv = compute_client.virtual_machines.instance_view(rg_name, vm.name)
                                statuses = getattr(iv, 'statuses', None) or []
                                for status in statuses:
                                    code = getattr(status, 'code', None)
                                    if code and str(code).startswith('PowerState/'):
                                        power_state = str(code).split('/')[-1]
                                        break
                        except Exception:
                            power_state = "Unknown"
                        
                        # OS type safely (enum or string)
                        os_type = "N/A"
                        try:
                            sp = getattr(vm, 'storage_profile', None)
                            osd = getattr(sp, 'os_disk', None) if sp else None
                            os_raw = getattr(osd, 'os_type', None) if osd else None
                            if os_raw is not None:
                                os_type = str(os_raw)
                        except Exception:
                            os_type = "N/A"
                        
                        df_data.append({
                            "Name": getattr(vm, 'name', '-') or '-',
                            "Status": power_state,
                            "Resource Group": rg_name,
                            "Region": getattr(vm, 'location', '-') or '-',
                            "VM Size": getattr(getattr(vm, 'hardware_profile', None), 'vm_size', 'N/A'),
                            "OS Type": os_type
                        })
                    
                    progress_bar.empty()
                    status_text.empty()
                    
                    df = pd.DataFrame(df_data)
                    
                    # Search filter (optimized lowercase contains)
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        search_l = search.lower()
                        df = df[df['Name'].str.lower().str.contains(search_l, na=False)]
                    
                    st.success(f"Total: {len(df)} Virtual Machines")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    # Download buttons
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"virtual_machines_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Virtual Machines Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"virtual_machines_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No virtual machines found.")
            except Exception as e:
                st.error(f"Error fetching virtual machines: {str(e)}")
                st.error(traceback.format_exc())
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "🔒 Network Security Groups":
    st.markdown("## 🔒 Network Security Groups")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching NSGs..."):
            try:
                network_client = NetworkManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                nsgs = list(network_client.network_security_groups.list_all())
                
                if nsgs:
                    df_data = []
                    for nsg in nsgs:
                        rg_name = nsg.id.split('/resourceGroups/')[1].split('/')[0] if getattr(nsg, 'id', None) and '/resourceGroups/' in nsg.id else "Unknown"
                        df_data.append({
                            "Name": getattr(nsg, 'name', '-') or '-',
                            "Resource Group": rg_name,
                            "Location": getattr(nsg, 'location', '-') or '-'
                        })
                    
                    df = pd.DataFrame(df_data)
                    
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        search_l = search.lower()
                        df = df[df['Name'].str.lower().str.contains(search_l, na=False)]
                    
                    st.success(f"Total: {len(df)} Network Security Groups")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"nsgs_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Network Security Groups Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"nsgs_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No NSGs found.")
            except Exception as e:
                st.error(f"Error fetching NSGs: {str(e)}")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "🌐 App Services":
    st.markdown("## 🌐 App Services")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching app services..."):
            try:
                web_client = WebSiteManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                apps = list(web_client.web_apps.list())
                
                if apps:
                    df_data = []
                    for app in apps:
                        rg_name = app.id.split('/resourceGroups/')[1].split('/')[0] if getattr(app, 'id', None) and '/resourceGroups/' in app.id else "Unknown"
                        df_data.append({
                            "Name": getattr(app, 'name', '-') or '-',
                            "Resource Group": rg_name,
                            "Location": getattr(app, 'location', '-') or '-',
                            "State": getattr(app, 'state', 'N/A'),
                            "Default Hostname": getattr(app, 'default_host_name', 'N/A')
                        })
                    
                    df = pd.DataFrame(df_data)
                    
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        search_l = search.lower()
                        df = df[df['Name'].str.lower().str.contains(search_l, na=False)]
                    
                    st.success(f"Total: {len(df)} App Services")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"app_services_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "App Services Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"app_services_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No app services found.")
            except Exception as e:
                st.error(f"Error fetching app services: {str(e)}")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "💾 Storage Accounts":
    st.markdown("## 💾 Storage Accounts")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching storage accounts..."):
            try:
                storage_client = StorageManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                storage_accounts = list(storage_client.storage_accounts.list())
                
                if storage_accounts:
                    df_data = []
                    for sa in storage_accounts:
                        rg_name = sa.id.split('/resourceGroups/')[1].split('/')[0] if getattr(sa, 'id', None) and '/resourceGroups/' in sa.id else "Unknown"
                        df_data.append({
                            "Name": getattr(sa, 'name', '-') or '-',
                            "Resource Group": rg_name,
                            "Location": getattr(sa, 'location', '-') or '-',
                            "SKU": getattr(getattr(sa, 'sku', None), 'name', 'N/A'),
                            "Kind": str(getattr(sa, 'kind', 'N/A'))
                        })
                    
                    df = pd.DataFrame(df_data)
                    
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        search_l = search.lower()
                        df = df[df['Name'].str.lower().str.contains(search_l, na=False)]
                    
                    st.success(f"Total: {len(df)} Storage Accounts")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"storage_accounts_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Storage Accounts Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"storage_accounts_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No storage accounts found.")
            except Exception as e:
                st.error(f"Error fetching storage accounts: {str(e)}")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "🌍 Public IP Addresses":
    st.markdown("## 🌍 Public IP Addresses")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching public IPs..."):
            try:
                network_client = NetworkManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                public_ips = list(network_client.public_ip_addresses.list_all())
                
                if public_ips:
                    df_data = []
                    for ip in public_ips:
                        rg_name = ip.id.split('/resourceGroups/')[1].split('/')[0] if getattr(ip, 'id', None) and '/resourceGroups/' in ip.id else "Unknown"
                        df_data.append({
                            "IP Address": getattr(ip, 'ip_address', None) or "Not Assigned",
                            "Resource Group": rg_name,
                            "Location": getattr(ip, 'location', '-') or '-',
                            "SKU": getattr(getattr(ip, 'sku', None), 'name', 'Basic')
                        })
                    
                    df = pd.DataFrame(df_data)
                    
                    search = st.text_input("🔍 Filter by IP or name", "")
                    if search:
                        search_l = search.lower()
                        df = df[df.apply(lambda row: row.astype(str).str.lower().str.contains(search_l).any(), axis=1)]
                    
                    st.success(f"Total: {len(df)} Public IPs")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"public_ips_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Public IP Addresses Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"public_ips_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No public IPs found.")
            except Exception as e:
                st.error(f"Error fetching public IPs: {str(e)}")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "🚪 Application Gateways":
    st.markdown("## 🚪 Application Gateways")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching application gateways..."):
            try:
                network_client = NetworkManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                app_gws = list(network_client.application_gateways.list_all())
                
                if app_gws:
                    df_data = []
                    for agw in app_gws:
                        rg_name = agw.id.split('/resourceGroups/')[1].split('/')[0] if getattr(agw, 'id', None) and '/resourceGroups/' in agw.id else "Unknown"
                        
                        # Frontend IPs
                        frontend_ips = []
                        try:
                            if getattr(agw, 'frontend_ip_configurations', None):
                                for fi in agw.frontend_ip_configurations:
                                    priv = getattr(fi, 'private_ip_address', None)
                                    pub = getattr(fi, 'public_ip_address', None)
                                    name = getattr(fi, 'name', None)
                                    if priv:
                                        frontend_ips.append(priv)
                                    elif pub:
                                        frontend_ips.append("Public IP")
                                    elif name:
                                        frontend_ips.append(name)
                        except Exception:
                            pass
                        df_data.append({
                            "Name": getattr(agw, 'name', '-') or '-',
                            "SKU": getattr(getattr(agw, 'sku', None), 'name', 'N/A'),
                            "Resource Group": rg_name,
                            "Location": getattr(agw, 'location', '-') or '-',
                            "Operational State": getattr(agw, 'operational_state', 'N/A'),
                            "Health": getattr(agw, 'provisioning_state', 'N/A'),
                            "Frontend IPs": ", ".join(frontend_ips) if frontend_ips else "N/A"
                        })
                    
                    df = pd.DataFrame(df_data)
                    
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        search_l = search.lower()
                        df = df[df['Name'].str.lower().str.contains(search_l, na=False)]
                    
                    st.success(f"Total: {len(df)} Application Gateways")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"app_gateways_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Application Gateways Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"app_gateways_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No application gateways found.")
            except Exception as e:
                st.error(f"Error fetching application gateways: {str(e)}")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "🗄️ SQL Servers & Databases":
    st.markdown("## 🗄️ SQL Servers & Databases")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching SQL servers..."):
            try:
                sql_client = SqlManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                sql_servers = list(sql_client.servers.list())
                
                if sql_servers:
                    df_data = []
                    for server in sql_servers:
                        rg_name = server.id.split('/resourceGroups/')[1].split('/')[0] if getattr(server, 'id', None) and '/resourceGroups/' in server.id else "Unknown"
                        # Get databases safely
                        try:
                            if rg_name != "Unknown" and getattr(server, 'name', None):
                                databases = list(sql_client.databases.list_by_server(rg_name, server.name))
                                db_names = [getattr(db, 'name', None) for db in databases if getattr(db, 'name', None) and getattr(db, 'name', None) != 'master']
                            else:
                                db_names = []
                        except Exception:
                            db_names = []
                        df_data.append({
                            "Server Name": getattr(server, 'name', '-') or '-',
                            "Resource Group": rg_name,
                            "Location": getattr(server, 'location', '-') or '-',
                            "Databases": ", ".join(db_names) if db_names else "None"
                        })
                    
                    df = pd.DataFrame(df_data)
                    
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        search_l = search.lower()
                        df = df[df['Server Name'].str.lower().str.contains(search_l, na=False)]
                    
                    st.success(f"Total: {len(df)} SQL Servers")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"sql_servers_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "SQL Servers & Databases Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"sql_servers_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No SQL servers found.")
            except Exception as e:
                st.error(f"Error fetching SQL servers: {str(e)}")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "💰 Azure Advisor (Cost)":
    st.markdown("## 💰 Azure Advisor Recommendations (with Cost)")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching Advisor recommendations..."):
            try:
                advisor_client = AdvisorManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                recommendations = list(advisor_client.recommendations.list())
                
                if recommendations:
                    df_data = []
                    for rec in recommendations:
                        props = getattr(rec, 'properties', None)
                        short_desc = getattr(props, 'short_description', None)
                        extended = getattr(props, 'extended_properties', {}) if props else {}
                        
                        # Extract cost fields
                        estimated_savings = extended.get("AnnualSavingsAmount", "N/A") if isinstance(extended, dict) else "N/A"
                        currency = extended.get("Currency", extended.get("SavingsCurrency", "N/A")) if isinstance(extended, dict) else "N/A"
                        
                        df_data.append({
                            "Name": getattr(rec, 'name', 'N/A'),
                            "Category": getattr(rec, 'category', 'N/A'),
                            "Impact": getattr(rec, 'impact', 'N/A'),
                            "Risk": getattr(rec, 'risk', 'N/A'),
                            "Solution": getattr(short_desc, 'solution', 'N/A') if short_desc else 'N/A',
                            "Estimated Savings": estimated_savings,
                            "Currency": currency
                        })
                    
                    df = pd.DataFrame(df_data)
                    
                    search = st.text_input("🔍 Filter recommendations", "")
                    if search:
                        search_l = search.lower()
                        df = df[df.apply(lambda row: row.astype(str).str.lower().str.contains(search_l).any(), axis=1)]
                    
                    st.success(f"Total: {len(df)} Recommendations")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"advisor_recommendations_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Azure Advisor Recommendations Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"advisor_recommendations_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No Advisor recommendations found.")
            except Exception as e:
                st.error(f"Error fetching Advisor recommendations: {str(e)}")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "🔄 VM Backups":
    st.markdown("## 🔄 VM Backups")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching VM backups... This may take a while."):
            try:
                rg_client = ResourceManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                recovery_client = RecoveryServicesClient(st.session_state.credential, st.session_state.selected_subscription_id)
                
                resource_groups = list(rg_client.resource_groups.list())
                
                df_data = []
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                for rg_idx, rg in enumerate(resource_groups):
                    status_text.text(f"Scanning resource group {rg_idx+1}/{len(resource_groups)}: {rg.name}")
                    progress_bar.progress((rg_idx + 1) / len(resource_groups))
                    
                    try:
                        vaults = list(recovery_client.vaults.list_by_resource_group(rg.name))
                        
                        for vault in vaults:
                            try:
                                backup_client = RecoveryServicesBackupClient(st.session_state.credential, st.session_state.selected_subscription_id)
                                backup_items = list(backup_client.backup_protected_items.list(
                                    vault.name,
                                    rg.name,
                                    filter="backupManagementType eq 'AzureIaasVM'"
                                ))
                                
                                for item in backup_items:
                                    props = getattr(item, 'properties', None)
                                    df_data.append({
                                        "RSV Name": getattr(vault, 'name', 'N/A'),
                                        "Resource Group": rg.name,
                                        "VM Name": getattr(props, 'friendly_name', 'N/A') if props else 'N/A',
                                        "Status": getattr(props, 'protection_status', 'N/A') if props else 'N/A',
                                        "Last Backup": str(getattr(props, 'last_backup_time', 'N/A')) if props else 'N/A',
                                        "Policy": getattr(props, 'policy_name', 'N/A') if props else 'N/A'
                                    })
                            except Exception as vault_error:
                                continue
                    except Exception as rg_error:
                        continue
                
                progress_bar.empty()
                status_text.empty()
                
                if df_data:
                    df = pd.DataFrame(df_data)
                    
                    search = st.text_input("🔍 Filter by VM name", "")
                    if search:
                        search_l = search.lower()
                        df = df[df['VM Name'].str.lower().str.contains(search_l, na=False)]
                    
                    st.success(f"Total: {len(df)} VM Backups")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"vm_backups_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "VM Backups Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"vm_backups_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No VM backups found.")
            except Exception as e:
                st.error(f"Error fetching VM backups: {str(e)}")
                st.error(traceback.format_exc())
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "📊 Resource Graph Explorer":
    st.markdown("## 📊 Azure Resource Graph Explorer")
    
    if st.session_state.selected_subscription_id:
        # Predefined queries
        queries = {
            "Virtual Machines": "Resources | where type =~ 'microsoft.compute/virtualmachines' | project name, location, resourceGroup | limit 20",
            "Kubernetes Services": "Resources | where type =~ 'microsoft.containerservice/managedclusters' | project name, location, resourceGroup | limit 20",
            "App Services": "Resources | where type =~ 'microsoft.web/sites' | project name, location, resourceGroup | limit 20",
            "Public IPs": "Resources | where type =~ 'microsoft.network/publicipaddresses' | project name, location, resourceGroup, properties.ipAddress | limit 20",
            "VM Backups": "Resources | where type =~ 'microsoft.recoveryservices/vaults' | project name, location, resourceGroup | limit 20",
            "Application Gateways": "Resources\n| where type =~ 'microsoft.network/applicationgateways'\n| project name, sku=tostring(properties.sku.name), location, operationalState=tostring(properties.operationalState), resourceGroup\n| limit 20",
            "Custom Query": ""
        }
        
        query_type = st.selectbox("Select Resource Type", list(queries.keys()))
        
        query = st.text_area(
            "KQL Query",
            value=queries[query_type],
            height=150,
            help="Enter your Azure Resource Graph query in KQL syntax"
        )
        
        if st.button("🔍 Run Query", use_container_width=True):
            if query.strip():
                with st.spinner("Executing query..."):
                    try:
                        arg_client = ResourceGraphClient(st.session_state.credential)
                        query_request = QueryRequest(
                            subscriptions=[st.session_state.selected_subscription_id],
                            query=query
                        )
                        response = arg_client.resources(query_request)
                        
                        if response.data:
                            data_items = response.data if isinstance(response.data, list) else list(response.data)
                            df = pd.DataFrame(data_items)
                            
                            search = st.text_input("🔍 Filter results", "")
                            if search:
                                search_l = search.lower()
                                df = df[df.apply(lambda row: row.astype(str).str.lower().str.contains(search_l).any(), axis=1)]
                            
                            st.success(f"Query returned {len(df)} results")
                            st.dataframe(df, use_container_width=True, height=500)
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                csv = df.to_csv(index=False).encode('utf-8')
                                st.download_button(
                                    label="📥 Download CSV",
                                    data=csv,
                                    file_name=f"arg_query_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                    mime="text/csv",
                                    use_container_width=True
                                )
                            with col2:
                                pdf_buffer = generate_pdf_report(df, "Azure Resource Graph Query Results")
                                st.download_button(
                                    label="📥 Download PDF",
                                    data=pdf_buffer,
                                    file_name=f"arg_query_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                                    mime="application/pdf",
                                    use_container_width=True
                                )
                        else:
                            st.info("Query returned no results.")
                    except Exception as e:
                        st.error(f"Error executing query: {str(e)}")
                        st.error(traceback.format_exc())
            else:
                st.warning("Please enter a query.")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "🚨 Azure Monitor Alerts":
    st.markdown("## 🚨 Azure Monitor Alerts")
    
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching Azure Monitor alerts..."):
            try:
                monitor_client = MonitorManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                
                utc_now = datetime.datetime.now(timezone.utc)
                time_filter = f"eventTimestamp ge '{(utc_now - timedelta(days=7)).isoformat()}'"
                
                activity_logs = list(monitor_client.activity_logs.list(filter=time_filter))
                
                if activity_logs:
                    df_data = []
                    resource_ids = set()
                    
                    for log in activity_logs:
                        category = getattr(log, "category", None)
                        if category and getattr(category, "value", None) not in ["Administrative", "ServiceHealth"]:
                            continue
                        
                        def safe_str(val):
                            if val is None:
                                return "-"
                            if hasattr(val, "localized_value"):
                                return str(val.localized_value)
                            if hasattr(val, "value"):
                                return str(val.value)
                            return str(val)
                        
                        resource_id = safe_str(getattr(log, "resource_id", None))
                        if resource_id.startswith("/subscriptions/"):
                            resource_ids.add(resource_id)
                        
                        df_data.append({
                            "Operation Name": safe_str(getattr(log, "operation_name", None)),
                            "Severity": safe_str(getattr(log, "level", None)),
                            "Status": safe_str(getattr(log, "status", None)),
                            "Resource ID": resource_id,
                            "Fired Time": safe_str(getattr(log, "event_timestamp", None)),
                            "Sub Status": safe_str(getattr(log, "sub_status", None))
                        })
                    
                    df = pd.DataFrame(df_data)
                    
                    search = st.text_input("🔍 Filter alerts", "")
                    if search:
                        search_l = search.lower()
                        df = df[df.apply(lambda row: row.astype(str).str.lower().str.contains(search_l).any(), axis=1)]
                    
                    st.success(f"Total: {len(df)} Alerts (Last 7 days)")
                    
                    if resource_ids:
                        with st.expander("📋 Resource IDs Found (Click to copy)"):
                            for rid in sorted(resource_ids):
                                st.code(rid, language=None)
                    
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button(
                            label="📥 Download CSV",
                            data=csv,
                            file_name=f"monitor_alerts_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                            mime="text/csv",
                            use_container_width=True
                        )
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Azure Monitor Alerts Report")
                        st.download_button(
                            label="📥 Download PDF",
                            data=pdf_buffer,
                            file_name=f"monitor_alerts_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                            mime="application/pdf",
                            use_container_width=True
                        )
                else:
                    st.info("No alerts found in the last 7 days.")
            except Exception as e:
                st.error(f"Error fetching alerts: {str(e)}")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "📈 Azure Monitor Metrics":
    st.markdown("## 📈 Azure Monitor Metrics")
    
    if st.session_state.selected_subscription_id:
        st.info("Enter a Resource ID to fetch metrics. You can find Resource IDs in the Azure Monitor Alerts view.")
        
        resource_id = st.text_input(
            "Resource ID",
            placeholder="/subscriptions/{subscription-id}/resourceGroups/{resource-group}/providers/{provider}/{resource-type}/{resource-name}",
            help="Full Azure Resource ID"
        )
        
        metric_names = [
            "Percentage CPU",
            "Network In Total",
            "Network Out Total",
            "Disk Read Bytes",
            "Disk Write Bytes",
            "Available Memory Bytes"
        ]
        
        metric_name = st.selectbox("Select Metric", metric_names)
        custom_metric = st.text_input("Or enter custom metric name", "")
        
        selected_metric = custom_metric if custom_metric else metric_name
        
        if st.button("📊 Get Metrics", use_container_width=True):
            if resource_id and resource_id.startswith("/subscriptions/"):
                with st.spinner("Fetching metrics..."):
                    try:
                        monitor_client = MonitorManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                        metrics_data = monitor_client.metrics.list(
                            resource_id,
                            timespan=None,
                            interval=None,
                            metricnames=selected_metric
                        )
                        
                        df_data = []
                        for item in metrics_data.value:
                            unit = getattr(item, "unit", "-")
                            for timeserie in getattr(item, 'timeseries', []) or []:
                                for data in getattr(timeserie, 'data', []) or []:
                                    df_data.append({
                                        "Time": str(getattr(data, "time_stamp", "-")),
                                        "Average": getattr(data, "average", "-"),
                                        "Minimum": getattr(data, "minimum", "-"),
                                        "Maximum": getattr(data, "maximum", "-"),
                                        "Total": getattr(data, "total", "-"),
                                        "Count": getattr(data, "count", "-"),
                                        "Unit": unit
                                    })
                        
                        if df_data:
                            df = pd.DataFrame(df_data)
                            
                            search = st.text_input("🔍 Filter metrics", "")
                            if search:
                                search_l = search.lower()
                                df = df[df.apply(lambda row: row.astype(str).str.lower().str.contains(search_l).any(), axis=1)]
                            
                            st.success(f"Retrieved {len(df)} metric data points")
                            st.dataframe(df, use_container_width=True, height=500)
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                csv = df.to_csv(index=False).encode('utf-8')
                                st.download_button(
                                    label="📥 Download CSV",
                                    data=csv,
                                    file_name=f"metrics_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                    mime="text/csv",
                                    use_container_width=True
                                )
                            with col2:
                                pdf_buffer = generate_pdf_report(df, f"Azure Monitor Metrics - {selected_metric}")
                                st.download_button(
                                    label="📥 Download PDF",
                                    data=pdf_buffer,
                                    file_name=f"metrics_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                                    mime="application/pdf",
                                    use_container_width=True
                                )
                        else:
                            st.info("No metric data found.")
                    except Exception as e:
                        st.error(f"Error fetching metrics: {str(e)}")
            else:
                st.warning("Please enter a valid Resource ID starting with /subscriptions/")
    else:
        st.warning("Please select a subscription from the sidebar.")

elif menu_option == "📖 Technical Documentation":
    st.markdown("## 📖 Technical SOP & Documentation")
    
    st.markdown("""
    ### Azure Inventory Utility - Web Version
    
    A fast, friendly web dashboard to discover, export and monitor your entire Azure estate — VMs, resource groups, 
    backups, app services, gateways, public IPs, SQL, Advisor recommendations and more. Built for cloud engineers, 
    support teams and architects who want instant visibility without jumping between portals.
    
    ---
    
    ### Short Elevator Pitch
    
    See your Azure subscriptions at a glance, run KQL queries, fetch live operational state (status, backup health), 
    and download polished CSV/PDF reports — all from a modern web interface. Designed to be secure (uses Azure SDK auth), 
    fast, and export-friendly for audits and reports.
    
    ---
    
    ### Key Features (Quick Bullets)
    
    - ✅ One-click Azure login (Device code flow) and subscription selector
    - ✅ List and export: Resource Groups, Virtual Machines, NSGs, App Services, Storage Accounts, Public IPs, Application Gateways, SQL Servers & Databases
    - ✅ Dedicated VM Backups view that enumerates Recovery Services Vaults and shows protection status, last backup time and policy
    - ✅ Azure Resource Graph (KQL) explorer with editable queries, run button, and CSV/PDF export
    - ✅ Table search/filter across all results, smooth progress bar for long jobs, and downloadable PDF/CSV reports
    
    ---
    
    ### How to Use (Step-by-Step)
    
    #### 1. Connect to Azure
    Click "Connect to Azure" in the sidebar, enter your Tenant ID, and follow the device authentication flow. 
    The app uses Azure's DeviceCodeCredential (no secrets stored). After successful login the app fetches 
    subscriptions and populates the subscription dropdown.
    
    #### 2. Select Subscription
    Use the subscription dropdown to choose which subscription to query.
    
    #### 3. Pick a Function
    Use the navigation menu to select: Resource Groups, VMs, NSGs, App Services, Storage Accounts, Public IPs, 
    Application Gateways, SQL servers, Azure Advisor recommendations, or VM Backups. Each loads a table in the main canvas.
    
    #### 4. Filter and Find
    Type into the search box to filter the visible table in real time.
    
    #### 5. Export
    Click "Download CSV" or "Download PDF" on any table to save reports. Filenames include timestamps 
    (e.g., `azure_inventory_vm_report_YYYYMMDD_HHMMSS`). PDF output includes branded header/footer.
    
    #### 6. Logout
    Click "Logout from Azure" to clear credentials and reset the UI.
    
    ---
    
    ### Authentication & Security (Detailed)
    
    The app authenticates with Azure using **DeviceCodeCredential** from the Azure Identity SDK and requires a 
    Tenant ID to start the login flow. Tokens are obtained for `https://management.azure.com/.default`. 
    
    This is the recommended approach for interactive web apps. After auth, the app uses Azure SDK clients 
    (ComputeManagementClient, NetworkManagementClient, RecoveryServicesBackupClient, ResourceGraphClient, etc.) 
    to make read-only calls to Azure Resource Manager.
    
    Live operational data (like VM power state, Application Gateway health, or last backup time) is fetched via 
    SDK calls rather than ARG queries.
    
    ---
    
    ### Detailed Function Reference
    
    #### 🏠 Dashboard
    Quick overview with metrics showing total counts for Resource Groups, VMs, Storage Accounts, and Public IPs.
    
    #### 📁 Resource Groups
    Lists all resource groups with Name, Location, and ID. Supports search filter and CSV/PDF export.
    
    #### 💻 Virtual Machines
    Lists all VMs with live power state (Running/Stopped/etc.), Resource Group, Region, VM Size, and OS Type.
    
    #### 🔒 Network Security Groups
    Lists all NSGs with Name, Resource Group, and Location.
    
    #### 🌐 App Services
    Lists all App Services with Name, Resource Group, Location, State, and Default Hostname.
    
    #### 💾 Storage Accounts
    Lists all storage accounts with Name, Resource Group, Location, SKU, and Kind.
    
    #### 🌍 Public IP Addresses
    Lists all public IPs with IP Address, Resource Group, Location, and SKU.
    
    #### 🚪 Application Gateways
    Lists all Application Gateways with Name, SKU, Resource Group, Location, Operational State, Health, and Frontend IPs.
    
    #### 🗄️ SQL Servers & Databases
    Lists all SQL servers and their associated databases.
    
    #### 💰 Azure Advisor (Cost)
    Lists Advisor recommendations with cost savings estimates where available.
    
    #### 🔄 VM Backups
    Enumerates Recovery Services Vaults and lists VM backup items with protection status, last backup time, and policy.
    
    #### 📊 Resource Graph Explorer
    Execute custom KQL queries against Azure Resource Graph with predefined templates.
    
    #### 🚨 Azure Monitor Alerts
    Shows activity log alerts from the last 7 days with severity, status, and resource IDs.
    
    #### 📈 Azure Monitor Metrics
    Fetch metrics for a specific resource by providing its Resource ID.
    
    ---
    
    ### UI & UX Details
    
    - **Header/Footer**: Google-themed gradient banners with branding
    - **Sidebar**: Navigation menu and authentication controls
    - **Main Content**: Responsive tables with search/filter and export options
    - **Progress Indicators**: Smooth progress bars for long-running operations
    - **Color Scheme**: Google color palette (Blue, Red, Yellow, Green)
    
    ---
    
    ### Exports & PDFs
    
    Every data table has CSV and PDF export buttons. CSV files are UTF-8 encoded; PDFs include branded headers, 
    footers, and table styling with ReportLab.
    
    ---
    
    ### Searching & Filtering
    
    The search box filters any visible table in real time by checking every displayed cell for a case-insensitive match.
    
    ---
    
    ### Recent Updates & Rationale
    
    - **Web Interface**: Converted from Tkinter desktop app to Streamlit web app for accessibility
    - **VM Backups**: Now enumerates all Recovery Services Vaults and lists VM-level backup status
    - **Application Gateways**: Shows SKU, operational state, and frontend/backend details
    - **Search, export, and progress display improvements** for smoother audits
    
    ---
    
    ### Architecture Diagram
    
    ```
    User → Web Browser → Streamlit App → Azure DeviceCode Auth
                                      ↓
                              Azure Management APIs
                                      ↓
                        SDK Clients (Compute, Network, etc.)
                                      ↓
                              Data Tables & Export
    ```
    
    ---
    
    ### Support & Contact
    
    **© Azure Inventory Utility**  
    Built by **Arunim Pandey**  
    Version **3.0.0 (Web)**  
    Support: **arunimpandey2903@hotmail.com**  
    Date: **January 2026**
    """)

# Footer
st.markdown('<div class="main-footer">© Azure Inventory Utility | Built by Arunim Pandey | Version 3.0.0 (Web) | Support: arunimpandey2903@hotmail.com | January 2026</div>', unsafe_allow_html=True)
