"""
Demo: Simulazione flusso pacchetto malevolo
============================================
Questo script dimostra il flusso completo:
1. Scanner cattura un pacchetto
2. Pacchetto viene salvato nel database
3. Modello AI analizza il pacchetto
4. Risultato (malevolo/benigno) viene salvato nel DB
5. Se malevolo, viene creato un alert
"""

import sys
import os
from pathlib import Path
from datetime import datetime
import random
import time

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from dashboard.database import get_database

# Try to import the AI model
try:
    from server.ai.anomaly_detector import AnomalyDetector
    AI_AVAILABLE = True
except Exception as e:
    print(f"⚠️  Modello AI non disponibile: {e}")
    AI_AVAILABLE = False


def create_test_packets():
    """Crea pacchetti di test - alcuni malevoli, altri benigni"""
    
    # Pacchetti BENIGNI (traffico normale)
    benign_packets = [
        {
            "source_ip": "192.168.1.100",
            "source_port": 54321,
            "dest_ip": "8.8.8.8",
            "dest_port": 53,
            "protocol": "UDP",
            "service": "dns",
            "bytes_sent": 64,
            "bytes_received": 128,
            "duration": 0.05,
            "conn_state": "SF",
            "description": "Query DNS normale a Google"
        },
        {
            "source_ip": "192.168.1.100",
            "source_port": 45678,
            "dest_ip": "142.250.180.46",
            "dest_port": 443,
            "protocol": "TCP",
            "service": "https",
            "bytes_sent": 1500,
            "bytes_received": 45000,
            "duration": 2.5,
            "tcp_flags": "SA",
            "conn_state": "SF",
            "description": "Navigazione HTTPS normale"
        }
    ]
    
    # Pacchetti MALEVOLI (attacchi simulati)
    malicious_packets = [
        {
            "source_ip": "185.220.101.45",  # Noto nodo TOR/attacker
            "source_port": 12345,
            "dest_ip": "192.168.1.1",
            "dest_port": 22,
            "protocol": "TCP",
            "service": "ssh",
            "bytes_sent": 500,
            "bytes_received": 0,
            "duration": 0.001,
            "tcp_flags": "S",
            "conn_state": "S0",
            "description": "🚨 Port Scan SSH - SYN flood"
        },
        {
            "source_ip": "45.33.32.156",  # IP noto per attacchi
            "source_port": 666,
            "dest_ip": "192.168.1.1",
            "dest_port": 23,
            "protocol": "TCP",
            "service": "telnet",
            "bytes_sent": 1000,
            "bytes_received": 50,
            "duration": 0.1,
            "tcp_flags": "SA",
            "conn_state": "S1",
            "description": "🚨 Tentativo brute-force Telnet"
        },
        {
            "source_ip": "103.75.201.2",  # IP da botnet nota
            "source_port": 31337,
            "dest_ip": "192.168.1.50",
            "dest_port": 445,
            "protocol": "TCP",
            "service": "smb",
            "bytes_sent": 2048,
            "bytes_received": 100,
            "duration": 0.5,
            "tcp_flags": "PA",
            "conn_state": "S2",
            "description": "🚨 Exploit SMB - Possibile ransomware"
        },
        {
            "source_ip": "185.156.73.54",
            "source_port": 80,
            "dest_ip": "192.168.1.1",
            "dest_port": 8080,
            "protocol": "TCP",
            "service": "http",
            "bytes_sent": 50000,
            "bytes_received": 200,
            "duration": 0.01,
            "tcp_flags": "PA",
            "conn_state": "OTH",
            "description": "🚨 DDoS HTTP Flood"
        }
    ]
    
    return benign_packets, malicious_packets


def simulate_ai_analysis(packet_data: dict) -> tuple:
    """
    Simula l'analisi AI del pacchetto
    In produzione questo userebbe il vero modello AnomalyDetector
    
    Returns:
        (is_malicious, threat_type, confidence)
    """
    # Indicatori di traffico malevolo
    suspicious_ports = [22, 23, 445, 3389, 21, 8080]
    suspicious_ips = ["185.220", "45.33", "103.75", "185.156"]
    
    score = 0.0
    threat_type = "benign"
    
    # Check porta destinazione
    if packet_data.get('dest_port') in suspicious_ports:
        score += 0.3
    
    # Check IP sorgente sospetto
    source_ip = packet_data.get('source_ip', '')
    for sus_ip in suspicious_ips:
        if source_ip.startswith(sus_ip):
            score += 0.4
            break
    
    # Check conn_state anomalo
    conn_state = packet_data.get('conn_state', '')
    if conn_state in ['S0', 'S1', 'REJ', 'OTH']:
        score += 0.2
    
    # Check rapporto bytes (più inviati che ricevuti = sospetto)
    bytes_sent = packet_data.get('bytes_sent', 0)
    bytes_recv = packet_data.get('bytes_received', 0)
    if bytes_sent > 0 and bytes_recv == 0:
        score += 0.1
    
    # Determina tipo minaccia
    if score >= 0.5:
        dest_port = packet_data.get('dest_port', 0)
        if dest_port == 22:
            threat_type = "ssh_bruteforce"
        elif dest_port == 23:
            threat_type = "telnet_attack"
        elif dest_port == 445:
            threat_type = "smb_exploit"
        elif dest_port in [80, 8080]:
            threat_type = "http_flood"
        else:
            threat_type = "port_scan"
    
    is_malicious = score >= 0.5
    confidence = min(score + random.uniform(0.1, 0.3), 0.99)
    
    return is_malicious, threat_type, confidence


def run_demo():
    """Esegue la demo completa"""
    
    print("=" * 70)
    print("🛡️  WARDEN - Demo Analisi Pacchetti Malevoli")
    print("=" * 70)
    print()
    
    # Inizializza database
    db = get_database()
    print("✅ Database inizializzato")
    
    # Crea le nuove tabelle se non esistono
    db._init_database()
    print("✅ Tabelle packets e alerts create/verificate")
    print()
    
    # Crea pacchetti di test
    benign_packets, malicious_packets = create_test_packets()
    all_packets = benign_packets + malicious_packets
    random.shuffle(all_packets)  # Mescola per simulare traffico reale
    
    print(f"📦 Simulazione di {len(all_packets)} pacchetti in arrivo...")
    print("-" * 70)
    print()
    
    for i, packet in enumerate(all_packets, 1):
        description = packet.pop('description', '')
        
        # STEP 1: Scanner salva il pacchetto nel DB
        print(f"[{i}/{len(all_packets)}] 📡 Pacchetto ricevuto: {packet['source_ip']}:{packet['source_port']} → {packet['dest_ip']}:{packet['dest_port']}")
        
        packet['timestamp'] = datetime.now().isoformat()
        packet_id = db.save_packet(packet)
        
        if packet_id:
            print(f"        💾 Salvato nel DB con ID: {packet_id}")
        
        # STEP 2: Modello AI analizza il pacchetto
        time.sleep(0.3)  # Simula tempo di analisi
        
        is_malicious, threat_type, confidence = simulate_ai_analysis(packet)
        
        # STEP 3: Salva risultato analisi
        db.update_packet_analysis(packet_id, is_malicious, threat_type, confidence)
        
        if is_malicious:
            print(f"        🤖 AI: ⚠️  MALEVOLO! Tipo: {threat_type}, Confidenza: {confidence:.1%}")
            print(f"        📋 {description}")
            
            # STEP 4: Crea alert
            severity = "critical" if confidence > 0.8 else "high" if confidence > 0.6 else "medium"
            alert_data = {
                "packet_id": packet_id,
                "severity": severity,
                "threat_type": threat_type,
                "source_ip": packet['source_ip'],
                "dest_ip": packet['dest_ip'],
                "description": f"{description} - Confidenza: {confidence:.1%}"
            }
            alert_id = db.save_alert(alert_data)
            print(f"        🚨 Alert creato (ID: {alert_id}, Severità: {severity.upper()})")
        else:
            print(f"        🤖 AI: ✅ Benigno (Confidenza: {confidence:.1%})")
        
        print()
        time.sleep(0.5)  # Pausa tra pacchetti
    
    # Mostra statistiche finali
    print("-" * 70)
    print("📊 STATISTICHE FINALI")
    print("-" * 70)
    
    stats = db.get_packet_stats()
    print(f"   Pacchetti totali:     {stats.get('total_packets', 0)}")
    print(f"   Pacchetti analizzati: {stats.get('analyzed_packets', 0)}")
    print(f"   Pacchetti malevoli:   {stats.get('malicious_packets', 0)}")
    print(f"   Pacchetti benigni:    {stats.get('benign_packets', 0)}")
    
    alerts = db.get_alerts(unresolved_only=True)
    print(f"   Alert attivi:         {len(alerts)}")
    
    print()
    print("=" * 70)
    print("✅ Demo completata! Controlla il database per i risultati.")
    print("   Esegui: python view_db_schema.py")
    print("=" * 70)


if __name__ == "__main__":
    run_demo()
