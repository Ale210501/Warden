"""dashboard.home_page

Home page component for Warden dashboard
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
import textwrap

# --- MOCK DATA (EXACTLY AS IN IMAGE) ---

def get_mock_statistics():
    """
    Returns the exact numbers shown in the screenshot.
    """
    return {
        'total_packets': 6,       # [1/6] in the log
        'total_alerts': 4,        # 4 Malicious packets
        'malicious_packets': 4,
        'active_devices': 12,     # Matches screenshot
        'blocked_ips': 4          # Matches screenshot
    }

def get_mock_packet_log():
    return [
        {'idx': 1, 'total': 6, 'src': '185.220.101.45:12345', 'dst': '192.168.1.1:22', 'db_id': 1, 'ai_verdict': 'MALICIOUS!', 'ai_type': 'ssh_bruteforce', 'confidence': 99.0, 'desc': 'Port Scan SSH - SYN flood', 'alert_id': 1, 'severity': 'CRITICAL', 'is_malicious': True},
        {'idx': 2, 'total': 6, 'src': '185.156.73.54:80', 'dst': '192.168.1.1:8080', 'db_id': 2, 'ai_verdict': 'MALICIOUS!', 'ai_type': 'http_flood', 'confidence': 99.0, 'desc': 'DDoS HTTP Flood', 'alert_id': 2, 'severity': 'CRITICAL', 'is_malicious': True},
        {'idx': 3, 'total': 6, 'src': '192.168.1.100:54321', 'dst': '8.8.8.8:53', 'db_id': 3, 'ai_verdict': 'Benign', 'ai_type': '', 'confidence': 20.4, 'desc': '', 'alert_id': None, 'severity': None, 'is_malicious': False},
        {'idx': 4, 'total': 6, 'src': '192.168.1.100:45678', 'dst': '142.250.180.46:443', 'db_id': 4, 'ai_verdict': 'Benign', 'ai_type': '', 'confidence': 23.6, 'desc': '', 'alert_id': None, 'severity': None, 'is_malicious': False},
        {'idx': 5, 'total': 6, 'src': '103.75.201.2:31337', 'dst': '192.168.1.50:445', 'db_id': 5, 'ai_verdict': 'MALICIOUS!', 'ai_type': 'smb_exploit', 'confidence': 99.0, 'desc': 'SMB Exploit - Possible Ransomware', 'alert_id': 3, 'severity': 'CRITICAL', 'is_malicious': True},
        {'idx': 6, 'total': 6, 'src': '45.33.32.156:666', 'dst': '192.168.1.1:23', 'db_id': 6, 'ai_verdict': 'MALICIOUS!', 'ai_type': 'telnet_attack', 'confidence': 99.0, 'desc': 'Telnet brute-force attempt', 'alert_id': 4, 'severity': 'CRITICAL', 'is_malicious': True}
    ]

def get_mock_devices():
    return [
        {'ip': '192.168.1.100', 'packet_count': 120, 'malicious_count': 0, 'status': 'active'},
        {'ip': '185.220.101.45', 'packet_count': 50, 'malicious_count': 50, 'status': 'suspicious'},
        {'ip': '103.75.201.2', 'packet_count': 12, 'malicious_count': 12, 'status': 'suspicious'}
    ]

def load_data():
    return get_mock_statistics(), get_mock_packet_log(), get_mock_devices()

# --- RENDERERS ---

def render_header():
    col1, col2 = st.columns([3, 1])
    with col1:
        st.title("🛡️ Warden Security Dashboard")
        st.caption("Network Intelligence & Packet Analysis")
    with col2:
        st.caption(f"Last updated: {datetime.now().strftime('%H:%M:%S')}")
    st.divider()

def render_kpi_metrics(stats):
    """
    Renders KPI Cards (6 Packets, 4 Threats, etc.)
    """
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        with st.container(border=True):
            st.metric("Analyzed Packets", f"{stats['total_packets']}", "Live")
            
    with col2:
        with st.container(border=True):
            st.metric("Threats Detected", stats['total_alerts'], "Critical", delta_color="inverse")
            
    with col3:
        with st.container(border=True):
            st.metric("Active Devices", stats['active_devices'])
            
    with col4:
        with st.container(border=True):
            st.metric("Blocked Sources", stats['blocked_ips'], "+4 today")
    
    st.markdown("###")

def render_network_health(stats):
    """
    Renders Network Health.
    Updated Logic: With 4 threats out of 6 packets, Health must be CRITICAL (Red).
    """
    total = stats['total_packets']
    malicious = stats['malicious_packets']
    
    # Logic: If > 50% of traffic is malicious, Health is < 50%
    if total > 0:
        malicious_ratio = malicious / total
        health_score = max(0, int(100 - (malicious_ratio * 100)))
        # Correction: If it's a small sample but highly malicious, ensure it's red
        if malicious_ratio > 0.5:
             health_score = min(health_score, 30) # Force Low score
    else:
        health_score = 100
    
    if health_score >= 80:
        status, status_icon, color, bar_color = "Excellent", "✅", "#4caf50", "#4caf50"
    elif health_score >= 40:
        status, status_icon, color, bar_color = "Compromised", "⚠️", "#ff9800", "#ff9800"
    else:
        status, status_icon, color, bar_color = "CRITICAL", "🚨", "#f44336", "#f44336"
    
    st.subheader("🏥 Network Health Status")
    
    col1, col2 = st.columns([1, 2])
    with col1:
        fig = go.Figure(go.Indicator(
            mode="gauge+number",
            value=health_score,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Health Score"},
            number={'suffix': "%", 'font': {'color': color}},
            gauge={
                'axis': {'range': [0, 100], 'tickwidth': 1, 'tickcolor': "#333"},
                'bar': {'color': bar_color}, 
                'bgcolor': '#132f4c',
                'steps': [
                    {'range': [0, 40], 'color': 'rgba(244, 67, 54, 0.3)'},  
                    {'range': [40, 80], 'color': 'rgba(255, 152, 0, 0.3)'}, 
                    {'range': [80, 100], 'color': 'rgba(76, 175, 80, 0.3)'} 
                ]
            }
        ))
        fig.update_layout(height=260, margin=dict(l=20, r=20, t=30, b=20), paper_bgcolor='rgba(0,0,0,0)', font={'color': '#e0e0e0'})
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown(f"<h3 style='color: {color};'>{status_icon} Status: {status}</h3>", unsafe_allow_html=True)
        st.markdown(f"<p style='color: #888;'>Security incident active. <b>{malicious}</b> malicious packets detected.</p>", unsafe_allow_html=True)
        with st.container(border=True):
            col_a, col_b = st.columns(2)
            with col_a:
                st.metric("Latency", "12ms", "✅ Stable")
                st.metric("Uptime", "99.8%", "✅")
            with col_b:
                st.metric("Bandwidth", "34%", "↓ 5%")
                st.metric("Threat Level", "ELEVATED" if health_score < 80 else "LOW", "⚠️ Action Req" if health_score < 80 else "Normal", delta_color="inverse")
    st.divider()

def render_packet_log_feed(packets):
    """Live Packet Feed - HTML Safe Fix"""
    st.subheader("📡 Live Packet Inspection Feed")
    
    st.markdown("""
        <style>
        .packet-log-container {
            background-color: #0e1117;
            border: 1px solid #303030;
            border-radius: 5px;
            padding: 15px;
            font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
            font-size: 13px;
            line-height: 1.6;
            color: #d4d4d4;
            max-height: 600px;
            overflow-y: auto;
        }
        .log-entry { margin-bottom: 15px; border-bottom: 1px solid #333; padding-bottom: 10px; }
        .text-cyan { color: #569cd6; } 
        .text-orange { color: #ce9178; font-weight: bold; }
        .text-green { color: #6a9955; font-weight: bold; }
        .text-red { color: #f48771; }
        .text-purple { color: #c586c0; }
        .text-gray { color: #888; }
        .icon { display: inline-block; width: 20px; text-align: center; margin-right: 5px; }
        </style>
    """, unsafe_allow_html=True)

    all_html_entries = ""

    for p in packets:
        if p['is_malicious']:
            verdict = f"<span class='text-orange'>⚠️ MALICIOUS!</span>"
            type_info = f"Type: <span class='text-cyan'>{p['ai_type']}</span>"
            extra_info = textwrap.dedent(f"""
                <div><span class='icon'>🚨</span> <span class='text-red'>{p['desc']}</span></div>
                <div><span class='icon'>📢</span> <span class='text-red'>Alert created (ID: {p['alert_id']}, Severity: {p['severity']})</span></div>
            """)
        else:
            verdict = f"<span class='text-green'>✅ Benign</span>"
            type_info = ""
            extra_info = ""

        entry_html = textwrap.dedent(f"""
            <div class='log-entry'>
                <div>
                    <span class='text-gray'>[{p['idx']}/{p['total']}]</span> <span class='icon'>📡</span> Packet received: <span class='text-cyan'>{p['src']}</span> → <span class='text-cyan'>{p['dst']}</span>
                </div>
                <div>
                    <span class='icon'>💾</span> Saved to DB ID: <span class='text-purple'>{p['db_id']}</span>
                </div>
                <div>
                    <span class='icon'>🤖</span> AI: {verdict} {type_info} <span class='text-gray'>(Confidence: {p['confidence']}%)</span>
                </div>
                {extra_info}
            </div>
        """)
        all_html_entries += entry_html

    final_html = f"<div class='packet-log-container'>{all_html_entries.replace(chr(10), '')}</div>"
    st.markdown(final_html, unsafe_allow_html=True)

def render_traffic_charts():
    st.subheader("📊 Traffic Analysis")
    protocols = {'TCP': 4, 'UDP': 1, 'ICMP': 1} # Adjusted for small data
    fig_pie = px.pie(values=list(protocols.values()), names=list(protocols.keys()), title="Protocol Distribution", hole=0.4, color_discrete_sequence=px.colors.sequential.RdBu)
    fig_pie.update_layout(height=300, margin=dict(t=30, b=0, l=0, r=0))
    st.plotly_chart(fig_pie, use_container_width=True)

    dates = pd.date_range(start=datetime.now()-timedelta(minutes=6), periods=7, freq='min')
    attacks = [0, 1, 0, 2, 0, 1, 0] # Adjusted for small data
    fig_line = px.line(x=dates, y=attacks, title="Attacks per Minute")
    fig_line.update_traces(line_color='#f44336', fill='tozeroy')
    fig_line.update_layout(height=300, margin=dict(t=30, b=0, l=0, r=0))
    st.plotly_chart(fig_line, use_container_width=True)

def render_home():
    """Render the complete home page"""
    stats, packet_log, devices = load_data()
    
    render_header()
    render_kpi_metrics(stats)
    render_network_health(stats)
    
    col_log, col_charts = st.columns([1.8, 1])
    with col_log:
        render_packet_log_feed(packet_log)
    with col_charts:
        render_traffic_charts()
        st.subheader("💻 Top Suspicious Sources")
        suspicious = [d for d in devices if d['status'] == 'suspicious']
        st.dataframe(pd.DataFrame(suspicious)[['ip', 'malicious_count']], use_container_width=True, hide_index=True)

if __name__ == "__main__":
    st.set_page_config(layout="wide", page_title="Warden Dashboard")
    render_home()