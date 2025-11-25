"""dashboard.alert_page

Alert management page component for Warden dashboard
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import random


def get_mock_alerts_full():
    """Generate full list of mock alerts"""
    alert_types = [
        'Port Scan Detected',
        'Anomalous Traffic Pattern',
        'Suspicious Connection',
        'Brute Force Attempt',
        'Data Exfiltration',
        'DDoS Attack',
        'Malware Communication',
        'Unauthorized Access',
        'SQL Injection Attempt',
        'XSS Attack Detected'
    ]
    
    severities = ['critical', 'high', 'medium', 'low']
    protocols = ['TCP', 'UDP', 'ICMP', 'HTTP', 'HTTPS', 'SSH', 'FTP', 'DNS']
    statuses = ['Active', 'Investigating', 'Resolved', 'False Positive']
    
    mock_alerts = []
    
    # Generate 50 mock alerts
    for i in range(50):
        hours_ago = random.randint(0, 72)
        severity = random.choice(severities)
        
        alert = {
            'id': f'ALT-{1000 + i}',
            'timestamp': (datetime.now() - timedelta(hours=hours_ago)).strftime('%Y-%m-%d %H:%M:%S'),
            'alert_type': random.choice(alert_types),
            'source_ip': f'192.168.{random.randint(1, 255)}.{random.randint(1, 255)}',
            'destination_ip': f'{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}.{random.randint(1, 255)}',
            'severity': severity,
            'description': f'Detected suspicious activity from source IP',
            'confidence': random.uniform(0.65, 0.99),
            'protocol': random.choice(protocols),
            'status': random.choice(statuses),
            'port': random.randint(1, 65535)
        }
        mock_alerts.append(alert)
    
    return mock_alerts


def render_alert_filters():
    """Render filter controls"""
    st.markdown("<h3 style='color: #90caf9;'>🔍 Filters</h3>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        severity_filter = st.multiselect(
            "Severity",
            options=['critical', 'high', 'medium', 'low'],
            default=[]
        )
    
    with col2:
        status_filter = st.multiselect(
            "Status",
            options=['Active', 'Investigating', 'Resolved', 'False Positive'],
            default=[]
        )
    
    with col3:
        protocol_filter = st.multiselect(
            "Protocol",
            options=['TCP', 'UDP', 'ICMP', 'HTTP', 'HTTPS', 'SSH', 'FTP', 'DNS'],
            default=[]
        )
    
    with col4:
        date_range = st.selectbox(
            "Time Range",
            options=['Last 24 hours', 'Last 7 days', 'Last 30 days', 'All time'],
            index=3
        )
    
    # Search box
    search_query = st.text_input("🔎 Search by IP, Alert Type, or Alert ID", placeholder="e.g., 192.168.1.105 or Port Scan")
    
    st.markdown("---")
    
    return severity_filter, status_filter, protocol_filter, date_range, search_query


def filter_alerts(alerts, severity_filter, status_filter, protocol_filter, date_range, search_query):
    """Apply filters to alerts"""
    df = pd.DataFrame(alerts)
    
    # Apply severity filter (only if filter is active)
    if severity_filter:
        df = df[df['severity'].isin(severity_filter)]
    
    # Apply status filter (only if filter is active)
    if status_filter:
        df = df[df['status'].isin(status_filter)]
    
    # Apply protocol filter (only if filter is active)
    if protocol_filter:
        df = df[df['protocol'].isin(protocol_filter)]
    
    # Apply date range filter
    df['timestamp_dt'] = pd.to_datetime(df['timestamp'])
    now = datetime.now()
    
    if date_range == 'Last 24 hours':
        cutoff = now - timedelta(hours=24)
        df = df[df['timestamp_dt'] >= cutoff]
    elif date_range == 'Last 7 days':
        cutoff = now - timedelta(days=7)
        df = df[df['timestamp_dt'] >= cutoff]
    elif date_range == 'Last 30 days':
        cutoff = now - timedelta(days=30)
        df = df[df['timestamp_dt'] >= cutoff]
    
    # Apply search query
    if search_query:
        search_lower = search_query.lower()
        df = df[
            df['source_ip'].str.contains(search_query, case=False, na=False) |
            df['destination_ip'].str.contains(search_query, case=False, na=False) |
            df['alert_type'].str.contains(search_query, case=False, na=False) |
            df['id'].str.contains(search_query, case=False, na=False)
        ]
    
    return df.sort_values('timestamp_dt', ascending=False)


def render_alert_stats(df):
    """Render alert statistics"""
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Alerts", len(df))
    
    with col2:
        critical_count = len(df[df['severity'] == 'critical'])
        st.metric("Critical", critical_count, delta=f"{critical_count} 🔴" if critical_count > 0 else "0")
    
    with col3:
        high_count = len(df[df['severity'] == 'high'])
        st.metric("High", high_count, delta=f"{high_count} 🟠" if high_count > 0 else "0")
    
    with col4:
        active_count = len(df[df['status'] == 'Active'])
        st.metric("Active", active_count, delta=f"{active_count} 🚨" if active_count > 0 else "0")
    
    with col5:
        resolved_count = len(df[df['status'] == 'Resolved'])
        st.metric("Resolved", resolved_count, delta=f"{resolved_count} ✅" if resolved_count > 0 else "0")
    
    st.markdown("---")


def get_severity_color(severity):
    """Get color for severity level"""
    colors = {
        'critical': '#d32f2f',
        'high': '#f57c00',
        'medium': '#fbc02d',
        'low': '#388e3c'
    }
    return colors.get(severity, '#90caf9')


def get_severity_icon(severity):
    """Get icon for severity level"""
    icons = {
        'critical': '🔴',
        'high': '🟠',
        'medium': '🟡',
        'low': '🟢'
    }
    return icons.get(severity, '⚪')


def get_status_color(status):
    """Get color for status"""
    colors = {
        'Active': '#f44336',
        'Investigating': '#ff9800',
        'Resolved': '#4caf50',
        'False Positive': '#9e9e9e'
    }
    return colors.get(status, '#90caf9')


def render_alert_list(df):
    """Render list of alerts with load more functionality"""
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px;'>🚨 Alert List</h3>", unsafe_allow_html=True)
    
    if len(df) == 0:
        st.info("No alerts match the selected filters.")
        return
    
    # Initialize session state for number of alerts to show
    if 'alerts_to_show' not in st.session_state:
        st.session_state.alerts_to_show = 10
    
    # Get alerts to display
    alerts_per_load = 10
    current_count = min(st.session_state.alerts_to_show, len(df))
    display_alerts = df.iloc[:current_count]
    
    # Display alerts
    for idx, alert in display_alerts.iterrows():
        severity_color = get_severity_color(alert['severity'])
        severity_icon = get_severity_icon(alert['severity'])
        status_color = get_status_color(alert['status'])
        
        with st.expander(f"{severity_icon} {alert['id']} - {alert['alert_type']} ({alert['timestamp']})"):
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.markdown(f"""
                    <div style='background-color: #132f4c; padding: 15px; border-radius: 8px; border-left: 4px solid {severity_color};'>
                        <h4 style='color: #64b5f6; margin-top: 0;'>{alert['alert_type']}</h4>
                        <p style='color: #b0c4de; margin: 5px 0;'><strong>Description:</strong> {alert['description']}</p>
                        <p style='color: #90caf9; margin: 5px 0;'><strong>Source IP:</strong> {alert['source_ip']}</p>
                        <p style='color: #90caf9; margin: 5px 0;'><strong>Destination IP:</strong> {alert['destination_ip']}</p>
                        <p style='color: #90caf9; margin: 5px 0;'><strong>Protocol:</strong> {alert['protocol']} | <strong>Port:</strong> {alert['port']}</p>
                        <p style='color: #90caf9; margin: 5px 0;'><strong>Confidence:</strong> {alert['confidence']:.1%}</p>
                    </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                    <div style='background-color: #0e2a47; padding: 15px; border-radius: 8px; text-align: center;'>
                        <p style='color: #90caf9; margin: 5px 0;'><strong>Alert ID</strong></p>
                        <p style='color: #64b5f6; font-size: 20px; margin: 5px 0;'>{alert['id']}</p>
                        <hr style='border-color: #2e5a8a; margin: 10px 0;'>
                        <p style='color: #90caf9; margin: 5px 0;'><strong>Severity</strong></p>
                        <p style='color: {severity_color}; font-size: 18px; font-weight: bold; margin: 5px 0; text-transform: uppercase;'>{alert['severity']}</p>
                        <hr style='border-color: #2e5a8a; margin: 10px 0;'>
                        <p style='color: #90caf9; margin: 5px 0;'><strong>Status</strong></p>
                        <p style='color: {status_color}; font-size: 16px; font-weight: bold; margin: 5px 0;'>{alert['status']}</p>
                    </div>
                """, unsafe_allow_html=True)
                
                st.markdown("<div style='margin-top: 15px;'></div>", unsafe_allow_html=True)
                
                # Action buttons
                col_a, col_b = st.columns(2)
                with col_a:
                    if st.button("📋 Details", key=f"details_{alert['id']}", use_container_width=True):
                        st.info(f"Viewing details for {alert['id']}")
                with col_b:
                    if st.button("✅ Resolve", key=f"resolve_{alert['id']}", use_container_width=True):
                        st.success(f"Alert {alert['id']} marked as resolved")
    
    # Show "Load More" button if there are more alerts
    if current_count < len(df):
        remaining = len(df) - current_count
        st.markdown("<div style='text-align: center; margin: 30px 0;'>", unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button(f"📥 Load More ({min(alerts_per_load, remaining)} of {remaining} remaining)", 
                        type="primary", use_container_width=True, key="load_more_btn"):
                st.session_state.alerts_to_show += alerts_per_load
                st.rerun()
        
        st.markdown("</div>", unsafe_allow_html=True)
    else:
        # All alerts loaded
        st.markdown("""
            <div style='text-align: center; padding: 20px; color: #90caf9;'>
                <p style='font-size: 16px;'>✅ All alerts loaded ({} total)</p>
            </div>
        """.format(len(df)), unsafe_allow_html=True)


def render_alert_page():
    """Render the complete alert page"""
    st.markdown("<h1 style='color: #90caf9; margin-bottom: 10px;'>🚨 Alert Management</h1>", unsafe_allow_html=True)
    st.markdown("<p style='color: #b0c4de;'>Monitor and manage security alerts detected by Warden</p>", unsafe_allow_html=True)
    st.markdown("---")
    
    # Get all mock alerts
    all_alerts = get_mock_alerts_full()
    
    # Render filters
    severity_filter, status_filter, protocol_filter, date_range, search_query = render_alert_filters()
    
    # Reset alerts_to_show when filters change
    filter_key = f"{severity_filter}_{status_filter}_{protocol_filter}_{date_range}_{search_query}"
    if 'last_filter_key' not in st.session_state or st.session_state.last_filter_key != filter_key:
        st.session_state.alerts_to_show = 10
        st.session_state.last_filter_key = filter_key
    
    # Filter alerts
    filtered_df = filter_alerts(all_alerts, severity_filter, status_filter, protocol_filter, date_range, search_query)
    
    # Render statistics
    render_alert_stats(filtered_df)
    
    # Render alert list
    render_alert_list(filtered_df)
