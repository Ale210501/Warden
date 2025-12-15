"""
Script per inviare alert a n8n via webhook
==========================================
Questo script prende un pacchetto malevolo dal database
e invia i dati al webhook di n8n per generare una email di notifica.
"""

import sqlite3
import requests
import json
from datetime import datetime
from pathlib import Path

# Configurazione
N8N_WEBHOOK_URL = "http://localhost:5678/webhook/warden-alert"
N8N_WEBHOOK_TEST_URL = "http://localhost:5678/webhook-test/warden-alert"
DB_PATH = Path(__file__).parent / "data" / "warden.db"
RECIPIENT_EMAIL = "admin@warden.local"  # Cambia con la tua email


def get_malicious_packet(packet_id: int = None):
    """Recupera un pacchetto malevolo dal database"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    if packet_id:
        cursor.execute('''
            SELECT * FROM packets WHERE id = ? AND is_malicious = 1
        ''', (packet_id,))
    else:
        # Prendi il primo pacchetto malevolo
        cursor.execute('''
            SELECT * FROM packets WHERE is_malicious = 1 ORDER BY id LIMIT 1
        ''')
    
    row = cursor.fetchone()
    conn.close()
    
    if row:
        return dict(row)
    return None


def send_alert_to_n8n(packet: dict, email: str = None, test_mode: bool = True):
    """Invia l'alert al webhook n8n"""
    
    # Prepara payload
    payload = {
        "packet_id": packet['id'],
        "timestamp": packet['timestamp'],
        "source_ip": packet['source_ip'],
        "source_port": packet['source_port'],
        "dest_ip": packet['dest_ip'],
        "dest_port": packet['dest_port'],
        "protocol": packet['protocol'],
        "service": packet.get('service', 'unknown'),
        "threat_type": packet['threat_type'],
        "confidence": round(packet['confidence'] * 100) if packet['confidence'] else 0,
        "description": f"Pacchetto malevolo rilevato - Tipo: {packet['threat_type']}",
        "email": email or RECIPIENT_EMAIL,
        "severity": "CRITICAL" if packet['confidence'] and packet['confidence'] > 0.8 else "HIGH"
    }
    
    # URL webhook (test o produzione)
    url = N8N_WEBHOOK_TEST_URL if test_mode else N8N_WEBHOOK_URL
    
    print("=" * 60)
    print("🚀 INVIO ALERT A N8N")
    print("=" * 60)
    print(f"📍 URL: {url}")
    print(f"📧 Destinatario: {payload['email']}")
    print()
    print("📦 Payload:")
    print(json.dumps(payload, indent=2))
    print()
    
    try:
        response = requests.post(
            url,
            json=payload,
            headers={"Content-Type": "application/json"},
            timeout=10
        )
        
        print(f"📡 Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Alert inviato con successo!")
            try:
                print(f"📬 Risposta: {response.json()}")
            except:
                print(f"📬 Risposta: {response.text}")
        else:
            print(f"❌ Errore: {response.text}")
            
        return response.status_code == 200
        
    except requests.exceptions.ConnectionError:
        print("❌ Errore: Impossibile connettersi a n8n")
        print("   Assicurati che n8n sia in esecuzione (docker start n8n)")
        print()
        print("   Per testare manualmente:")
        print(f"   1. Apri http://localhost:5678")
        print(f"   2. Importa il workflow da: server/n8n/workflows/warden_alert_workflow.json")
        print(f"   3. Attiva il workflow")
        print(f"   4. Esegui di nuovo questo script")
        return False
    except Exception as e:
        print(f"❌ Errore: {e}")
        return False


def list_malicious_packets():
    """Elenca tutti i pacchetti malevoli"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT id, source_ip, dest_port, threat_type, confidence 
        FROM packets WHERE is_malicious = 1
    ''')
    
    rows = cursor.fetchall()
    conn.close()
    
    print("\n📋 Pacchetti malevoli disponibili:")
    print("-" * 60)
    for row in rows:
        conf = f"{row['confidence']*100:.0f}%" if row['confidence'] else "N/A"
        print(f"  ID {row['id']}: {row['source_ip']} → porta {row['dest_port']} | {row['threat_type']} ({conf})")
    print()
    
    return [dict(row) for row in rows]


def main():
    print()
    print("🛡️  WARDEN - Test Notifica Email via N8N")
    print("=" * 60)
    print()
    
    # Mostra pacchetti disponibili
    packets = list_malicious_packets()
    
    if not packets:
        print("❌ Nessun pacchetto malevolo nel database.")
        print("   Esegui prima: python demo_malicious_packet.py")
        return
    
    # Scegli pacchetto
    print("Seleziona un pacchetto da inviare (o premi Enter per il primo):")
    choice = input(f"ID pacchetto [default: {packets[0]['id']}]: ").strip()
    
    packet_id = int(choice) if choice else packets[0]['id']
    
    # Recupera pacchetto completo
    packet = get_malicious_packet(packet_id)
    
    if not packet:
        print(f"❌ Pacchetto ID {packet_id} non trovato o non malevolo")
        return
    
    print(f"\n✅ Pacchetto selezionato: ID {packet_id} ({packet['threat_type']})")
    
    # Chiedi email
    email = input(f"\nEmail destinatario [{RECIPIENT_EMAIL}]: ").strip()
    if not email:
        email = RECIPIENT_EMAIL
    
    # Chiedi modalità
    print("\nModalità:")
    print("  1. Test (webhook-test) - Non richiede workflow attivo")
    print("  2. Produzione (webhook) - Richiede workflow attivo")
    mode = input("Scegli [1/2, default: 1]: ").strip()
    test_mode = mode != "2"
    
    print()
    
    # Invia alert
    send_alert_to_n8n(packet, email, test_mode)
    
    print()
    print("=" * 60)
    print("📌 Per configurare l'invio email reale:")
    print("   1. Apri n8n: http://localhost:5678")
    print("   2. Importa: server/n8n/workflows/warden_alert_workflow.json")
    print("   3. Configura le credenziali SMTP (Gmail, Outlook, etc.)")
    print("   4. Attiva il workflow")
    print("   5. Riesegui questo script in modalità Produzione")
    print("=" * 60)


if __name__ == "__main__":
    main()
