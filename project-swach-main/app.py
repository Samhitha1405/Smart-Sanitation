import streamlit as st
import folium
from folium.plugins import HeatMap, MarkerCluster
from streamlit_folium import st_folium
import pandas as pd
import os
from datetime import datetime, timedelta
from models.predict_waste import get_waste_forecast
from models.cluster_zones import find_high_risk_clusters
from agents.swachh_agent import agent
from utils.auth import show_login_page, is_authenticated, get_user_role, logout_user
from utils.notifications import (
    notify_complaint_registered, get_user_notifications, 
    get_unread_count, mark_notification_read, notify_status_update
)
from utils.ui_components import (
    apply_custom_css, create_status_chart, create_severity_chart,
    create_timeline_chart, create_area_chart, format_complaint_card,
    status_badge_html, severity_badge_html
)
from utils.complaint_handler import (
    add_comment, get_comments, get_complaint_history,
    save_complaint_image, get_complaint_images
)
import plotly.express as px
import plotly.graph_objects as go
from PIL import Image

# Page config
st.set_page_config(
    page_title="📍 Swachh Basti",
    page_icon="🚯",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Apply custom CSS
apply_custom_css()

# Initialize session state
if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = False
if 'selected_complaint' not in st.session_state:
    st.session_state['selected_complaint'] = None
if 'view_mode' not in st.session_state:
    st.session_state['view_mode'] = 'dashboard'

# Check authentication
if not is_authenticated():
    show_login_page()
    st.stop()

# User is authenticated - show main app
username = st.session_state.get('username', 'Unknown')
user_role = get_user_role()
user_name = st.session_state.get('user_name', 'User')

# Load data with status field
@st.cache_data
def load_data():
    if os.path.exists("data/reports.csv"):
        df = pd.read_csv("data/reports.csv")
        modified = False
        
        # Add missing columns
        if 'status' not in df.columns:
            df['status'] = 'Pending'
            modified = True
        if 'reported_by' not in df.columns:
            df['reported_by'] = 'Unknown'
            modified = True
        if 'priority' not in df.columns:
            df['priority'] = 'Medium'
            modified = True
        if 'description' not in df.columns:
            df['description'] = ''
            modified = True
        
        # Clean up data: filter out rows where date is not a valid date
        if 'date' in df.columns:
            # Convert date to datetime, invalid dates become NaT
            df['date_parsed'] = pd.to_datetime(df['date'], errors='coerce')
            # Keep only rows with valid dates
            invalid_dates = df['date_parsed'].isna()
            if invalid_dates.any():
                # Try to fix common issues
                # If date column has "Pending" or other non-date values, replace with current date
                df.loc[invalid_dates, 'date'] = datetime.now().strftime("%Y-%m-%d")
                df.loc[invalid_dates, 'date_parsed'] = pd.to_datetime(df.loc[invalid_dates, 'date'])
                modified = True
            df = df.drop(columns=['date_parsed'], errors='ignore')
        
        # Fix duplicate IDs by assigning new IDs
        if 'id' in df.columns:
            # Find duplicates
            duplicate_mask = df.duplicated(subset=['id'], keep='first')
            if duplicate_mask.any():
                # Get max ID
                max_id = df['id'].max() if df['id'].notna().any() else 0
                # Assign new IDs to duplicates
                duplicate_indices = df[duplicate_mask].index
                for idx in duplicate_indices:
                    max_id += 1
                    df.at[idx, 'id'] = max_id
                modified = True
        
        # Ensure all required columns exist and have valid data
        required_columns = [
            "id", "latitude", "longitude", "area_name", "issue_type",
            "severity", "status", "reported_by", "priority", "description",
            "date", "time", "population_density", "temperature", "rainfall"
        ]
        
        for col in required_columns:
            if col not in df.columns:
                if col == 'id':
                    df[col] = range(1, len(df) + 1)
                elif col in ['status', 'reported_by', 'priority', 'description']:
                    df[col] = '' if col == 'description' else ('Pending' if col == 'status' else ('Unknown' if col == 'reported_by' else 'Medium'))
                elif col == 'date':
                    df[col] = datetime.now().strftime("%Y-%m-%d")
                elif col == 'time':
                    df[col] = datetime.now().strftime("%H:%M")
                else:
                    df[col] = 0
                modified = True
        
        # Drop rows with completely invalid data
        if 'id' in df.columns:
            df = df[df['id'].notna()]
        if 'date' in df.columns:
            # Final check: ensure date is valid
            df['date_check'] = pd.to_datetime(df['date'], errors='coerce')
            # Keep rows with valid dates or empty date strings
            valid_mask = df['date_check'].notna()
            if 'date' in df.columns and df['date'].dtype == 'object':
                # Also check if date column has non-empty strings that aren't dates
                valid_mask = valid_mask | (df['date'].astype(str).str.strip() == '')
            df = df[valid_mask]
            df = df.drop(columns=['date_check'], errors='ignore')
        
        if modified:
            df.to_csv("data/reports.csv", index=False)
            st.cache_data.clear()
        return df
    return pd.DataFrame(columns=[
        "id", "latitude", "longitude", "area_name", "issue_type",
        "severity", "status", "reported_by", "priority", "description",
        "date", "time", "population_density", "temperature", "rainfall"
    ])

def save_data(df):
    """Save data to CSV"""
    os.makedirs(os.path.dirname("data/reports.csv"), exist_ok=True)
    if 'status' not in df.columns:
        df['status'] = 'Pending'
    if 'reported_by' not in df.columns:
        df['reported_by'] = 'Unknown'
    if 'priority' not in df.columns:
        df['priority'] = 'Medium'
    if 'description' not in df.columns:
        df['description'] = ''
    df.to_csv("data/reports.csv", index=False)
    st.cache_data.clear()

df = load_data()

# Modern Header
col_head1, col_head2, col_head3 = st.columns([3, 1, 1])
with col_head1:
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 2rem; border-radius: 15px; margin-bottom: 2rem; color: white;">
        <h1 style="margin: 0; font-size: 2.5rem;">🚯 Swachh Basti</h1>
        <p style="margin: 0.5rem 0 0 0; opacity: 0.9;">Welcome, <strong>{user_name}</strong> ({user_role.upper()})</p>
    </div>
    """, unsafe_allow_html=True)
with col_head2:
    unread_notifications = get_unread_count(username, user_role)
    st.markdown(f"""
    <div style="background: #f0f9ff; padding: 1rem; border-radius: 10px; text-align: center; margin-bottom: 2rem;">
        <div style="font-size: 1.2rem; margin-bottom: 0.5rem;">🔔</div>
        <div style="font-size: 1.5rem; font-weight: bold; color: #3b82f6;">{unread_notifications}</div>
        <div style="font-size: 0.8rem; color: #64748b;">notifications</div>
    </div>
    """, unsafe_allow_html=True)
with col_head3:
    st.markdown("<div style='margin-bottom: 2rem;'></div>", unsafe_allow_html=True)
    if st.button("🚪 Logout", use_container_width=True, key="logout_btn"):
        logout_user()
        st.rerun()

# Sidebar - Enhanced notifications and filters
with st.sidebar:
    st.markdown("### 🔔 Notifications")
    notifications = get_user_notifications(username, unread_only=True, user_role=user_role)
    
    if not notifications.empty:
        notification_container = st.container()
        with notification_container:
            for idx, (_, notif) in enumerate(notifications.head(10).iterrows()):
                with st.container():
                    st.markdown(f"""
                    <div style="background: #f0f9ff; padding: 1rem; border-radius: 10px; margin-bottom: 0.5rem; border-left: 4px solid #3b82f6;">
                        <strong>{notif['message']}</strong><br>
                        <small style="color: #64748b;">{notif['timestamp']}</small>
                    </div>
                    """, unsafe_allow_html=True)
                    if st.button(f"✓ Mark as read", key=f"read_{notif['id']}", use_container_width=True):
                        mark_notification_read(notif['id'])
                        st.rerun()
    else:
        st.info("📭 No unread notifications")
    
    st.markdown("---")
    st.markdown("### 🔍 Filters & Search")
    
    # Search
    search_query = st.text_input("🔍 Search complaints", placeholder="Search by ID, area, or issue...")
    
    # Date filter - filter out non-date values first
    if not df.empty and 'date' in df.columns:
        try:
            # Convert to datetime and drop invalid dates
            df_dates = pd.to_datetime(df['date'], errors='coerce')
            valid_dates = df_dates.dropna()
            
            if not valid_dates.empty:
                min_date_obj = valid_dates.min().date()
                max_date_obj = valid_dates.max().date()
                # Ensure max_date is not in the future
                today = datetime.now().date()
                if max_date_obj > today:
                    max_date_obj = today
                date_filter = st.date_input("📅 Date Range",
                    value=(min_date_obj, max_date_obj),
                    key="date_filter")
            else:
                date_filter = (datetime.now().date() - timedelta(days=30), datetime.now().date())
        except Exception as e:
            # If there's any error, use default date range
            date_filter = (datetime.now().date() - timedelta(days=30), datetime.now().date())
    else:
        date_filter = (datetime.now().date() - timedelta(days=30), datetime.now().date())
    
    # Severity filter
    severity_options = st.multiselect("⚠️ Severity", 
        options=["Low", "Medium", "High"], 
        default=["Low", "Medium", "High"])
    
    # Status filter
    if user_role == 'officer':
        status_options = st.multiselect("📊 Status", 
            options=["Pending", "In Progress", "Resolved", "Closed"], 
            default=["Pending", "In Progress", "Resolved", "Closed"])
    else:
        status_options = ["Pending", "In Progress", "Resolved", "Closed"]
    
    # Area filter
    area_options = ["All"] + sorted(df["area_name"].dropna().unique().tolist()) if 'area_name' in df.columns and not df.empty else ["All"]
    area_choice = st.selectbox("📍 Area", options=area_options)
    
    # Priority filter (for officers)
    if user_role == 'officer':
        priority_options = st.multiselect("⚡ Priority",
            options=["Low", "Medium", "High", "Critical"],
            default=["Low", "Medium", "High", "Critical"])

# Apply filters
df_filtered = df.copy()
if not df_filtered.empty:
    # Search filter
    if search_query:
        mask = (
            df_filtered['id'].astype(str).str.contains(search_query, case=False, na=False) |
            df_filtered['area_name'].astype(str).str.contains(search_query, case=False, na=False) |
            df_filtered['issue_type'].astype(str).str.contains(search_query, case=False, na=False)
        )
        df_filtered = df_filtered[mask]
    
    # Date filter - ensure we only filter valid dates
    try:
        start, end = date_filter if isinstance(date_filter, tuple) else (date_filter, date_filter)
        if 'date' in df_filtered.columns and not df_filtered.empty:
            # Convert to datetime with error handling
            df_filtered['date_parsed'] = pd.to_datetime(df_filtered['date'], errors='coerce')
            # Only filter rows with valid dates
            valid_date_mask = df_filtered['date_parsed'].notna()
            if valid_date_mask.any():
                df_filtered_valid = df_filtered[valid_date_mask].copy()
                df_filtered_valid['date'] = df_filtered_valid['date_parsed'].dt.date
                df_filtered_valid = df_filtered_valid[(df_filtered_valid['date'] >= start) & (df_filtered_valid['date'] <= end)]
                df_filtered = df_filtered_valid.drop(columns=['date_parsed'], errors='ignore')
            else:
                df_filtered = df_filtered.drop(columns=['date_parsed'], errors='ignore')
    except Exception as e:
        # If filtering fails, just drop the temporary column
        df_filtered = df_filtered.drop(columns=['date_parsed'], errors='ignore')
        pass
    
    # Other filters
    if area_choice and area_choice != "All":
        df_filtered = df_filtered[df_filtered['area_name'] == area_choice]
    if severity_options:
        df_filtered = df_filtered[df_filtered['severity'].isin(severity_options)]
    if user_role == 'officer' and status_options:
        df_filtered = df_filtered[df_filtered['status'].isin(status_options)]
    if user_role == 'officer' and 'priority' in df_filtered.columns and priority_options:
        df_filtered = df_filtered[df_filtered['priority'].isin(priority_options)]
    if user_role != 'officer' and 'reported_by' in df_filtered.columns:
        df_filtered = df_filtered[df_filtered['reported_by'] == username]

# Generate next ID safely
try:
    if not df.empty and 'id' in df.columns and df['id'].notna().any():
        next_id = int(df["id"].max() + 1)
    else:
        next_id = 1
except Exception:
    next_id = 1

# Main content with tabs
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📊 Dashboard", "🗺️ Map View", "📝 Complaints", "📈 Analytics", "➕ New Complaint"])

# Tab 1: Dashboard
with tab1:
    st.markdown("## 📊 Dashboard Overview")
    
    if user_role == 'officer':
        # Officer Dashboard
        col1, col2, col3, col4, col5 = st.columns(5)
        
        total_reports = len(df_filtered) if not df_filtered.empty else 0
        high_severity = int((df_filtered['severity'] == 'High').sum()) if not df_filtered.empty and 'severity' in df_filtered.columns else 0
        pending_count = int((df_filtered['status'] == 'Pending').sum()) if not df_filtered.empty and 'status' in df_filtered.columns else 0
        resolved_count = int((df_filtered['status'] == 'Resolved').sum()) if not df_filtered.empty and 'status' in df_filtered.columns else 0
        in_progress = int((df_filtered['status'] == 'In Progress').sum()) if not df_filtered.empty and 'status' in df_filtered.columns else 0
        
        col1.metric("📋 Total Reports", total_reports)
        col2.metric("🔴 High Severity", high_severity, delta=f"{high_severity} urgent" if high_severity > 0 else None)
        col3.metric("⏳ Pending", pending_count, delta=f"-{resolved_count} resolved")
        col4.metric("🔄 In Progress", in_progress)
        col5.metric("✅ Resolved", resolved_count, delta=f"{resolved_count} completed")
        
        # Quick stats charts
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            status_chart = create_status_chart(df_filtered, user_role)
            if status_chart:
                st.plotly_chart(status_chart, use_container_width=True)
        
        with col_chart2:
            severity_chart = create_severity_chart(df_filtered, user_role)
            if severity_chart:
                st.plotly_chart(severity_chart, use_container_width=True)
        
        # Timeline and Area charts
        col_chart3, col_chart4 = st.columns(2)
        
        with col_chart3:
            timeline_chart = create_timeline_chart(df_filtered, user_role)
            if timeline_chart:
                st.plotly_chart(timeline_chart, use_container_width=True)
        
        with col_chart4:
            area_chart = create_area_chart(df_filtered, user_role)
            if area_chart:
                st.plotly_chart(area_chart, use_container_width=True)
        
        # High-risk zones
        st.markdown("### 🚨 High-Risk Zone Detection")
        hotspot = find_high_risk_clusters()
        if hotspot:
            st.warning(f"""
            🔴 **Critical Zone Detected!**
            - **Area**: {hotspot['area']}
            - **Reports**: {hotspot['count']}
            - **Action**: Prioritize waste pickup immediately
            """)
        else:
            st.info("✅ No high-density clusters detected. Situation under control.")
        
        # AI Assistant
        st.markdown("### 🤖 AI Municipal Assistant")
        ai_query = st.text_input("Ask the AI assistant:", placeholder="e.g., Summarize today's waste situation")
        if st.button("💡 Generate Insights", type="primary"):
            try:
                with st.spinner("🤔 Generating insights..."):
                    response = agent.run(ai_query if ai_query else "Summarize today's waste situation.")
                    st.success(f"💡 **Insight**: {response}")
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
    
    else:
        # User Dashboard
        user_reports = df_filtered.copy()
        col1, col2, col3, col4 = st.columns(4)
        
        total_reports = len(user_reports) if not user_reports.empty else 0
        pending_reports = len(user_reports[user_reports['status'] == 'Pending']) if not user_reports.empty and 'status' in user_reports.columns else 0
        resolved_reports = len(user_reports[user_reports['status'] == 'Resolved']) if not user_reports.empty and 'status' in user_reports.columns else 0
        in_progress = len(user_reports[user_reports['status'] == 'In Progress']) if not user_reports.empty and 'status' in user_reports.columns else 0
        
        col1.metric("📋 My Reports", total_reports)
        col2.metric("⏳ Pending", pending_reports)
        col3.metric("🔄 In Progress", in_progress)
        col4.metric("✅ Resolved", resolved_reports)
        
        # User charts
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            status_chart = create_status_chart(user_reports, user_role, username)
            if status_chart:
                st.plotly_chart(status_chart, use_container_width=True)
        
        with col_chart2:
            timeline_chart = create_timeline_chart(user_reports, user_role, username)
            if timeline_chart:
                st.plotly_chart(timeline_chart, use_container_width=True)

# Tab 2: Map View
with tab2:
    st.markdown("## 🗺️ Interactive Map View")
    
    # Map controls
    col_map1, col_map2, col_map3 = st.columns(3)
    with col_map1:
        map_style = st.selectbox("🗺️ Map Style", ["OpenStreetMap", "CartoDB positron", "CartoDB dark_matter"])
    with col_map2:
        show_heatmap = st.checkbox("🔥 Show Heatmap", value=True)
    with col_map3:
        cluster_markers = st.checkbox("📍 Cluster Markers", value=False)
    
    # Create map
    m = folium.Map(location=[19.0760, 72.8777], zoom_start=14, tiles=map_style)
    
    if not df_filtered.empty:
        if cluster_markers:
            marker_cluster = MarkerCluster().add_to(m)
        
        for _, row in df_filtered.iterrows():
            try:
                # Validate coordinates
                lat = row.get('latitude')
                lon = row.get('longitude')
                
                if pd.isna(lat) or pd.isna(lon):
                    continue
                
                if not (-90 <= lat <= 90) or not (-180 <= lon <= 180):
                    continue
                
                # Color based on status for officers, severity for users
                if user_role == 'officer':
                    status_color_map = {
                        'Pending': 'red',
                        'In Progress': 'orange',
                        'Resolved': 'green',
                        'Closed': 'gray'
                    }
                    color = status_color_map.get(str(row.get('status', 'Pending')), 'blue')
                    icon_color = color
                else:
                    severity_color_map = {
                        'High': 'red',
                        'Medium': 'orange',
                        'Low': 'blue'
                    }
                    color = severity_color_map.get(str(row.get('severity', 'Low')), 'blue')
                    icon_color = color
                
                status_text = f"Status: {row.get('status', 'Pending')}" if 'status' in row else ""
                complaint_id = row.get('id', 'N/A')
                issue_type = row.get('issue_type', 'N/A')
                area_name = row.get('area_name', 'N/A')
                severity = row.get('severity', 'N/A')
                date = row.get('date', 'N/A')
                
                popup_html = f"""
                <div style="min-width: 200px;">
                    <h4>Complaint #{complaint_id}</h4>
                    <p><strong>Issue:</strong> {issue_type}</p>
                    <p><strong>Area:</strong> {area_name}</p>
                    <p><strong>Severity:</strong> {severity}</p>
                    <p><strong>{status_text}</strong></p>
                    <p><strong>Date:</strong> {date}</p>
                </div>
                """
                
                if cluster_markers:
                    marker = folium.Marker(
                        [lat, lon],
                        popup=folium.Popup(popup_html, max_width=300),
                        icon=folium.Icon(color=icon_color, icon='info-sign')
                    )
                    marker.add_to(marker_cluster)
                else:
                    folium.CircleMarker(
                        [lat, lon],
                        radius=10,
                        color=color,
                        fill=True,
                        fillColor=color,
                        fillOpacity=0.7,
                        popup=folium.Popup(popup_html, max_width=300),
                        tooltip=f"Complaint #{complaint_id}: {issue_type}"
                    ).add_to(m)
            except Exception:
                # Skip rows with errors
                continue
        
        # Heatmap
        if show_heatmap:
            try:
                severity_weight = {'Low': 1, 'Medium': 2, 'High': 3}
                heat_data = [
                    [float(r['latitude']), float(r['longitude']), severity_weight.get(str(r.get('severity', 'Low')), 1)]
                    for _, r in df_filtered.iterrows()
                    if pd.notnull(r.get('latitude')) and pd.notnull(r.get('longitude'))
                    and -90 <= r.get('latitude') <= 90 and -180 <= r.get('longitude') <= 180
                ]
                if heat_data:
                    HeatMap(heat_data, radius=20, max_zoom=13, blur=15).add_to(m)
            except Exception:
                # If heatmap fails, just continue without it
                pass
    
    st_folium(m, width=1200, height=600, returned_objects=[])

# Tab 3: Complaints
with tab3:
    st.markdown("## 📝 Complaint Management")
    
    if user_role == 'officer':
        st.markdown("### ⚙️ Update Complaint Status")
        if not df_filtered.empty and 'id' in df_filtered.columns:
            complaint_ids = df_filtered['id'].tolist()
            if complaint_ids:
                col_up1, col_up2, col_up3 = st.columns(3)
                with col_up1:
                    selected_id = st.selectbox("Select Complaint ID", options=complaint_ids, key="status_update_id")
                with col_up2:
                    complaint_row = df_filtered[df_filtered['id'] == selected_id]
                    if not complaint_row.empty:
                        current_status = complaint_row['status'].iloc[0] if 'status' in complaint_row.columns else "Pending"
                        status_options = ["Pending", "In Progress", "Resolved", "Closed"]
                        try:
                            current_index = status_options.index(current_status) if current_status in status_options else 0
                        except:
                            current_index = 0
                        new_status = st.selectbox("New Status", options=status_options, index=current_index, key="new_status")
                    else:
                        new_status = "Pending"
                
                with col_up3:
                    st.write("")  # Spacer
                    if st.button("🔄 Update Status", type="primary", use_container_width=True):
                        try:
                            complaint_row_full = df[df['id'] == selected_id]
                            if not complaint_row_full.empty:
                                old_status = complaint_row_full['status'].iloc[0] if 'status' in complaint_row_full.columns else "Pending"
                                reported_by = complaint_row_full['reported_by'].iloc[0] if 'reported_by' in complaint_row_full.columns else username
                                
                                df.loc[df['id'] == selected_id, 'status'] = new_status
                                save_data(df)
                                
                                if reported_by and reported_by != 'Unknown' and old_status != new_status:
                                    notify_status_update(selected_id, reported_by, old_status, new_status)
                                st.success(f"✅ Status updated for Complaint #{selected_id}: {old_status} → {new_status}")
                                st.rerun()
                            else:
                                st.error(f"Complaint #{selected_id} not found")
                        except Exception as e:
                            st.error(f"Error updating status: {str(e)}")
        
        st.markdown("---")
    
    # Complaint list with sort
    st.markdown("### 📋 Complaint List")
    col_sort1, col_sort2 = st.columns(2)
    with col_sort1:
        sort_by = st.selectbox("Sort by", ["Date (Newest)", "Date (Oldest)", "Severity (High to Low)", "Status", "Area"])
    with col_sort2:
        view_mode = st.radio("View", ["Cards", "Table"], horizontal=True)
    
    # Sort data
    display_df = df_filtered.copy()
    if not display_df.empty:
        try:
            if sort_by == "Date (Newest)":
                # Parse dates safely for sorting
                if 'date' in display_df.columns:
                    display_df['date_sort'] = pd.to_datetime(display_df['date'], errors='coerce')
                    display_df = display_df.sort_values(by=['date_sort', 'time'], ascending=False, na_position='last')
                    display_df = display_df.drop(columns=['date_sort'], errors='ignore')
                else:
                    display_df = display_df.sort_values(by='time', ascending=False, na_position='last')
            elif sort_by == "Date (Oldest)":
                if 'date' in display_df.columns:
                    display_df['date_sort'] = pd.to_datetime(display_df['date'], errors='coerce')
                    display_df = display_df.sort_values(by=['date_sort', 'time'], ascending=True, na_position='last')
                    display_df = display_df.drop(columns=['date_sort'], errors='ignore')
                else:
                    display_df = display_df.sort_values(by='time', ascending=True, na_position='last')
            elif sort_by == "Severity (High to Low)":
                if 'severity' in display_df.columns:
                    severity_order = {'High': 3, 'Medium': 2, 'Low': 1}
                    display_df['severity_order'] = display_df['severity'].map(severity_order).fillna(0)
                    display_df = display_df.sort_values(by='severity_order', ascending=False)
                    display_df = display_df.drop(columns=['severity_order'], errors='ignore')
            elif sort_by == "Status":
                if 'status' in display_df.columns:
                    display_df = display_df.sort_values(by='status', na_position='last')
            elif sort_by == "Area":
                if 'area_name' in display_df.columns:
                    display_df = display_df.sort_values(by='area_name', na_position='last')
        except Exception:
            # If sorting fails, just use the original order
            pass
    
    # Display complaints
    if not display_df.empty:
        if view_mode == "Cards":
            # Card view - remove duplicates and use index for unique keys
            # Reset index to ensure unique indices
            display_df_unique = display_df.reset_index(drop=True)
            
            for idx, complaint in display_df_unique.iterrows():
                try:
                    complaint_id = int(complaint['id']) if pd.notna(complaint.get('id')) else idx
                    col_card1, col_card2 = st.columns([3, 1])
                    with col_card1:
                        st.markdown(format_complaint_card(complaint), unsafe_allow_html=True)
                    with col_card2:
                        # Use both index and ID to ensure unique keys
                        if st.button(f"📄 View Details", key=f"view_{idx}_{complaint_id}", use_container_width=True):
                            st.session_state['selected_complaint'] = complaint_id
                            st.rerun()
                        
                        if user_role == 'officer':
                            if st.button(f"💬 Add Comment", key=f"comment_{idx}_{complaint_id}", use_container_width=True):
                                st.session_state['selected_complaint'] = complaint_id
                                st.session_state['show_comment'] = True
                                st.rerun()
                except Exception as e:
                    # Skip rows with errors
                    continue
        else:
            # Table view - ensure all columns exist
            available_columns = [col for col in ['id', 'area_name', 'issue_type', 'severity', 'status', 'date', 'time', 'reported_by'] if col in display_df.columns]
            display_columns = available_columns[:]
            if user_role == 'officer' and 'reported_by' not in display_columns and 'reported_by' in display_df.columns:
                display_columns.append('reported_by')
            
            if display_columns:
                st.dataframe(display_df[display_columns], use_container_width=True, height=400)
                
                # Export button
                try:
                    csv_bytes = display_df[display_columns].to_csv(index=False).encode('utf-8')
                    st.download_button("📥 Download CSV", data=csv_bytes, file_name=f"complaints_{datetime.now().strftime('%Y%m%d')}.csv", mime="text/csv")
                except Exception:
                    st.warning("Could not generate CSV export")
            else:
                st.warning("No displayable columns found")
    else:
        st.info("📭 No complaints found matching your filters.")
    
    # Complaint details modal
    if st.session_state.get('selected_complaint'):
        complaint_id = st.session_state['selected_complaint']
        try:
            complaint_data = df[df['id'] == complaint_id]
        except Exception:
            complaint_data = pd.DataFrame()
        
        if not complaint_data.empty:
            complaint = complaint_data.iloc[0]
            
            st.markdown("---")
            st.markdown(f"### 📄 Complaint #{complaint_id} Details")
            
            col_det1, col_det2 = st.columns(2)
            with col_det1:
                st.markdown(f"**Issue Type:** {complaint.get('issue_type', 'N/A')}")
                st.markdown(f"**Area:** {complaint.get('area_name', 'N/A')}")
                st.markdown(f"**Severity:** {complaint.get('severity', 'N/A')}")
                st.markdown(f"**Status:** {complaint.get('status', 'N/A')}")
            with col_det2:
                st.markdown(f"**Date:** {complaint.get('date', 'N/A')}")
                st.markdown(f"**Time:** {complaint.get('time', 'N/A')}")
                st.markdown(f"**Reported by:** {complaint.get('reported_by', 'Unknown')}")
                if 'description' in complaint:
                    st.markdown(f"**Description:** {complaint.get('description', 'No description')}")
            
            # Images
            images = get_complaint_images(complaint_id)
            if images:
                st.markdown("### 📷 Images")
                img_cols = st.columns(min(len(images), 3))
                for idx, img_path in enumerate(images[:3]):
                    with img_cols[idx % 3]:
                        try:
                            img = Image.open(img_path)
                            st.image(img, use_container_width=True)
                        except:
                            st.error(f"Could not load image: {img_path}")
            
            # Comments
            st.markdown("### 💬 Comments & Timeline")
            comments = get_comments(complaint_id)
            if comments:
                for comment in comments:
                    if isinstance(comment, dict):
                        user = comment.get('user', 'Unknown')
                        role = comment.get('role', 'user')
                        timestamp = comment.get('timestamp', '')
                        comment_text = comment.get('comment', '')
                        st.markdown(f"""
                        <div style="background: #f8fafc; padding: 1rem; border-radius: 10px; margin-bottom: 0.5rem;">
                            <strong>{user}</strong> ({role}) - <small>{timestamp}</small><br>
                            {comment_text}
                        </div>
                        """, unsafe_allow_html=True)
            
            # Add comment
            if user_role == 'officer':
                with st.form(f"comment_form_{complaint_id}"):
                    new_comment = st.text_area("Add a comment", placeholder="Enter your comment...")
                    if st.form_submit_button("💬 Post Comment"):
                        if new_comment:
                            add_comment(complaint_id, username, new_comment, user_role)
                            st.success("✅ Comment added!")
                            st.rerun()
            
            # Timeline
            try:
                history = get_complaint_history(df, complaint_id)
                if history:
                    st.markdown("### 📅 Timeline")
                    for event in history:
                        if isinstance(event, dict):
                            event_name = event.get('event', 'Unknown Event')
                            timestamp = event.get('timestamp', '')
                            details = event.get('details', '')
                            st.markdown(f"""
                            <div style="border-left: 3px solid #667eea; padding-left: 1rem; margin-bottom: 1rem;">
                                <strong>{event_name}</strong><br>
                                <small>{timestamp}</small><br>
                                <em>{details}</em>
                            </div>
                            """, unsafe_allow_html=True)
            except Exception as e:
                st.warning(f"Could not load timeline: {str(e)}")
            
            if st.button("❌ Close Details"):
                st.session_state['selected_complaint'] = None
                st.rerun()

# Tab 4: Analytics
with tab4:
    st.markdown("## 📈 Advanced Analytics")
    
    if user_role == 'officer':
        # Forecast
        st.markdown("### 📊 Waste Accumulation Forecast")
        try:
            _, forecast = get_waste_forecast()
            if forecast is not None and not forecast.empty:
                fig_forecast = px.line(
                    forecast,
                    x='ds',
                    y='yhat',
                    title="Waste Accumulation Forecast",
                    labels={'ds': 'Date', 'yhat': 'Predicted Waste'}
                )
                fig_forecast.update_traces(line_color='#667eea', line_width=3)
                fig_forecast.add_traces(go.Scatter(
                    x=forecast['ds'],
                    y=forecast['yhat_upper'],
                    fill=None,
                    mode='lines',
                    line_color='rgba(0,0,0,0)',
                    showlegend=False,
                    name='Upper bound'
                ))
                fig_forecast.add_traces(go.Scatter(
                    x=forecast['ds'],
                    y=forecast['yhat_lower'],
                    fill='tonexty',
                    mode='lines',
                    line_color='rgba(0,0,0,0)',
                    fillcolor='rgba(102, 126, 234, 0.2)',
                    showlegend=False,
                    name='Lower bound'
                ))
                st.plotly_chart(fig_forecast, use_container_width=True)
            else:
                st.warning("⚠️ Forecast data is empty. Need more complaint data to generate forecast.")
        except ValueError as e:
            st.warning(f"⚠️ Forecast unavailable: {str(e)}")
        except Exception as e:
            st.warning(f"⚠️ Forecast error: {str(e)}")
        
        # Additional analytics
        st.markdown("### 📉 Performance Metrics")
        col_met1, col_met2, col_met3 = st.columns(3)
        
        total_complaints = len(df) if not df.empty else 0
        resolved_complaints = len(df[df['status'] == 'Resolved']) if not df.empty and 'status' in df.columns else 0
        resolution_rate = (resolved_complaints / total_complaints * 100) if total_complaints > 0 else 0
        high_priority_count = len(df[df['severity'] == 'High']) if not df.empty and 'severity' in df.columns else 0
        
        col_met1.metric("Resolution Rate", f"{resolution_rate:.1f}%")
        col_met2.metric("High Severity", high_priority_count)
        col_met3.metric("Total Complaints", total_complaints)
    else:
        st.info("📊 Analytics available for officers only.")

# Tab 5: New Complaint
with tab5:
    st.markdown("## ➕ Report a New Complaint")
    
    with st.form("new_complaint_form", clear_on_submit=True):
        col_form1, col_form2 = st.columns(2)
        
        with col_form1:
            area = st.text_input("📍 Area Name", value="Dharavi", placeholder="Enter area name")
            issue_type = st.selectbox("🚨 Issue Type", [
                "Overflowing bin", "Clogged drain", "Open dumping", 
                "Foul smell", "Broken bin", "Other"
            ])
            severity = st.select_slider("⚠️ Severity", options=["Low", "Medium", "High"], value="Medium")
            if user_role == 'officer':
                priority = st.selectbox("⚡ Priority", ["Low", "Medium", "High", "Critical"], index=1)
            else:
                priority = "Medium"
        
        with col_form2:
            lat = st.number_input("🌐 Latitude", -90.0, 90.0, 19.0760, step=0.0001, format="%.4f")
            lon = st.number_input("🌐 Longitude", -180.0, 180.0, 72.8777, step=0.0001, format="%.4f")
            description = st.text_area("📝 Description", placeholder="Provide additional details about the issue...", height=100)
            uploaded_image = st.file_uploader("📷 Upload Image (Optional)", type=['png', 'jpg', 'jpeg'], accept_multiple_files=False)
        
        submit = st.form_submit_button("🚀 Submit Complaint", type="primary", use_container_width=True)
        
        if submit:
            if not area or not issue_type:
                st.error("❌ Please fill in all required fields")
            else:
                new_report = pd.DataFrame([{
                    "id": next_id,
                    "latitude": lat,
                    "longitude": lon,
                    "area_name": area,
                    "issue_type": issue_type,
                    "severity": severity,
                    "status": "Pending",
                    "reported_by": username,
                    "priority": priority,
                    "description": description,
                    "date": str(datetime.now().date()),
                    "time": str(datetime.now().strftime("%H:%M")),
                    "population_density": 8000,
                    "temperature": 32,
                    "rainfall": 0
                }])
                
                # Save image if uploaded
                if uploaded_image:
                    save_complaint_image(next_id, uploaded_image)
                
                # Append to CSV
                write_header = not os.path.exists("data/reports.csv") or os.path.getsize("data/reports.csv") == 0
                new_report.to_csv("data/reports.csv", mode='a', header=write_header, index=False)
                
                # Create notification
                notify_complaint_registered(next_id, username, area, issue_type)
                
                st.success(f"✅ Complaint #{next_id} submitted successfully! You will be notified when the status changes.")
                st.balloons()
                st.cache_data.clear()
                st.rerun()

# Footer
st.markdown("---")
st.markdown(f"""
<div style="text-align: center; color: #64748b; padding: 1rem;">
    <p>🚯 Swachh Basti - Smart Sanitation Management System | Logged in as: <strong>{user_name}</strong> ({user_role})</p>
    <p><small>Data last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</small></p>
</div>
""", unsafe_allow_html=True)
