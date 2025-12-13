"""dashboard.home_page

Home page component for Warden dashboard
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from data_loader import (
    get_statistics,
    get_recent_alerts,
    get_devices,
    get_protocol_distribution,
    get_traffic_timeline
)

# Mock data for demonstration
def get_mock_statistics():
    """Get mock statistics for demonstration"""
    return {
        'total_packets': 1_245_890,
        'total_alerts': 243,
        'malicious_packets': 1_847,
        'active_devices': 47,
        'blocked_ips': 12
    }

def get_mock_alerts():
    """Get mock alerts for demonstration"""
    return [
        {
            'id': 1,
            'source_ip': '192.168.1.105',
            'alert_type': 'Port Scan Detected',
            'description': 'Multiple port scanning attempts detected from source IP',
            'severity': 'critical',
            'resolved': False,
            'timestamp': (datetime.now() - timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            'id': 2,
            'source_ip': '10.0.0.42',
            'alert_type': 'Suspicious Traffic Pattern',
            'description': 'Unusual data exfiltration pattern detected',
            'severity': 'high',
            'resolved': False,
            'timestamp': (datetime.now() - timedelta(minutes=15)).strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            'id': 3,
            'source_ip': '172.16.0.88',
            'alert_type': 'DDoS Attack',
            'description': 'Potential DDoS attack with 50k+ requests per second',
            'severity': 'critical',
            'resolved': False,
            'timestamp': (datetime.now() - timedelta(minutes=32)).strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            'id': 4,
            'source_ip': '192.168.1.200',
            'alert_type': 'Malware Signature Match',
            'description': 'Known malware signature detected in network traffic',
            'severity': 'high',
            'resolved': True,
            'timestamp': (datetime.now() - timedelta(hours=1)).strftime('%Y-%m-%d %H:%M:%S')
        },
        {
            'id': 5,
            'source_ip': '10.0.0.15',
            'alert_type': 'Brute Force Attempt',
            'description': 'Multiple failed SSH login attempts detected',
            'severity': 'medium',
            'resolved': False,
            'timestamp': (datetime.now() - timedelta(hours=2)).strftime('%Y-%m-%d %H:%M:%S')
        }
    ]

def get_mock_devices():
    """Get mock devices for demonstration"""
    return [
        {
            'ip': '192.168.1.105',
            'packet_count': 45_230,
            'malicious_count': 128,
            'last_seen': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'suspicious'
        },
        {
            'ip': '192.168.1.100',
            'packet_count': 127_450,
            'malicious_count': 0,
            'last_seen': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'active'
        },
        {
            'ip': '10.0.0.42',
            'packet_count': 89_320,
            'malicious_count': 456,
            'last_seen': (datetime.now() - timedelta(minutes=5)).strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'suspicious'
        },
        {
            'ip': '10.0.0.50',
            'packet_count': 234_890,
            'malicious_count': 0,
            'last_seen': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'active'
        },
        {
            'ip': '172.16.0.88',
            'packet_count': 567_120,
            'malicious_count': 1_203,
            'last_seen': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'suspicious'
        },
        {
            'ip': '172.16.0.10',
            'packet_count': 156_780,
            'malicious_count': 0,
            'last_seen': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'status': 'active'
        }
    ]

def load_data():
    """Load data from database or mock data if unavailable"""
    try:
        stats = get_statistics()
        alerts = get_recent_alerts(limit=50)
        devices = get_devices(limit=100)
        
        # If empty results, use mock data
        if not alerts or stats['total_packets'] == 0:
            stats = get_mock_statistics()
            alerts = get_mock_alerts()
            devices = get_mock_devices()
    except:
        # Use mock data if database connection fails
        stats = get_mock_statistics()
        alerts = get_mock_alerts()
        devices = get_mock_devices()
    
    return stats, alerts, devices


def render_header():
    """Render the page header with network info"""
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.markdown("<h1 style='color: #90caf9; margin-bottom: 5px;'>🛡️ Network Security Dashboard</h1>", unsafe_allow_html=True)
        st.markdown("<p style='color: #64b5f6; margin-top: 0; font-size: 14px;'>Network: Warden-MainNet (192.168.1.0/24)</p>", unsafe_allow_html=True)
    
    with col2:
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        st.markdown(f"<p style='color: #b0c4de; text-align: right; font-size: 12px;'>Last updated: {current_time}</p>", unsafe_allow_html=True)
    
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
    
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px; margin-bottom: 15px;'>🏥 Network Health Status</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        # Health score gauge
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=health_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Health Score", 'font': {'color': '#90caf9', 'size': 14}},
            number={'suffix': "%", 'font': {'size': 28, 'color': status_color}},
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
            height=300,
            margin=dict(l=20, r=20, t=20, b=20),
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font={'color': '#e3f2fd', 'size': 11}
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown(f"""
            <div style='background-color: #132f4c; padding: 30px; border-radius: 10px; border: 2px solid {status_color}; height: 300px; display: flex; flex-direction: column; justify-content: space-around;'>
                <div style='text-align: center;'>
                    <h2 style='color: {status_color}; margin: 0; font-size: 28px;'>{icon} {status}</h2>
                </div>
                
                <div style='background-color: #0a1929; padding: 15px; border-radius: 8px;'>
                    <div style='display: flex; justify-content: space-between; align-items: center; margin: 12px 0;'>
                        <span style='color: #90caf9;'>📊 Latency</span>
                        <span style='color: #4caf50; font-weight: bold;'>12ms</span>
                    </div>
                    <div style='display: flex; justify-content: space-between; align-items: center; margin: 12px 0;'>
                        <span style='color: #90caf9;'>📈 Bandwidth Usage</span>
                        <span style='color: #64b5f6; font-weight: bold;'>34%</span>
                    </div>
                    <div style='display: flex; justify-content: space-between; align-items: center; margin: 12px 0;'>
                        <span style='color: #90caf9;'>🔒 Security Level</span>
                        <span style='color: {status_color}; font-weight: bold;'>{status}</span>
                    </div>
                    <div style='display: flex; justify-content: space-between; align-items: center; margin: 12px 0;'>
                        <span style='color: #90caf9;'>⚡ Uptime</span>
                        <span style='color: #4caf50; font-weight: bold;'>99.8%</span>
                    </div>
                </div>
                
                <div style='text-align: center; padding-top: 10px; border-top: 1px solid #2e5a8a;'>
                    <p style='color: #b0c4de; margin: 8px 0; font-size: 12px;'>Devices Monitored: <span style='color: #64b5f6; font-weight: bold;'>47</span></p>
                    <p style='color: #b0c4de; margin: 8px 0; font-size: 12px;'>Blocked IPs: <span style='color: #f44336; font-weight: bold;'>12</span></p>
                </div>
            </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")

def render_connected_devices(devices):
    """Render connected devices/IPs statistics"""
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px; margin-bottom: 15px;'>🌐 Connected Devices & IP Analysis</h3>", unsafe_allow_html=True)
    
    col1, col2, col3, col4 = st.columns(4)
    
    active_devices = [d for d in devices if d['status'] == 'active']
    suspicious_devices = [d for d in devices if d['status'] == 'suspicious']
    
    with col1:
        st.metric("Total IPs", len(devices), f"+{len(devices)}")
    with col2:
        st.metric("Active", len(active_devices), "✅ Normal")
    with col3:
        malicious_devices = [d for d in devices if d['malicious_count'] > 0]
        st.metric("Malicious", len(malicious_devices), f"⚠️ {len(malicious_devices)}")
    with col4:
        st.metric("Suspicious", len(suspicious_devices), f"🚨 {len(suspicious_devices)}")
    
    st.markdown("<div style='margin-top: 20px;'></div>", unsafe_allow_html=True)
    
    # Device table with better styling
    devices_data = []
    for d in devices:
        devices_data.append({
            'IP Address': d['ip'],
            'Total Packets': d['packet_count'],
            'Malicious': d['malicious_count'],
            'Last Seen': d['last_seen'],
            'Status': '🟢 Active' if d['status'] == 'active' else '🔴 Suspicious'
        })
    
    df_devices = pd.DataFrame(devices_data)
    
    st.dataframe(
        df_devices,
        use_container_width=True,
        hide_index=True,
        column_config={
            'IP Address': st.column_config.TextColumn('IP Address', width='medium'),
            'Total Packets': st.column_config.NumberColumn('Total Packets', width='small', format='%d'),
            'Malicious': st.column_config.NumberColumn('Malicious', width='small', format='%d'),
            'Last Seen': st.column_config.TextColumn('Last Seen', width='medium'),
            'Status': st.column_config.TextColumn('Status', width='small')
        }
    )
    
    st.markdown("---")


def render_traffic_statistics():
    """Render network traffic statistics"""
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px; margin-bottom: 15px;'>📊 Traffic Statistics & Analysis</h3>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Protocol distribution mock data
        protocols = {
            'TCP': 45,
            'UDP': 30,
            'ICMP': 12,
            'DNS': 8,
            'HTTPS': 5
        }
        
        fig = px.pie(
            values=list(protocols.values()),
            names=list(protocols.keys()),
            title="Protocol Distribution",
            color_discrete_sequence=['#2196f3', '#03a9f4', '#00bcd4', '#009688', '#4caf50']
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#e3f2fd',
            title_font_color='#90caf9',
            title_font_size=14,
            height=350,
            margin=dict(l=10, r=10, t=40, b=10)
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Traffic over time (last 24 hours) - mock data
        hours = [(datetime.now() - timedelta(hours=i)).strftime('%H:00') for i in range(24, 0, -1)]
        traffic_counts = [
            12000, 15000, 18000, 22000, 25000, 28000, 31000, 35000,
            42000, 48000, 52000, 56000, 61000, 58000, 55000, 52000,
            48000, 45000, 42000, 39000, 35000, 32000, 28000, 25000
        ]
        
        fig = px.line(
            x=hours,
            y=traffic_counts,
            title="Traffic Volume (Last 24 Hours)",
            labels={'x': 'Hour', 'y': 'Packets'},
            color_discrete_sequence=['#64b5f6']
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#e3f2fd',
            title_font_color='#90caf9',
            title_font_size=14,
            xaxis=dict(gridcolor='#2e5a8a'),
            yaxis=dict(gridcolor='#2e5a8a'),
            showlegend=False,
            height=350,
            margin=dict(l=10, r=10, t=40, b=10)
        )
        fig.update_xaxes(tickangle=-45)
        fig.update_traces(line=dict(width=3), fill='tozeroy', fillcolor='rgba(100, 181, 246, 0.2)')
        st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")


def render_recent_alerts(alerts):
    """Render recent alerts (last 5)"""
    st.markdown("<h3 style='color: #90caf9; margin-top: 20px; margin-bottom: 15px;'>🚨 Recent Security Alerts</h3>", unsafe_allow_html=True)
    
    if not alerts:
        st.info("No alerts available")
        return
    
    # Display only last 5 alerts
    recent_alerts = alerts[:5]
    
    # Create tabs for different severity levels
    unresolved_alerts = [a for a in recent_alerts if not a['resolved']]
    resolved_alerts = [a for a in recent_alerts if a['resolved']]
    
    tab1, tab2 = st.tabs(["Active Alerts (" + str(len(unresolved_alerts)) + ")", "Resolved Alerts (" + str(len(resolved_alerts)) + ")"])
    
    with tab1:
        if unresolved_alerts:
            for alert in unresolved_alerts:
                severity = alert['severity']
                
                # Severity colors and icons
                if severity == 'critical':
                    border_color = "#d32f2f"
                    icon = "🔴"
                    bg_color = "rgba(211, 47, 47, 0.1)"
                elif severity == 'high':
                    border_color = "#f57c00"
                    icon = "🟠"
                    bg_color = "rgba(245, 124, 0, 0.1)"
                elif severity == 'medium':
                    border_color = "#fbc02d"
                    icon = "🟡"
                    bg_color = "rgba(251, 192, 45, 0.1)"
                else:
                    border_color = "#388e3c"
                    icon = "🟢"
                    bg_color = "rgba(56, 142, 60, 0.1)"
                
                st.markdown(f"""
                    <div style='background-color: {bg_color}; padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid {border_color};'>
                        <div style='display: flex; justify-content: space-between; align-items: flex-start;'>
                            <div style='flex: 1;'>
                                <h4 style='color: #64b5f6; margin: 0 0 8px 0;'>{icon} {alert.get('alert_type', 'Alert')}</h4>
                                <p style='color: #b0c4de; margin: 5px 0; font-weight: bold;'>Source: <span style='color: {border_color};'>{alert['source_ip']}</span></p>
                                <p style='color: #90caf9; margin: 5px 0; font-size: 14px;'>{alert.get('description', 'Suspicious activity detected')}</p>
                            </div>
                            <div style='text-align: right; padding-left: 20px;'>
                                <p style='color: #64b5f6; margin: 5px 0; font-size: 12px;'>{alert['timestamp']}</p>
                                <p style='color: {border_color}; margin: 5px 0; font-weight: bold; font-size: 12px;'>⚠️ {severity.upper()}</p>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.success("✅ No active alerts!")
    
    with tab2:
        if resolved_alerts:
            for alert in resolved_alerts:
                st.markdown(f"""
                    <div style='background-color: rgba(76, 175, 80, 0.1); padding: 15px; margin: 10px 0; border-radius: 8px; border-left: 4px solid #4caf50; opacity: 0.7;'>
                        <div style='display: flex; justify-content: space-between; align-items: flex-start;'>
                            <div style='flex: 1;'>
                                <h4 style='color: #64b5f6; margin: 0 0 8px 0;'>✅ {alert.get('alert_type', 'Alert')}</h4>
                                <p style='color: #b0c4de; margin: 5px 0; font-weight: bold;'>Source: <span style='color: #4caf50;'>{alert['source_ip']}</span></p>
                                <p style='color: #90caf9; margin: 5px 0; font-size: 14px;'>{alert.get('description', 'Alert resolved')}</p>
                            </div>
                            <div style='text-align: right; padding-left: 20px;'>
                                <p style='color: #64b5f6; margin: 5px 0; font-size: 12px;'>{alert['timestamp']}</p>
                                <p style='color: #4caf50; margin: 5px 0; font-weight: bold; font-size: 12px;'>✓ RESOLVED</p>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        else:
            st.info("No resolved alerts")
    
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

