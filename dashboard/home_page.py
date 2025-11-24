"""dashboard.home_page

Home page component for Warden dashboard
"""

import streamlit as st
import pandas as pd
import json
from pathlib import Path
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
import random


def get_mock_alerts():
    """Generate mock alerts for display"""
    mock_alerts = [
        {
            'timestamp': (datetime.now() - timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S'),
            'alert_type': 'Port Scan Detected',
            'source_ip': '192.168.1.105',
            'destination_ip': '192.168.1.1',
            'severity': 'high',
            'description': 'Multiple connection attempts detected from single source',
            'confidence': 0.95,
            'protocol': 'TCP'
        },
        {
            'timestamp': (datetime.now() - timedelta(minutes=15)).strftime('%Y-%m-%d %H:%M:%S'),
            'alert_type': 'Anomalous Traffic Pattern',
            'source_ip': '192.168.1.87',
            'destination_ip': '8.8.8.8',
            'severity': 'medium',
            'description': 'Unusual traffic volume detected',
            'confidence': 0.78,
            'protocol': 'UDP'
        },
        {
            'timestamp': (datetime.now() - timedelta(minutes=32)).strftime('%Y-%m-%d %H:%M:%S'),
            'alert_type': 'Suspicious Connection',
            'source_ip': '192.168.1.54',
            'destination_ip': '45.142.120.23',
            'severity': 'high',
            'description': 'Connection to known malicious IP detected',
            'confidence': 0.89,
            'protocol': 'TCP'
        },
        {
            'timestamp': (datetime.now() - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S'),
            'alert_type': 'Brute Force Attempt',
            'source_ip': '10.0.0.45',
            'destination_ip': '192.168.1.1',
            'severity': 'high',
            'description': 'Multiple failed authentication attempts',
            'confidence': 0.92,
            'protocol': 'SSH'
        },
        {
            'timestamp': (datetime.now() - timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S'),
            'alert_type': 'Data Exfiltration',
            'source_ip': '192.168.1.78',
            'destination_ip': '185.220.101.32',
            'severity': 'critical',
            'description': 'Large data transfer to external destination',
            'confidence': 0.87,
            'protocol': 'HTTPS'
        }
    ]
    return mock_alerts


def load_data():
    """Load data from logs"""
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


def render_header():
    """Render the page header with network info"""
    st.markdown("<h1 style='color: #90caf9; margin-bottom: 10px;'>Network: Warden-MainNet (192.168.1.0/24)</h1>", unsafe_allow_html=True)
    st.markdown("---")


def render_network_health():
    """Render network health indicator"""
    # Calculate health score (mock calculation for now)
    # Will be replaced with real metrics later
    health_score = random.randint(65, 95)
    
    # Determine health status
    if health_score >= 80:
        status = "Ottimo"
        status_color = "#4caf50"
        icon = "✅"
    elif health_score >= 50:
        status = "Moderato"
        status_color = "#ff9800"
        icon = "⚠️"
    else:
        status = "Grave"
        status_color = "#f44336"
        icon = "🚨"
    
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px;'>🏥 Network Health</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Health score gauge
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=health_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Health Score", 'font': {'color': '#90caf9'}},
            gauge={
                'axis': {'range': [0, 100], 'tickcolor': '#90caf9'},
                'bar': {'color': status_color},
                'bgcolor': '#132f4c',
                'borderwidth': 2,
                'bordercolor': '#2e5a8a',
                'steps': [
                    {'range': [0, 50], 'color': '#1a1a1a'},
                    {'range': [50, 80], 'color': '#2a2a2a'},
                    {'range': [80, 100], 'color': '#3a3a3a'}
                ],
                'threshold': {
                    'line': {'color': '#64b5f6', 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ))
        
        fig.update_layout(
            height=250,
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font={'color': '#e3f2fd', 'size': 12}
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown(f"""
            <div style='background-color: #132f4c; padding: 30px; border-radius: 10px; border: 2px solid {status_color}; height: 250px; display: flex; flex-direction: column; justify-content: space-around;'>
                <div style='text-align: center;'>
                    <h2 style='color: {status_color}; margin: 0; font-size: 32px;'>{icon} {status}</h2>
                </div>
                <div style='text-align: center;'>
                    <p style='color: #e3f2fd; font-size: 56px; font-weight: bold; margin: 0; line-height: 1;'>{health_score}/100</p>
                </div>
                <hr style='border: none; border-top: 1px solid #2e5a8a; margin: 10px 0;'>
                <div style='padding: 0 10px;'>
                    <p style='color: #90caf9; margin: 8px 0; font-size: 14px;'>📊 Latency: <span style='color: #64b5f6; float: right;'>12ms</span></p>
                    <p style='color: #90caf9; margin: 8px 0; font-size: 14px;'>📈 Bandwidth Usage: <span style='color: #64b5f6; float: right;'>34%</span></p>
                    <p style='color: #90caf9; margin: 8px 0; font-size: 14px;'>🔒 Security Level: <span style='color: {status_color}; float: right;'>{status}</span></p>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")


def render_connected_devices():
    """Render connected devices/IPs statistics"""
    # Mock data for connected devices
    mock_devices = [
        {'ip': '192.168.1.1', 'hostname': 'Router', 'packets': 15420, 'status': 'active'},
        {'ip': '192.168.1.10', 'hostname': 'Server-01', 'packets': 8945, 'status': 'active'},
        {'ip': '192.168.1.54', 'hostname': 'Workstation-A', 'packets': 5632, 'status': 'active'},
        {'ip': '192.168.1.78', 'hostname': 'Workstation-B', 'packets': 4521, 'status': 'warning'},
        {'ip': '192.168.1.87', 'hostname': 'IoT-Device', 'packets': 3215, 'status': 'active'},
        {'ip': '192.168.1.105', 'hostname': 'Unknown', 'packets': 2890, 'status': 'suspicious'},
        {'ip': '10.0.0.45', 'hostname': 'External', 'packets': 1234, 'status': 'suspicious'},
    ]
    
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px;'>🌐 Connected Devices</h3>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total IPs", len(mock_devices), "Active")
    with col2:
        active_count = sum(1 for d in mock_devices if d['status'] == 'active')
        st.metric("Active", active_count, "Normal")
    with col3:
        warning_count = sum(1 for d in mock_devices if d['status'] == 'warning')
        st.metric("Warning", warning_count, "⚠️")
    with col4:
        suspicious_count = sum(1 for d in mock_devices if d['status'] == 'suspicious')
        st.metric("Suspicious", suspicious_count, "🚨")
    
    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
    
    # Device table
    df_devices = pd.DataFrame(mock_devices)
    
    # Style the dataframe
    def style_status(val):
        if val == 'active':
            return 'background-color: #1b5e20; color: white;'
        elif val == 'warning':
            return 'background-color: #e65100; color: white;'
        elif val == 'suspicious':
            return 'background-color: #b71c1c; color: white;'
        return ''
    
    styled_df = df_devices.style.applymap(style_status, subset=['status'])
    
    st.dataframe(
        df_devices,
        use_container_width=True,
        column_config={
            'ip': st.column_config.TextColumn('IP Address', width='medium'),
            'hostname': st.column_config.TextColumn('Hostname', width='medium'),
            'packets': st.column_config.NumberColumn('Packets', width='small', format='%d'),
            'status': st.column_config.TextColumn('Status', width='small')
        }
    )
    
    st.markdown("---")


def render_traffic_statistics():
    """Render network traffic statistics"""
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px;'>📊 Traffic Statistics</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Protocol distribution
        protocols = {'TCP': 45.2, 'UDP': 28.5, 'ICMP': 12.3, 'HTTP': 8.7, 'HTTPS': 5.3}
        
        fig = px.pie(
            values=list(protocols.values()),
            names=list(protocols.keys()),
            title="Protocol Distribution",
            color_discrete_sequence=px.colors.sequential.Blues_r
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#e3f2fd',
            title_font_color='#90caf9'
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Traffic over time (last 24 hours)
        hours = [f"{i:02d}:00" for i in range(24)]
        traffic_data = [random.randint(500, 2000) for _ in range(24)]
        
        fig = px.line(
            x=hours,
            y=traffic_data,
            title="Traffic Volume (Last 24h)",
            labels={'x': 'Time', 'y': 'Packets'},
            color_discrete_sequence=['#64b5f6']
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#e3f2fd',
            title_font_color='#90caf9',
            xaxis=dict(gridcolor='#2e5a8a'),
            yaxis=dict(gridcolor='#2e5a8a'),
            showlegend=False
        )
        fig.update_traces(line=dict(width=3))
        st.plotly_chart(fig, use_container_width=True)
    
    # Traffic metrics
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Packets", "124.5K", "+12%")
    with col2:
        st.metric("Data Transfer", "8.2 GB", "+5%")
    with col3:
        st.metric("Avg Packet Size", "1.2 KB", "-2%")
    with col4:
        st.metric("Peak Traffic", "2.1K pps", "18:30")
    with col5:
        st.metric("Bandwidth", "45 Mbps", "Normal")
    
    st.markdown("---")


def render_recent_alerts():
    """Render recent alerts (last 5)"""
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px;'>🚨 Recent Alerts (Last 5)</h3>", unsafe_allow_html=True)
    
    alerts = get_mock_alerts()
    
    for alert in alerts:
        severity = alert['severity']
        
        # Severity colors and icons
        if severity == 'critical':
            border_color = "#d32f2f"
            icon = "🔴"
        elif severity == 'high':
            border_color = "#f57c00"
            icon = "🟠"
        elif severity == 'medium':
            border_color = "#fbc02d"
            icon = "🟡"
        else:
            border_color = "#388e3c"
            icon = "🟢"
        
        st.markdown(f"""
            <div style='background-color: #132f4c; padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid {border_color};'>
                <div style='display: flex; justify-content: space-between; align-items: center;'>
                    <div style='flex: 1;'>
                        <h4 style='color: #64b5f6; margin: 0 0 8px 0;'>{icon} {alert['alert_type']}</h4>
                        <p style='color: #b0c4de; margin: 5px 0;'><strong>Source:</strong> {alert['source_ip']} → <strong>Dest:</strong> {alert['destination_ip']}</p>
                        <p style='color: #90caf9; margin: 5px 0; font-size: 14px;'>{alert['description']}</p>
                    </div>
                    <div style='text-align: right; padding-left: 20px;'>
                        <p style='color: #64b5f6; margin: 5px 0; font-size: 12px;'>{alert['timestamp']}</p>
                        <p style='color: #90caf9; margin: 5px 0;'><strong>Confidence:</strong> {alert['confidence']:.0%}</p>
                        <p style='color: {border_color}; margin: 5px 0; font-weight: bold;'>{alert['severity'].upper()}</p>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")


def render_home():
    """Render the complete home page"""
    # Load data
    traffic_df, alerts_df = load_data()
    
    # Render all sections
    render_header()
    
    # Network health and connected devices
    render_network_health()
    render_connected_devices()
    
    # Traffic statistics
    render_traffic_statistics()
    
    # Recent alerts
    render_recent_alerts()

