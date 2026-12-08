# utils/ui_components.py
import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go

def apply_custom_css():
    """Apply custom CSS styling for a modern, attractive UI"""
    st.markdown("""
    <style>
    /* Main styling */
    .main {
        padding: 2rem;
    }
    
    /* Header styling */
    .header-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 1.5rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        color: white;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    /* Metric cards */
    .metric-card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #667eea;
        margin-bottom: 1rem;
    }
    
    /* Status badges */
    .status-badge {
        display: inline-block;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    
    .status-pending {
        background-color: #fee2e2;
        color: #991b1b;
    }
    
    .status-progress {
        background-color: #fed7aa;
        color: #9a3412;
    }
    
    .status-resolved {
        background-color: #d1fae5;
        color: #065f46;
    }
    
    .status-closed {
        background-color: #e5e7eb;
        color: #374151;
    }
    
    /* Severity badges */
    .severity-high {
        background-color: #fee2e2;
        color: #991b1b;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    
    .severity-medium {
        background-color: #fed7aa;
        color: #9a3412;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    
    .severity-low {
        background-color: #dbeafe;
        color: #1e40af;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    
    /* Notification bell */
    .notification-bell {
        font-size: 1.5rem;
        cursor: pointer;
        position: relative;
    }
    
    .notification-badge {
        position: absolute;
        top: -5px;
        right: -5px;
        background-color: #ef4444;
        color: white;
        border-radius: 50%;
        width: 20px;
        height: 20px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.75rem;
        font-weight: bold;
    }
    
    /* Card styling */
    .card {
        background: white;
        padding: 1.5rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        margin-bottom: 1rem;
    }
    
    /* Button styling */
    .stButton > button {
        border-radius: 20px;
        border: none;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0,0,0,0.2);
    }
    
    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px 10px 0 0;
        padding: 10px 20px;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f8fafc 0%, #e2e8f0 100%);
    }
    </style>
    """, unsafe_allow_html=True)

def status_badge_html(status):
    """Generate HTML for status badge"""
    status_class = status.lower().replace(" ", "-")
    return f'<span class="status-badge status-{status_class}">{status}</span>'

def severity_badge_html(severity):
    """Generate HTML for severity badge"""
    severity_class = severity.lower()
    return f'<span class="severity-{severity_class}">{severity}</span>'

def create_status_chart(df, user_role, username=None):
    """Create interactive status distribution chart"""
    try:
        if df is None or df.empty:
            return None
        
        if user_role == 'officer':
            status_counts = df['status'].value_counts() if 'status' in df.columns and not df.empty else pd.Series()
        else:
            if 'reported_by' not in df.columns or df.empty:
                return None
            user_df = df[df['reported_by'] == username] if username else pd.DataFrame()
            status_counts = user_df['status'].value_counts() if 'status' in user_df.columns and not user_df.empty else pd.Series()
        
        if status_counts.empty or len(status_counts) == 0:
            return None
        
        colors = {
            'Pending': '#ef4444',
            'In Progress': '#f59e0b',
            'Resolved': '#10b981',
            'Closed': '#6b7280'
        }
        
        fig = px.pie(
            values=status_counts.values,
            names=status_counts.index,
            title="Complaint Status Distribution",
            color=status_counts.index,
            color_discrete_map=colors
        )
        fig.update_traces(textposition='inside', textinfo='percent+label')
        fig.update_layout(showlegend=True, height=400)
        return fig
    except Exception:
        return None

def create_severity_chart(df, user_role, username=None):
    """Create interactive severity distribution chart"""
    try:
        if df is None or df.empty:
            return None
        
        if user_role == 'officer':
            severity_counts = df['severity'].value_counts() if 'severity' in df.columns and not df.empty else pd.Series()
        else:
            if 'reported_by' not in df.columns or df.empty:
                return None
            user_df = df[df['reported_by'] == username] if username else pd.DataFrame()
            severity_counts = user_df['severity'].value_counts() if 'severity' in user_df.columns and not user_df.empty else pd.Series()
        
        if severity_counts.empty or len(severity_counts) == 0:
            return None
        
        colors = {
            'High': '#ef4444',
            'Medium': '#f59e0b',
            'Low': '#3b82f6'
        }
        
        fig = px.bar(
            x=severity_counts.index,
            y=severity_counts.values,
            title="Complaint Severity Distribution",
            color=severity_counts.index,
            color_discrete_map=colors,
            labels={'x': 'Severity', 'y': 'Count'}
        )
        fig.update_layout(showlegend=False, height=400)
        return fig
    except Exception:
        return None

def create_timeline_chart(df, user_role, username=None):
    """Create timeline chart of complaints over time"""
    try:
        if df is None or df.empty or 'date' not in df.columns:
            return None
        
        if user_role == 'officer':
            timeline_df = df.copy()
        else:
            if 'reported_by' not in df.columns:
                return None
            timeline_df = df[df['reported_by'] == username] if username else pd.DataFrame()
        
        if timeline_df.empty:
            return None
        
        # Parse dates with error handling
        timeline_df = timeline_df.copy()
        timeline_df['date'] = pd.to_datetime(timeline_df['date'], errors='coerce')
        timeline_df = timeline_df.dropna(subset=['date'])
        
        if timeline_df.empty:
            return None
        
        timeline_df = timeline_df.sort_values('date')
        daily_counts = timeline_df.groupby(timeline_df['date'].dt.date).size().reset_index(name='count')
        daily_counts.columns = ['date', 'count']
        
        if daily_counts.empty or len(daily_counts) == 0:
            return None
        
        fig = px.line(
            daily_counts,
            x='date',
            y='count',
            title="Complaints Over Time",
            markers=True,
            line_shape='spline'
        )
        fig.update_layout(height=400, xaxis_title="Date", yaxis_title="Number of Complaints")
        fig.update_traces(line_color='#667eea', line_width=3)
        return fig
    except Exception:
        return None

def create_area_chart(df, user_role, username=None):
    """Create chart showing complaints by area"""
    try:
        if df is None or df.empty or 'area_name' not in df.columns:
            return None
        
        if user_role == 'officer':
            area_df = df.copy()
        else:
            if 'reported_by' not in df.columns:
                return None
            area_df = df[df['reported_by'] == username] if username else pd.DataFrame()
        
        if area_df.empty:
            return None
        
        # Filter out missing area names
        area_df = area_df[area_df['area_name'].notna()]
        
        if area_df.empty:
            return None
        
        area_counts = area_df['area_name'].value_counts().head(10)
        
        if area_counts.empty or len(area_counts) == 0:
            return None
        
        fig = px.bar(
            x=area_counts.values,
            y=area_counts.index,
            orientation='h',
            title="Top 10 Areas by Complaint Count",
            labels={'x': 'Number of Complaints', 'y': 'Area'},
            color=area_counts.values,
            color_continuous_scale='Blues'
        )
        fig.update_layout(height=400, showlegend=False)
        return fig
    except Exception:
        return None

def format_complaint_card(complaint):
    """Format a complaint as an attractive card"""
    try:
        status = str(complaint.get('status', 'Pending'))
        severity = str(complaint.get('severity', 'Low'))
        complaint_id = complaint.get('id', 'N/A')
        issue_type = str(complaint.get('issue_type', 'N/A'))
        area_name = str(complaint.get('area_name', 'N/A'))
        date = str(complaint.get('date', 'N/A'))
        time = str(complaint.get('time', 'N/A'))
        reported_by = str(complaint.get('reported_by', 'Unknown'))
        
        card_html = f"""
        <div class="card">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 1rem;">
                <div>
                    <h3 style="margin: 0; color: #1e293b;">Complaint #{complaint_id}</h3>
                    <p style="margin: 0.5rem 0; color: #64748b;">{issue_type}</p>
                </div>
                <div>
                    {status_badge_html(status)}
                    {severity_badge_html(severity)}
                </div>
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 1rem;">
                <div>
                    <strong>Area:</strong> {area_name}
                </div>
                <div>
                    <strong>Date:</strong> {date}
                </div>
                <div>
                    <strong>Time:</strong> {time}
                </div>
                <div>
                    <strong>Reported by:</strong> {reported_by}
                </div>
            </div>
        </div>
        """
        return card_html
    except Exception:
        # Return a simple card if formatting fails
        return f"""
        <div class="card">
            <h3>Complaint #{complaint.get('id', 'N/A')}</h3>
            <p>{complaint.get('issue_type', 'N/A')}</p>
        </div>
        """

def create_metric_card(label, value, delta=None, delta_color="normal"):
    """Create a styled metric card"""
    delta_html = f'<div style="font-size: 0.85rem; color: {"green" if delta_color == "normal" else "red"};">{delta}</div>' if delta else ""
    return f"""
    <div class="metric-card">
        <div style="font-size: 0.9rem; color: #64748b; margin-bottom: 0.5rem;">{label}</div>
        <div style="font-size: 2rem; font-weight: bold; color: #1e293b;">{value}</div>
        {delta_html}
    </div>
    """

