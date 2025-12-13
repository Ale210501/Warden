"""dashboard.honeypot_page

Honeypot monitoring page showing attacks from T-Pot
"""

import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from elasticsearch import Elasticsearch


def render_honeypot():
    """Render honeypot monitoring page"""
    st.title("🍯 Honeypot Monitoring")
    
    try:
        # Connessione a Elasticsearch
        es = Elasticsearch(["http://localhost:9200"])
        
        # Verifica connessione
        if not es.ping():
            st.error("❌ Cannot connect to Elasticsearch. Showing demo data...")
            show_demo_data()
            return
        
        st.success("✓ Connected to Elasticsearch")
        
        # Tabs per diversi tipi di attacchi
        tab1, tab2, tab3 = st.tabs(["SSH (Cowrie)", "FTP/SMB (Dionaea)", "Overview"])
        
        # ===== SSH ATTACKS =====
        with tab1:
            st.subheader("SSH Attacks (Cowrie)")
            
            try:
                # Query ultimi 50 eventi Cowrie
                response = es.search(
                    index="cowrie-*",
                    size=50,
                    body={
                        "query": {
                            "match_all": {}
                        },
                        "sort": [{"timestamp": {"order": "desc"}}]
                    }
                )
                
                hits = response['hits']['hits']
                
                if hits:
                    # Estrai dati
                    events = []
                    for hit in hits:
                        source = hit['_source']
                        events.append({
                            'Timestamp': source.get('timestamp', 'N/A'),
                            'Event Type': source.get('eventid', 'N/A'),
                            'Source IP': source.get('src_ip', 'N/A'),
                            'Username': source.get('username', 'N/A'),
                            'Command': source.get('input', 'N/A')[:50] if source.get('input') else 'N/A'
                        })
                    
                    df = pd.DataFrame(events)
                    st.dataframe(df, use_container_width=True)
                    
                    # Statistiche
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total SSH Attacks", len(events))
                    with col2:
                        unique_ips = df['Source IP'].nunique()
                        st.metric("Unique Source IPs", unique_ips)
                    with col3:
                        st.metric("Index", "cowrie-*")
                    
                else:
                    st.info("No SSH attacks detected yet. Showing demo data...")
                    show_demo_cowrie()
                    
            except Exception as e:
                st.warning(f"⚠️ Cowrie index not found. Showing demo data: {str(e)}")
                show_demo_cowrie()
        
        # ===== FTP/SMB ATTACKS =====
        with tab2:
            st.subheader("FTP/SMB Attacks (Dionaea)")
            
            try:
                # Query ultimi 50 eventi Dionaea
                response = es.search(
                    index="dionaea-*",
                    size=50,
                    body={
                        "query": {
                            "match_all": {}
                        },
                        "sort": [{"timestamp": {"order": "desc"}}]
                    }
                )
                
                hits = response['hits']['hits']
                
                if hits:
                    # Estrai dati
                    events = []
                    for hit in hits:
                        source = hit['_source']
                        events.append({
                            'Timestamp': source.get('timestamp', 'N/A'),
                            'Service': source.get('service', 'N/A'),
                            'Source IP': source.get('src_ip', 'N/A'),
                            'Destination Port': source.get('dst_port', 'N/A'),
                            'Action': source.get('action', 'N/A')
                        })
                    
                    df = pd.DataFrame(events)
                    st.dataframe(df, use_container_width=True)
                    
                    # Statistiche
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Dionaea Events", len(events))
                    with col2:
                        unique_ips = df['Source IP'].nunique()
                        st.metric("Unique Source IPs", unique_ips)
                    with col3:
                        st.metric("Index", "dionaea-*")
                    
                else:
                    st.info("No Dionaea events detected yet. Showing demo data...")
                    show_demo_dionaea()
                    
            except Exception as e:
                st.warning(f"⚠️ Dionaea index not found. Showing demo data: {str(e)}")
                show_demo_dionaea()
        
        # ===== OVERVIEW =====
        with tab3:
            render_overview()
    
    except Exception as e:
        st.error(f"Error: {str(e)}")
        st.info("Showing demo data instead...")
        show_demo_data()


def show_demo_cowrie():
    """Show demo SSH attack data"""
    demo_data = pd.DataFrame({
        'Timestamp': ['2025-12-13 16:45:23', '2025-12-13 16:32:15', '2025-12-13 16:18:42'],
        'Event Type': ['login-attempt', 'login-attempt', 'login-attempt'],
        'Source IP': ['192.168.1.100', '192.168.1.101', '10.0.0.50'],
        'Username': ['admin', 'root', 'test'],
        'Command': ['ls -la', 'cat /etc/passwd', 'whoami']
    })
    
    st.dataframe(demo_data, use_container_width=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total SSH Attacks", 3)
    with col2:
        st.metric("Unique Source IPs", 3)
    with col3:
        st.metric("Index", "cowrie-*")


def show_demo_dionaea():
    """Show demo FTP/SMB attack data"""
    demo_data = pd.DataFrame({
        'Timestamp': ['2025-12-13 16:50:10', '2025-12-13 16:35:25', '2025-12-13 16:20:11'],
        'Service': ['FTP', 'SMB', 'MySQL'],
        'Source IP': ['192.168.1.105', '10.0.0.75', '192.168.1.110'],
        'Destination Port': [21, 445, 3306],
        'Action': ['connection', 'exploit-attempt', 'login-attempt']
    })
    
    st.dataframe(demo_data, use_container_width=True)
    
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Dionaea Events", 3)
    with col2:
        st.metric("Unique Source IPs", 3)
    with col3:
        st.metric("Index", "dionaea-*")


def render_overview():
    """Show overview section"""
    st.subheader("Honeypot Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write("**T-Pot Services Running:**")
        services = {
            "🔴 Cowrie (SSH)": "Port 2222",
            "🔴 Dionaea (FTP/SMB)": "Ports 21, 445, 3306",
            "🟡 Honeytrap": "Multiple ports",
            "🟢 Elasticsearch": "Port 9200",
            "🟢 Kibana": "Port 5601",
            "🟢 Logstash": "Port 5044"
        }
        for service, port in services.items():
            st.write(f"  {service}: {port}")
    
    with col2:
        st.write("**System Info:**")
        st.info("""
        - **Database**: SQLite + Elasticsearch
        - **Log Aggregation**: Logstash pipeline
        - **Visualization**: Kibana (http://localhost:5601)
        - **Status**: Active ✓
        """)
    
    st.divider()
    
    st.write("**What is a Honeypot?**")
    st.write("""
    A honeypot is a trap set to detect, deflect, or study attacks on your system.
    This honeypot captures:
    - **SSH brute force attempts** (Cowrie)
    - **Protocol scanning** (Dionaea)
    - **Exploit attempts**
    - **Malware samples**
    
    All attacks are logged to Elasticsearch and analyzed by WARDEN AI Model.
    """)


def show_demo_data():
    """Show complete demo when no real data available"""
    st.info("📊 Showing demonstration data (real data will appear when attacks are detected)")
    
    tab1, tab2, tab3 = st.tabs(["SSH (Cowrie)", "FTP/SMB (Dionaea)", "Overview"])
    
    with tab1:
        st.subheader("SSH Attacks (Cowrie)")
        show_demo_cowrie()
    
    with tab2:
        st.subheader("FTP/SMB Attacks (Dionaea)")
        show_demo_dionaea()
    
    with tab3:
        render_overview()
