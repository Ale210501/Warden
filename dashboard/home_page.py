"""dashboard.home_page

Home page component for Warden dashboard
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from dashboard.data_loader import (
    get_statistics,
    get_recent_alerts,
    get_devices,
    get_protocol_distribution,
    get_traffic_timeline
)

def load_data():
    """Load data from database"""
    stats = get_statistics()
    alerts = get_recent_alerts(limit=50)
    devices = get_devices(limit=100)
    
    return stats, alerts, devices


def render_header():
    """Render the page header with network info"""
    st.markdown("<h1 style='color: #90caf9; margin-bottom: 10px;'>Network: Warden-MainNet (192.168.1.0/24)</h1>", unsafe_allow_html=True)
    st.markdown("---")

def render_network_health(stats):
    """Render network health indicator"""
    # Calculate health score based on real metrics
    total = stats['total_packets']
    malicious = stats['malicious_packets']
    
    if total > 0:
        malicious_percentage = (malicious / total) * 100
        health_score = max(0, int(100 - malicious_percentage * 2))
    else:
        health_score = 100
    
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

def render_connected_devices(devices):
    """Render connected devices/IPs statistics"""
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px;'>🌐 Connected Devices</h3>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    active_devices = [d for d in devices if d['status'] == 'active']
    suspicious_devices = [d for d in devices if d['status'] == 'suspicious']
    
    with col1:
        st.metric("Total IPs", len(devices), "Active")
    with col2:
        st.metric("Active", len(active_devices), "Normal")
    with col3:
        malicious_devices = [d for d in devices if d['malicious_count'] > 0]
        st.metric("Malicious", len(malicious_devices), "⚠️")
    with col4:
        st.metric("Suspicious", len(suspicious_devices), "🚨")
    
    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
    
    # Device table
    devices_data = []
    for d in devices:
        devices_data.append({
            'ip': d['ip'],
            'packets': d['packet_count'],
            'malicious': d['malicious_count'],
            'last_seen': d['last_seen'],
            'status': d['status']
        })
    
    df_devices = pd.DataFrame(devices_data)
    
    st.dataframe(
        df_devices,
        use_container_width=True,
        column_config={
            'ip': st.column_config.TextColumn('IP Address', width='medium'),
            'packets': st.column_config.NumberColumn('Total Packets', width='small', format='%d'),
            'malicious': st.column_config.NumberColumn('Malicious', width='small', format='%d'),
            'last_seen': st.column_config.TextColumn('Last Seen', width='medium'),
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
        protocols = get_protocol_distribution()
        
        if protocols:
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
        else:
            st.info("No protocol data available")
    
    with col2:
        # Traffic over time (last 24 hours)
        timeline_data = get_traffic_timeline(24)
        
        if timeline_data:
            hours = [t['hour'] for t in timeline_data]
            traffic_counts = [t['total_packets'] for t in timeline_data]
            
            fig = px.line(
                x=hours,
                y=traffic_counts,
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
        else:
            st.info("No traffic timeline data available")
    
    st.markdown("---")


def render_recent_alerts(alerts):
    """Render recent alerts (last 5)"""
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px;'>🚨 Recent Alerts (Last 5)</h3>", unsafe_allow_html=True)
    
    if not alerts:
        st.info("No alerts available")
        return
    
    # Display only last 5 alerts
    recent_alerts = alerts[:5]
    
    for alert in recent_alerts:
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
                        <h4 style='color: #64b5f6; margin: 0 0 8px 0;'>{icon} {alert.get('alert_type', 'Alert')}</h4>
                        <p style='color: #b0c4de; margin: 5px 0;'><strong>Source:</strong> {alert['source_ip']}</p>
                        <p style='color: #90caf9; margin: 5px 0; font-size: 14px;'>{alert.get('description', 'Suspicious activity detected')}</p>
                    </div>
                    <div style='text-align: right; padding-left: 20px;'>
                        <p style='color: #64b5f6; margin: 5px 0; font-size: 12px;'>{alert['timestamp']}</p>
                        <p style='color: {border_color}; margin: 5px 0; font-weight: bold;'>{severity.upper()}</p>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")


def render_home():
    """Render the complete home page"""
    # Load data
    stats, alerts, devices = load_data()
    
    # Render all sections
    render_header()
    
    # Statistics cards
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px;'>📊 Network Overview</h3>", unsafe_allow_html=True)
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Packets", f"{stats['total_packets']:,}")
    with col2:
        st.metric("Total Alerts", f"{stats['total_alerts']:,}")
    with col3:
        st.metric("Malicious Packets", f"{stats['malicious_packets']:,}", delta_color="inverse")
    with col4:
        st.metric("Active Devices", f"{stats['active_devices']:,}")
    with col5:
        st.metric("Blocked IPs", f"{stats['blocked_ips']:,}", delta_color="off")
    
    st.markdown("---")
    
    # Network health and connected devices
    render_network_health(stats)
    render_connected_devices(devices)
    
    # Traffic statistics
    render_traffic_statistics()
    
    # Recent alerts
    render_recent_alerts(alerts)

