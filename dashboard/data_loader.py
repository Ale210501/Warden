"""dashboard.data_loader

Data loader for the dashboard - connects to SQLite database.
"""

import csv
import sqlite3
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta


def get_db_connection():
    """Get connection to the Warden database"""
    db_path = Path(__file__).parent.parent / 'server' / 'database' / 'warden.db'
    if not db_path.exists():
        return None
    return sqlite3.connect(str(db_path))


def get_statistics() -> Dict[str, Any]:
    """Get real-time statistics from database"""
    conn = get_db_connection()
    if not conn:
        return {
            'total_packets': 0,
            'total_alerts': 0,
            'malicious_packets': 0,
            'active_devices': 0,
            'blocked_ips': 0
        }
    
    try:
        cursor = conn.cursor()
        
        # Total packets
        cursor.execute("SELECT COUNT(*) FROM packets")
        total_packets = cursor.fetchone()[0]
        
        # Total alerts
        cursor.execute("SELECT COUNT(*) FROM alerts")
        total_alerts = cursor.fetchone()[0]
        
        # Malicious packets
        cursor.execute("SELECT COUNT(*) FROM packets WHERE is_malicious = 1")
        malicious_packets = cursor.fetchone()[0]
        
        # Active devices (unique IPs in last 24h)
        cursor.execute("""
            SELECT COUNT(DISTINCT src_ip) 
            FROM packets 
            WHERE timestamp >= datetime('now', '-1 day')
        """)
        active_devices = cursor.fetchone()[0]
        
        # Blocked IPs
        cursor.execute("SELECT COUNT(*) FROM blocked_ips WHERE is_active = 1")
        blocked_ips = cursor.fetchone()[0]
        
        return {
            'total_packets': total_packets,
            'total_alerts': total_alerts,
            'malicious_packets': malicious_packets,
            'active_devices': active_devices,
            'blocked_ips': blocked_ips
        }
    finally:
        conn.close()


def get_recent_alerts(limit: int = 20, severity: Optional[str] = None) -> List[Dict[str, Any]]:
    """Get recent alerts from database"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        
        query = "SELECT * FROM alerts"
        params = []
        
        if severity:
            query += " WHERE severity = ?"
            params.append(severity)
        
        query += " ORDER BY timestamp DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        
        alerts = []
        for row in cursor.fetchall():
            alerts.append({
                'id': row[0],
                'source_ip': row[1],
                'description': row[2],
                'severity': row[3],
                'resolved': bool(row[4]),
                'timestamp': row[5]
            })
        
        return alerts
    finally:
        conn.close()


def get_devices(limit: int = 100) -> List[Dict[str, Any]]:
    """Get active devices from database"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                src_ip,
                COUNT(*) as packet_count,
                MAX(timestamp) as last_seen,
                SUM(CASE WHEN is_malicious = 1 THEN 1 ELSE 0 END) as malicious_count
            FROM packets
            GROUP BY src_ip
            ORDER BY packet_count DESC
            LIMIT ?
        """, (limit,))
        
        devices = []
        for row in cursor.fetchall():
            devices.append({
                'ip': row[0],
                'packet_count': row[1],
                'last_seen': row[2],
                'malicious_count': row[3],
                'status': 'suspicious' if row[3] > 0 else 'active'
            })
        
        return devices
    finally:
        conn.close()


def get_recent_packets(limit: int = 100) -> List[Dict[str, Any]]:
    """Get recent packets from database"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                id, src_ip, dst_ip, src_port, dst_port, 
                protocol, flags, length, info, 
                is_malicious, prediction_score, timestamp
            FROM packets
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,))
        
        packets = []
        for row in cursor.fetchall():
            packets.append({
                'id': row[0],
                'src_ip': row[1],
                'dst_ip': row[2],
                'src_port': row[3],
                'dst_port': row[4],
                'protocol': row[5],
                'flags': row[6],
                'length': row[7],
                'info': row[8],
                'is_malicious': bool(row[9]),
                'prediction_score': row[10],
                'timestamp': row[11]
            })
        
        return packets
    finally:
        conn.close()


def get_protocol_distribution() -> Dict[str, int]:
    """Get packet distribution by protocol"""
    conn = get_db_connection()
    if not conn:
        return {}
    
    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT protocol, COUNT(*) as count
            FROM packets
            GROUP BY protocol
            ORDER BY count DESC
        """)
        
        distribution = {}
        for row in cursor.fetchall():
            distribution[row[0]] = row[1]
        
        return distribution
    finally:
        conn.close()


def get_traffic_timeline(hours: int = 24) -> List[Dict[str, Any]]:
    """Get traffic timeline for last N hours"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT 
                strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
                COUNT(*) as total_packets,
                SUM(CASE WHEN is_malicious = 1 THEN 1 ELSE 0 END) as malicious_packets
            FROM packets
            WHERE timestamp >= datetime('now', '-' || ? || ' hours')
            GROUP BY hour
            ORDER BY hour
        """, (hours,))
        
        timeline = []
        for row in cursor.fetchall():
            timeline.append({
                'hour': row[0],
                'total_packets': row[1],
                'malicious_packets': row[2]
            })
        
        return timeline
    finally:
        conn.close()


def get_blocked_ips() -> List[Dict[str, Any]]:
    """Get list of blocked IPs"""
    conn = get_db_connection()
    if not conn:
        return []
    
    try:
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, ip_address, reason, blocked_at, expires_at, is_active
            FROM blocked_ips
            WHERE is_active = 1
            ORDER BY blocked_at DESC
        """)
        
        blocked = []
        for row in cursor.fetchall():
            blocked.append({
                'id': row[0],
                'ip_address': row[1],
                'reason': row[2],
                'blocked_at': row[3],
                'expires_at': row[4],
                'is_active': bool(row[5])
            })
        
        return blocked
    finally:
        conn.close()


def load_csv(path):
    """Load CSV and return list of rows (dicts) — legacy support."""
    p = Path(path)
    if not p.exists():
        return []
    with p.open(newline='', encoding='utf-8') as fh:
        reader = csv.DictReader(fh)
        return list(reader)
