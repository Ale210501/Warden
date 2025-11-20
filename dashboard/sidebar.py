"""dashboard.sidebar

Sidebar component for Warden dashboard
"""

import streamlit as st
import pandas as pd
import json
from pathlib import Path
from datetime import datetime


def load_quick_stats():
    """Load data for quick stats in sidebar"""
    base_dir = Path(__file__).parent.parent
    
    # Load traffic log
    traffic_log_path = base_dir / 'data' / 'traffic_log.csv'
    if traffic_log_path.exists():
        traffic_df = pd.read_csv(traffic_log_path)
    else:
        traffic_df = pd.DataFrame()
    
    # Load alert log
    alert_log_path = base_dir / 'data' / 'alert_log.json'
    if alert_log_path.exists():
        with open(alert_log_path, 'r') as f:
            alerts = json.load(f)
        alerts_df = pd.DataFrame(alerts)
    else:
        alerts_df = pd.DataFrame()
    
    return traffic_df, alerts_df


def render_sidebar():
    """Render the sidebar menu and return selected page"""
    with st.sidebar:
        # Logo/Title - compatto
        st.markdown('<div class="sidebar-title">🛡️ WARDEN</div>', unsafe_allow_html=True)
        
        # Top menu items
        if st.button("🏠  Home", key="home", use_container_width=True):
            st.session_state.page = "Home"
        
        if st.button("🚨  Alert", key="alerts", use_container_width=True):
            st.session_state.page = "Alert"
        
        if st.button("🕸️  Honeynet", key="honeynet", use_container_width=True):
            st.session_state.page = "Honeynet"
        
        # Flexible spacer - takes all available space
        st.markdown('<div style="flex: 1; min-height: 20px;"></div>', unsafe_allow_html=True)
        
        # System Status Toggle - compatto
        st.markdown('<p style="color: #90caf9; font-size: 14px; margin: 10px 0 5px 0; font-weight: bold;">System Status</p>', unsafe_allow_html=True)
        if 'system_active' not in st.session_state:
            st.session_state.system_active = True
        
        col1, col2 = st.columns([3, 1])
        with col1:
            if st.session_state.system_active:
                st.success("🟢 Active")
            else:
                st.error("🔴 Not Active")
        with col2:
            if st.button("⏻", key="toggle_status", help="Toggle system status"):
                st.session_state.system_active = not st.session_state.system_active
                st.rerun()
        
        st.markdown('<div style="margin: 10px 0;"></div>', unsafe_allow_html=True)
        
        # Bottom menu items
        if st.button("👤  Profile", key="profile", use_container_width=True):
            st.session_state.page = "Profile"
        
        if st.button("⚙️  Settings", key="settings", use_container_width=True):
            st.session_state.page = "Settings"
        
        if st.button("🚪  Log Out", key="logout", use_container_width=True):
            st.session_state.page = "Logout"
    
    # Get current page from session state
    if 'page' not in st.session_state:
        st.session_state.page = "Home"
    
    return st.session_state.page
