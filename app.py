"""
Azure Inventory Utility - Web Application
Modern web interface to discover, export and monitor your entire Azure estate
Built with Streamlit for fast, interactive cloud resource management

Version: 3.0.0 (Web)
Author: Arunim Pandey
Support: arunimpandey2903@hotmail.com
"""

import streamlit as st
from azure.identity import DefaultAzureCredential, InteractiveBrowserCredential, CredentialUnavailableError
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

# Helper function to safely extract resource group name from Azure resource ID
def get_resource_group_from_id(resource_id):
    """Extract resource group name from Azure resource ID"""
    if not resource_id or not isinstance(resource_id, str):
        return "Unknown"
    if '/resourceGroups/' not in resource_id:
        return "Unknown"
    try:
        return resource_id.split('/resourceGroups/')[1].split('/')[0]
    except (IndexError, AttributeError):
        return "Unknown"

# Helper function to generate PDF reports
def generate_pdf_report(df, title):
    """Generate a branded PDF report from a DataFrame"""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    data = [df.columns.tolist()] + df.values.tolist()
    pdf_table = PDFTable(data)
    pdf_table.setStyle(TableStyle([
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
    title_para = Paragraph(f"<b>{title}</b>", styles["Title"])
    elements.append(title_para)
    elements.append(Spacer(1, 12))
    date_para = Paragraph(f"Generated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles["Normal"])
    elements.append(date_para)
    elements.append(Spacer(1, 12))
    elements.append(pdf_table)
    elements.append(Spacer(1, 12))
    footer_para = Paragraph(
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
    st.markdown("### 🔐 Azure Authentication")
    
    if not st.session_state.authenticated:
        st.info("Choose your preferred authentication method below")
        
        # Detect Azure CLI
        import subprocess
        cli_available = False
        try:
            result = subprocess.run(["az", "account", "show"], capture_output=True, text=True)
            cli_available = (result.returncode == 0)
        except Exception:
            cli_available = False
        
        default_index = 0 if cli_available else 1
        auth_method = st.radio(
            "Authentication Method",
            ["Azure CLI (Recommended)", "Interactive Browser", "Environment Variables"],
            index=default_index,
        )
        
        tenant_id_input = None
        if auth_method == "Interactive Browser":
            tenant_id_input = st.text_input("Tenant ID (Directory ID)", help="Enter your Azure Tenant ID, then click Connect")
        
        if st.button("🔑 Connect to Azure", use_container_width=True):
            with st.spinner("Authenticating with Azure..."):
                try:
                    if auth_method == "Azure CLI (Recommended)":
                        from azure.identity import AzureCliCredential
                        credential = AzureCliCredential()
                        credential.get_token("https://management.azure.com/.default")
                    elif auth_method == "Interactive Browser":
                        kwargs = {"redirect_uri": "http://localhost:8400"}
                        if tenant_id_input:
                            kwargs["tenant_id"] = tenant_id_input.strip()
                        credential = InteractiveBrowserCredential(**kwargs)
                        credential.get_token("https://management.azure.com/.default")
                    else:
                        credential = DefaultAzureCredential()
                        credential.get_token("https://management.azure.com/.default")
                      # List subscriptions
                    sub_client = SubscriptionClient(credential)
                    subs = list(sub_client.subscriptions.list())
                    if not subs and auth_method == "Interactive Browser":
                        # Try tenants discovery
                        try:
                            tenants = list(sub_client.tenants.list())
                        except Exception:
                            tenants = []
                        for t in tenants:
                            t_id = getattr(t, 'tenant_id', None) or getattr(t, 'id', None)
                            if not t_id:
                                continue
                            try:
                                cred_t = InteractiveBrowserCredential(tenant_id=t_id, redirect_uri="http://localhost:8400")
                                subs_t = list(SubscriptionClient(cred_t).subscriptions.list())
                                if subs_t:
                                    subs.extend(subs_t)
                                    credential = cred_t
                                    break
                            except Exception:
                                continue
                    
                    if subs:
                        st.session_state.credential = credential
                        st.session_state.subscriptions = subs
                        st.session_state.authenticated = True
                        st.session_state.selected_subscription_id = subs[0].subscription_id
                        st.session_state.selected_subscription_name = subs[0].display_name
                        st.success(f"Connected. Found {len(subs)} subscription(s)")
                        st.rerun()
                    else:
                        st.error("No subscriptions found. Verify tenant and permissions.")
                        if auth_method == "Interactive Browser":
                            st.info("Tip: Enter correct Tenant ID above and try again.")
                except Exception as e:
                    st.error(f"Authentication failed: {str(e)}")
    else:
        st.success(f"Authenticated as {st.session_state.user_email}")
        st.markdown("### 📋 Resource Management")
        st.markdown("**Select Function:**")
        
        # Define all function options
        functions = [
            ("🏠 Dashboard", "dashboard"),
            ("📁 Resource Groups", "resource_groups"),
            ("💻 Virtual Machines", "virtual_machines"),
            ("🔒 Network Security Groups", "network_security_groups"),
            ("🌐 App Services", "app_services"),
            ("💾 Storage Accounts", "storage_accounts"),
            ("🌍 Public IP Addresses", "public_ip_addresses"),
            ("🚪 Application Gateways", "application_gateways"),
            ("🗄️ SQL Servers & Databases", "sql_servers"),
            ("💰 Azure Advisor (Cost)", "azure_advisor"),
            ("🔄 VM Backups", "vm_backups"),
            ("📊 Resource Graph Explorer", "resource_graph"),
            ("🚨 Azure Monitor Alerts", "monitor_alerts"),
            ("📈 Azure Monitor Metrics", "monitor_metrics"),
            ("📖 Technical Documentation", "technical_docs")
        ]
        
        # Create function buttons with visual feedback for active button
        for func_label, func_id in functions:
            is_active = st.session_state.get('menu_option', "🏠 Dashboard") == func_label
            button_type = "primary" if is_active else "secondary"
            
            if st.button(
                func_label,
                key=f"btn_{func_id}",
                use_container_width=True,
                type=button_type
            ):
                st.session_state.menu_option = func_label
                st.rerun()

# Ensure a safe default for menu_option outside the sidebar
if not st.session_state.get('authenticated'):
    menu_option = "🏠 Dashboard"
else:
    menu_option = st.session_state.get('menu_option', "🏠 Dashboard")

# Main content area
if not st.session_state.authenticated:
    st.markdown("## Welcome to Azure Inventory Utility! 👋")
    st.info("Please authenticate from the sidebar to begin exploring your Azure resources.")

elif menu_option == "🏠 Dashboard":
    st.markdown("## 📊 Azure Dashboard")
    if st.session_state.selected_subscription_id:
        st.info(f"**Subscription:** {st.session_state.selected_subscription_name}")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            try:
                rg_client = ResourceManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                rg_count = len(list(rg_client.resource_groups.list()))
                st.metric("Resource Groups", rg_count)
            except:
                st.metric("Resource Groups", "Error")
        with col2:
            try:
                compute_client = ComputeManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                vm_count = len(list(compute_client.virtual_machines.list_all()))
                st.metric("Virtual Machines", vm_count)
            except:
                st.metric("Virtual Machines", "Error")
        with col3:
            try:
                storage_client = StorageManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                storage_count = len(list(storage_client.storage_accounts.list()))
                st.metric("Storage Accounts", storage_count)
            except:
                st.metric("Storage Accounts", "Error")
        with col4:
            try:
                network_client = NetworkManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                ip_count = len(list(network_client.public_ip_addresses.list_all()))
                st.metric("Public IPs", ip_count)
            except:
                st.metric("Public IPs", "Error")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "📁 Resource Groups":
    st.markdown("## 📁 Resource Groups")
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching resource groups..."):
            try:
                rg_client = ResourceManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                resource_groups = list(rg_client.resource_groups.list())
                if resource_groups:
                    df_data = [{"Name": rg.name, "Location": rg.location, "ID": rg.id} for rg in resource_groups]
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        df = df[df['Name'].str.lower().str.contains(search.lower(), na=False)]
                    st.success(f"Total: {len(df)} Resource Groups")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"resource_groups_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Resource Groups Report")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"resource_groups_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No resource groups found.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "💻 Virtual Machines":
    st.markdown("## 💻 Virtual Machines")
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching virtual machines..."):
            try:
                compute_client = ComputeManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                try:
                    vms = list(compute_client.virtual_machines.list_all(expand='instanceView'))
                except:
                    vms = list(compute_client.virtual_machines.list_all())
                if vms:
                    df_data = []
                    for vm in vms:
                        rg_name = get_resource_group_from_id(getattr(vm, 'id', None))
                        power_state = "Unknown"
                        try:
                            iv = getattr(vm, 'instance_view', None)
                            for status in (getattr(iv, 'statuses', None) or []):
                                code = getattr(status, 'code', None)
                                if code and str(code).startswith('PowerState/'):
                                    power_state = str(code).split('/')[-1]
                                    break
                        except:
                            pass
                        os_type = "N/A"
                        try:
                            sp = getattr(vm, 'storage_profile', None)
                            os_type = str(getattr(getattr(sp, 'os_disk', None), 'os_type', 'N/A')) if sp else "N/A"
                        except:
                            pass
                        df_data.append({"Name": getattr(vm, 'name', '-'), "Status": power_state, "Resource Group": rg_name, "Region": getattr(vm, 'location', '-'), "VM Size": getattr(getattr(vm, 'hardware_profile', None), 'vm_size', 'N/A'), "OS Type": os_type})
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        df = df[df['Name'].str.lower().str.contains(search.lower(), na=False)]
                    st.success(f"Total: {len(df)} Virtual Machines")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"virtual_machines_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Virtual Machines Report")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"virtual_machines_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No virtual machines found.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "🔒 Network Security Groups":
    st.markdown("## 🔒 Network Security Groups")
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching network security groups..."):
            try:
                network_client = NetworkManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                nsgs = list(network_client.network_security_groups.list_all())
                if nsgs:
                    df_data = []
                    for nsg in nsgs:
                        rg_name = get_resource_group_from_id(getattr(nsg, 'id', None))
                        rule_count = len(getattr(nsg, 'security_rules', []))
                        df_data.append({"Name": getattr(nsg, 'name', '-'), "Resource Group": rg_name, "Location": getattr(nsg, 'location', '-'), "Rules Count": rule_count, "ID": getattr(nsg, 'id', '-')})
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        df = df[df['Name'].str.lower().str.contains(search.lower(), na=False)]
                    st.success(f"Total: {len(df)} Network Security Groups")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"nsgs_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Network Security Groups Report")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"nsgs_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No network security groups found.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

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
                        rg_name = get_resource_group_from_id(getattr(app, 'id', None))
                        df_data.append({"Name": getattr(app, 'name', '-'), "Resource Group": rg_name, "Location": getattr(app, 'location', '-'), "State": getattr(app, 'state', 'Unknown'), "Default Hostname": getattr(app, 'default_host_name', 'N/A'), "Kind": getattr(app, 'kind', 'N/A')})
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        df = df[df['Name'].str.lower().str.contains(search.lower(), na=False)]
                    st.success(f"Total: {len(df)} App Services")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"app_services_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "App Services Report")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"app_services_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No app services found.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "💾 Storage Accounts":
    st.markdown("## 💾 Storage Accounts")
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching storage accounts..."):
            try:
                storage_client = StorageManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                accounts = list(storage_client.storage_accounts.list())
                if accounts:
                    df_data = []
                    for acc in accounts:
                        rg_name = get_resource_group_from_id(getattr(acc, 'id', None))
                        sku_name = getattr(getattr(acc, 'sku', None), 'name', 'Unknown')
                        df_data.append({"Name": getattr(acc, 'name', '-'), "Resource Group": rg_name, "Location": getattr(acc, 'location', '-'), "SKU": sku_name, "Kind": getattr(acc, 'kind', 'Unknown'), "Access Tier": getattr(acc, 'access_tier', 'N/A')})
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        df = df[df['Name'].str.lower().str.contains(search.lower(), na=False)]
                    st.success(f"Total: {len(df)} Storage Accounts")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"storage_accounts_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Storage Accounts Report")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"storage_accounts_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No storage accounts found.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "🌍 Public IP Addresses":
    st.markdown("## 🌍 Public IP Addresses")
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching public IP addresses..."):
            try:
                network_client = NetworkManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                pips = list(network_client.public_ip_addresses.list_all())
                if pips:
                    df_data = []
                    for pip in pips:
                        rg_name = get_resource_group_from_id(getattr(pip, 'id', None))
                        ip_addr = getattr(pip, 'ip_address', None) or "Not assigned"
                        sku_name = getattr(getattr(pip, 'sku', None), 'name', 'Unknown')
                        df_data.append({"Name": getattr(pip, 'name', '-'), "Resource Group": rg_name, "Location": getattr(pip, 'location', '-'), "IP Address": ip_addr, "Allocation": getattr(pip, 'public_ip_allocation_method', 'Unknown'), "SKU": sku_name})
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        df = df[df['Name'].str.lower().str.contains(search.lower(), na=False)]
                    st.success(f"Total: {len(df)} Public IP Addresses")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"public_ips_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Public IP Addresses Report")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"public_ips_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No public IP addresses found.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "🚪 Application Gateways":
    st.markdown("## 🚪 Application Gateways")
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching application gateways..."):
            try:
                network_client = NetworkManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                gateways = list(network_client.application_gateways.list_all())
                if gateways:
                    df_data = []
                    for gw in gateways:
                        rg_name = get_resource_group_from_id(getattr(gw, 'id', None))
                        tier = getattr(getattr(gw, 'sku', None), 'tier', 'Unknown')
                        capacity = getattr(getattr(gw, 'sku', None), 'capacity', 'Unknown')
                        df_data.append({"Name": getattr(gw, 'name', '-'), "Resource Group": rg_name, "Location": getattr(gw, 'location', '-'), "Operational State": getattr(gw, 'operational_state', 'Unknown'), "Tier": tier, "Capacity": capacity})
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        df = df[df['Name'].str.lower().str.contains(search.lower(), na=False)]
                    st.success(f"Total: {len(df)} Application Gateways")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"app_gateways_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Application Gateways Report")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"app_gateways_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No application gateways found.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "🗄️ SQL Servers & Databases":
    st.markdown("## 🗄️ SQL Servers & Databases")
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching SQL servers..."):
            try:
                sql_client = SqlManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                servers = list(sql_client.servers.list())
                if servers:
                    df_data = []
                    for srv in servers:
                        rg_name = get_resource_group_from_id(getattr(srv, 'id', None))
                        db_count = 0
                        try:
                            if rg_name != "Unknown" and hasattr(srv, 'name') and srv.name:
                                dbs = list(sql_client.databases.list_by_server(rg_name, srv.name))
                                db_count = len([d for d in dbs if d.name != 'master'])
                        except:
                            db_count = 0
                        df_data.append({"Server Name": getattr(srv, 'name', '-'), "Resource Group": rg_name, "Location": getattr(srv, 'location', '-'), "Version": getattr(srv, 'version', 'Unknown'), "State": getattr(srv, 'state', 'Unknown'), "Databases": db_count})
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter by name", "")
                    if search:
                        df = df[df['Server Name'].str.lower().str.contains(search.lower(), na=False)]
                    st.success(f"Total: {len(df)} SQL Servers")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"sql_servers_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "SQL Servers Report")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"sql_servers_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No SQL servers found.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "💰 Azure Advisor (Cost)":
    st.markdown("## 💰 Azure Advisor (Cost Recommendations)")
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching cost recommendations..."):
            try:
                advisor_client = AdvisorManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                recommendations = list(advisor_client.recommendations.list(filter="Category eq 'Cost'"))
                if recommendations:
                    df_data = []
                    for rec in recommendations:
                        short_desc = getattr(getattr(rec, 'short_description', None), 'problem', 'N/A')
                        df_data.append({"Name": getattr(rec, 'name', 'N/A'), "Impact": getattr(rec, 'impact', 'Unknown'), "Category": getattr(rec, 'category', 'Cost'), "Risk": getattr(rec, 'risk', 'Unknown'), "Short Description": short_desc})
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter recommendations", "")
                    if search:
                        df = df[df.apply(lambda row: row.astype(str).str.contains(search, case=False).any(), axis=1)]
                    st.success(f"Total: {len(df)} Cost Recommendations")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"advisor_cost_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Azure Advisor Cost Recommendations")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"advisor_cost_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No cost recommendations found.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "🔄 VM Backups":
    st.markdown("## 🔄 VM Backups")
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching backup vaults..."):
            try:
                recovery_client = RecoveryServicesClient(st.session_state.credential, st.session_state.selected_subscription_id)
                vaults = list(recovery_client.vaults.list_by_subscription_id())
                if vaults:
                    df_data = []
                    for vault in vaults:
                        rg_name = get_resource_group_from_id(getattr(vault, 'id', None))
                        df_data.append({"Vault Name": getattr(vault, 'name', '-'), "Resource Group": rg_name, "Location": getattr(vault, 'location', '-'), "Type": getattr(vault, 'type', 'Unknown'), "ID": getattr(vault, 'id', '-')})
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter by vault name", "")
                    if search:
                        df = df[df['Vault Name'].str.lower().str.contains(search.lower(), na=False)]
                    st.success(f"Total: {len(df)} Backup Vaults")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"vm_backups_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "VM Backup Vaults Report")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"vm_backups_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No backup vaults found.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "📊 Resource Graph Explorer":
    st.markdown("## 📊 Resource Graph Explorer")
    st.write("Query your Azure resources using KQL (Kusto Query Language)")
    
    predefined_queries = {
        "All Resources": "Resources | project name, type, location, resourceGroup",
        "All VMs": "Resources | where type =~ 'Microsoft.Compute/virtualMachines' | project name, location, resourceGroup",
        "All Storage Accounts": "Resources | where type =~ 'Microsoft.Storage/storageAccounts' | project name, location, resourceGroup, sku.name",
        "Resources by Type": "Resources | summarize count() by type | order by count_ desc"
    }
    
    query_choice = st.selectbox("Select Predefined Query", ["Custom"] + list(predefined_queries.keys()))
    
    if query_choice == "Custom":
        query = st.text_area("Enter KQL Query", "Resources | limit 10", height=150)
    else:
        query = predefined_queries[query_choice]
        st.code(query, language="sql")
    
    if st.button("🔍 Execute Query"):
        if st.session_state.selected_subscription_id:
            try:
                graph_client = ResourceGraphClient(st.session_state.credential)
                request = QueryRequest(subscriptions=[st.session_state.selected_subscription_id], query=query)
                response = graph_client.resources(request)
                
                if response.data:
                    df = pd.DataFrame(list(response.data))
                    st.success(f"Query returned {len(df)} rows")
                    st.dataframe(df, use_container_width=True, height=500)
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"resource_graph_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Resource Graph Query Results")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"resource_graph_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No results returned from query.")
            except Exception as e:
                st.error(f"Query error: {str(e)}")
        else:
            st.warning("Please select a subscription.")

elif menu_option == "🚨 Azure Monitor Alerts":
    st.markdown("## 🚨 Azure Monitor Alerts")
    st.write("Activity log events from the last 7 days")
    if st.session_state.selected_subscription_id:
        with st.spinner("Fetching activity logs..."):
            try:
                monitor_client = MonitorManagementClient(st.session_state.credential, st.session_state.selected_subscription_id)
                
                end_time = datetime.datetime.now(timezone.utc)
                start_time = end_time - timedelta(days=7)
                filter_str = f"eventTimestamp ge '{start_time.isoformat()}' and eventTimestamp le '{end_time.isoformat()}'"
                
                events = list(monitor_client.activity_logs.list(filter=filter_str, select="eventName,operationName,status,eventTimestamp,resourceGroupName"))
                
                if events:
                    df_data = []
                    for evt in events[:100]:  # Limit to 100 events for performance
                        event_name = getattr(getattr(evt, 'event_name', None), 'localized_value', 'N/A')
                        operation_name = getattr(getattr(evt, 'operation_name', None), 'localized_value', 'N/A')
                        status = getattr(getattr(evt, 'status', None), 'localized_value', 'N/A')
                        timestamp = getattr(evt, 'event_timestamp', None)
                        timestamp_str = timestamp.strftime('%Y-%m-%d %H:%M:%S') if timestamp else 'N/A'
                        df_data.append({"Event Name": event_name, "Operation": operation_name, "Status": status, "Timestamp": timestamp_str, "Resource Group": getattr(evt, 'resource_group_name', 'N/A')})
                    df = pd.DataFrame(df_data)
                    search = st.text_input("🔍 Filter events", "")
                    if search:
                        df = df[df.apply(lambda row: row.astype(str).str.contains(search, case=False).any(), axis=1)]
                    st.success(f"Total: {len(df)} Activity Log Events (Last 7 Days, Limited to 100)")
                    st.dataframe(df, use_container_width=True, height=500)
                    col1, col2 = st.columns(2)
                    with col1:
                        csv = df.to_csv(index=False).encode('utf-8')
                        st.download_button("📥 Download CSV", data=csv, file_name=f"activity_logs_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                    with col2:
                        pdf_buffer = generate_pdf_report(df, "Azure Activity Logs (Last 7 Days)")
                        st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"activity_logs_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                else:
                    st.info("No activity log events found in the last 7 days.")
            except Exception as e:
                st.error(f"Error: {str(e)}")
    else:
        st.warning("Please select a subscription.")

elif menu_option == "📈 Azure Monitor Metrics":
    st.markdown("## 📈 Azure Monitor Metrics")
    st.write("Query metrics for a specific resource")
    
    resource_id = st.text_input("Resource ID", placeholder="/subscriptions/{sub}/resourceGroups/{rg}/providers/Microsoft.Compute/virtualMachines/{vm-name}")
    metric_name = st.text_input("Metric Name", value="Percentage CPU", placeholder="e.g., Percentage CPU, Network In")
    
    if st.button("📊 Fetch Metrics"):
        if not resource_id:
            st.warning("Please enter a Resource ID")
        else:
            try:
                cred = st.session_state.credential
                parts = resource_id.split('/')
                sub_from_id = parts[2] if len(parts) > 2 else st.session_state.selected_subscription_id
                if not sub_from_id:
                    sub_from_id = st.session_state.selected_subscription_id
                
                monitor_client = MonitorManagementClient(cred, str(sub_from_id))
                
                end_time = datetime.datetime.now(timezone.utc)
                start_time = end_time - timedelta(hours=24)
                
                metrics = monitor_client.metrics.list(
                    resource_id,
                    timespan=f"{start_time.isoformat()}/{end_time.isoformat()}",
                    interval='PT1H',
                    metricnames=metric_name,
                    aggregation='Average'
                )
                
                found = False
                for metric in metrics.value:
                    if metric.timeseries:
                        data = []
                        for ts in metric.timeseries:
                            ts_data = getattr(ts, 'data', None)
                            if ts_data:
                                for point in ts_data:
                                    data.append({
                                        "Timestamp": point.time_stamp.strftime('%Y-%m-%d %H:%M:%S'),
                                        "Average": point.average if point.average is not None else 0
                                    })
                        if data:
                            df = pd.DataFrame(data)
                            st.line_chart(df.set_index('Timestamp'))
                            st.dataframe(df, use_container_width=True)
                            
                            col1, col2 = st.columns(2)
                            with col1:
                                csv = df.to_csv(index=False).encode('utf-8')
                                st.download_button("📥 Download CSV", data=csv, file_name=f"metrics_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.csv", mime="text/csv", use_container_width=True)
                            with col2:
                                pdf_buffer = generate_pdf_report(df, f"Metrics: {metric_name}")
                                st.download_button("📥 Download PDF", data=pdf_buffer, file_name=f"metrics_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf", mime="application/pdf", use_container_width=True)
                            found = True
                
                if not found:
                    st.info("No metric data available for the specified resource and metric name.")
            except Exception as e:
                st.error(f"Error fetching metrics: {str(e)}")

elif menu_option == "📖 Technical Documentation":
    st.markdown("## 📖 Technical Documentation")
    st.write("Learn how to use the Azure Inventory Utility")
    
    st.markdown("""
    #### 🚀 Quick Start Guide
    
    **Authentication Methods:**
    - **Azure CLI (Recommended)**: If you have Azure CLI installed and logged in, this is the fastest method
    - **Interactive Browser**: Opens a browser window for authentication. Optionally enter your Tenant ID for multi-tenant accounts
    - **Environment Variables**: Uses DefaultAzureCredential (supports Service Principal, Managed Identity, etc.)
    
    **Navigation:**
    Use the radio buttons in the sidebar to switch between different Azure resource views.
    
    **Exporting Data:**
    Each view provides CSV and PDF export buttons for easy reporting and sharing.
    
    #### 📊 Available Views
    
    - **Dashboard**: Quick overview with key metrics (Resource Groups, VMs, Storage, Public IPs)
    - **Resource Groups**: List all resource groups with search and export
    - **Virtual Machines**: VM inventory with power states, sizes, and OS types
    - **Network Security Groups**: NSG configurations with rule counts
    - **App Services**: Web apps and functions listing
    - **Storage Accounts**: Storage inventory with SKU and tier information
    - **Public IP Addresses**: All public IPs with allocation status
    - **Application Gateways**: Gateway configurations and operational state
    - **SQL Servers & Databases**: SQL resources with database counts
    - **Azure Advisor**: Cost optimization recommendations
    - **VM Backups**: Backup vault information
    - **Resource Graph Explorer**: Advanced KQL queries with predefined templates
    - **Azure Monitor Alerts**: Recent activity logs (last 7 days)
    - **Azure Monitor Metrics**: Resource-specific metrics visualization
    
    #### 🔒 Security
    
    This application is **strictly read-only**. No create, update, or delete operations are performed on your Azure resources.
    All operations use Azure SDK list/get methods only.
    
    #### 💡 Tips & Best Practices
    
    - Use the search boxes to filter large result sets
    - For multi-tenant accounts, enter your Tenant ID when using Interactive Browser authentication
    - Resource Graph Explorer supports custom KQL queries for advanced scenarios
    - Activity logs are limited to 100 events for performance
    - Metrics require a valid resource ID in the format: `/subscriptions/{sub}/resourceGroups/{rg}/providers/{provider}/{type}/{name}`
    
    #### 🎨 Features
    
    - ✅ Three hassle-free authentication methods
    - ✅ Automatic tenant discovery for multi-tenant accounts
    - ✅ CSV and PDF export for all views
    - ✅ Search and filter capabilities
    - ✅ Optimized API calls (VM instance views, subscription-scope vault listing)
    - ✅ Google-themed modern UI
    - ✅ Responsive design
    
    #### 📞 Support
    
    For questions or issues, contact: **arunimpandey2903@hotmail.com**
    
    **Version:** 3.0.0 (Web) | **Built with ❤️ by Arunim Pandey**
    
    #### 📝 Change Log
    
    **v3.0.0 (Current)**
    - Replaced device code with Azure CLI, Interactive Browser, and DefaultAzureCredential
    - Implemented tenant discovery fallback for multi-tenant accounts
    - Added all 15 resource views with full read-only implementations
    - Optimized VM and backup vault API calls
    - Enhanced PDF export with branded reports
    - Improved error handling and attribute access safety
    
    **v2.x**
    - Initial web-based version with device code authentication
    - Basic resource listing capabilities
    """)

# Footer
st.markdown('<div class="main-footer">© Azure Inventory Utility | Built by Arunim Pandey | Version 3.0.0 (Web) | Support: arunimpandey2903@hotmail.com</div>', unsafe_allow_html=True)
