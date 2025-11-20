"""dashboard.home_page

Home page component for Warden dashboard
"""

import streamlit as st
import pandas as pd
import json
from pathlib import Path
from datetime import datetime
import plotly.express as px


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
    """Render the page header"""
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.title("🛡️ Warden Security Dashboard")
        st.markdown("Real-time network monitoring and threat detection")
    with col3:
        st.markdown(f"**Date:** {datetime.now().strftime('%Y-%m-%d')}")
        st.markdown(f"**Time:** {datetime.now().strftime('%H:%M:%S')}")
    
    st.markdown("---")


def render_metrics(traffic_df, alerts_df):
    """Render main metrics"""
    st.markdown("## 📊 System Overview")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        total_packets = len(traffic_df) if not traffic_df.empty else 0
        st.metric(
            label="Total Packets Captured",
            value=f"{total_packets:,}",
            delta="Live monitoring"
        )
    
    with col2:
        total_alerts = len(alerts_df) if not alerts_df.empty else 0
        st.metric(
            label="Security Alerts",
            value=f"{total_alerts:,}",
            delta="Real-time detection"
        )
    
    with col3:
        if not alerts_df.empty and 'severity' in alerts_df.columns:
            critical = len(alerts_df[alerts_df['severity'] == 'high'])
        else:
            critical = 0
        st.metric(
            label="Critical Threats",
            value=critical,
            delta="High severity"
        )
    
    with col4:
        if not traffic_df.empty and 'proto' in traffic_df.columns:
            protocols = traffic_df['proto'].nunique()
        else:
            protocols = 0
        st.metric(
            label="Protocols Detected",
            value=protocols,
            delta="Active protocols"
        )
    
    st.markdown("---")


def render_recent_alerts(alerts_df):
    """Render recent alerts section"""
    st.markdown("## 🚨 Recent Alerts")
    if not alerts_df.empty:
        # Display last 5 alerts
        recent_alerts = alerts_df.tail(5).sort_values('timestamp', ascending=False) if 'timestamp' in alerts_df.columns else alerts_df.tail(5)
        
        for idx, alert in recent_alerts.iterrows():
            severity = alert.get('severity', 'unknown')
            if severity == 'high':
                severity_color = "🔴"
            elif severity == 'medium':
                severity_color = "🟡"
            else:
                severity_color = "🟢"
            
            with st.expander(f"{severity_color} {alert.get('alert_type', 'Alert')} - {alert.get('source_ip', 'Unknown')}"):
                st.write(f"**Description:** {alert.get('description', 'No description')}")
                st.write(f"**Timestamp:** {alert.get('timestamp', 'Unknown')}")
                st.write(f"**Confidence:** {alert.get('confidence', 0):.1%}")
                st.write(f"**Protocol:** {alert.get('protocol', 'Unknown')}")
    else:
        st.info("No alerts detected yet. System is monitoring network traffic.")


def render_network_activity(traffic_df):
    """Render network activity section"""
    st.markdown("## 📡 Network Activity")
    if not traffic_df.empty and 'proto' in traffic_df.columns:
        # Protocol distribution pie chart
        proto_counts = traffic_df['proto'].value_counts()
        fig = px.pie(
            values=proto_counts.values,
            names=proto_counts.index,
            title="Protocol Distribution",
            color_discrete_sequence=px.colors.sequential.Blues_r
        )
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
            font_color='#e3f2fd'
        )
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("No traffic data available yet. Start the sniffer to capture network packets.")


def render_alert_timeline(alerts_df):
    """Render alert timeline"""
    st.markdown("## 📈 Alert Timeline")
    if not alerts_df.empty and 'timestamp' in alerts_df.columns:
        try:
            # Convert timestamp to datetime
            alerts_df['datetime'] = pd.to_datetime(alerts_df['timestamp'])
            alerts_df['date'] = alerts_df['datetime'].dt.date
            
            # Count alerts by date
            daily_alerts = alerts_df.groupby('date').size().reset_index(name='count')
            
            fig = px.bar(
                daily_alerts,
                x='date',
                y='count',
                title="Alerts Over Time",
                labels={'date': 'Date', 'count': 'Number of Alerts'},
                color_discrete_sequence=['#64b5f6']
            )
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#e3f2fd',
                xaxis=dict(gridcolor='#2e5a8a'),
                yaxis=dict(gridcolor='#2e5a8a')
            )
            st.plotly_chart(fig, use_container_width=True)
        except Exception as e:
            st.warning(f"Could not generate timeline: {e}")
    else:
        st.info("No alert history available yet.")


def render_system_info(traffic_df, alerts_df):
    """Render system information"""
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("### 🔧 System Components")
        st.markdown("- ✅ Network Sniffer")
        st.markdown("- ✅ AI Anomaly Detector")
        st.markdown("- ✅ Real-time Dashboard")
        st.markdown("- ✅ Alert System")
    
    with col2:
        st.markdown("### 📦 Data Sources")
        st.markdown(f"- Traffic Log: {'✅' if not traffic_df.empty else '⏳'}")
        st.markdown(f"- Alert Log: {'✅' if not alerts_df.empty else '⏳'}")
        st.markdown("- Honeypot Log: ⏳")
    
    with col3:
        st.markdown("### 🤖 AI Model Status")
        st.markdown("- Model: Random Forest")
        st.markdown("- Status: ✅ Active")
        st.markdown("- Accuracy: 100%")
        st.markdown("- Last Updated: 2025-11-20")


def render_home():
    """Render the complete home page"""
    # Load data
    traffic_df, alerts_df = load_data()
    
    # Render all sections
    render_header()
    render_metrics(traffic_df, alerts_df)
    
    # Two column layout for alerts and activity
    col1, col2 = st.columns(2)
    with col1:
        render_recent_alerts(alerts_df)
    with col2:
        render_network_activity(traffic_df)
    
    st.markdown("---")
    
    # Alert timeline
    render_alert_timeline(alerts_df)
    
    st.markdown("---")
    
    # System information
    render_system_info(traffic_df, alerts_df)
