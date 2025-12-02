"""raspberry.honeypot.proxy_honeypot

Proxy honeypot che cattura connessioni e le reindirizza a T-Pot tramite VPN.
Registra tutti i tentativi di connessione prima di reindirizzarli.
"""

import socket
import threading
import csv
from pathlib import Path
import sys
import logging

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent.parent))
from shared.utils import format_timestamp

# Configurazione
# Nota: usa IP del server (10.8.0.1 se WireGuard attivo, altrimenti IP locale/Docker)
# Per test locale: usa "localhost" o "host.docker.internal" se entrambi su stessa macchina
HONEYPOT_SERVICES = {
    "SSH": {"listen_port": 2222, "forward_host": "localhost", "forward_port": 2222},
    "HTTP": {"listen_port": 8080, "forward_host": "localhost", "forward_port": 8080},
    "FTP": {"listen_port": 2121, "forward_host": "localhost", "forward_port": 21},
}

LOG_FILE = Path(__file__).parent.parent.parent / "data" / "honeypot_proxy_log.csv"
SERVER_URL = None  # URL API del server per inviare eventi


def log_connection(service, src_ip, src_port, action, details=""):
    """Registra una connessione nel log"""
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    
    write_header = not LOG_FILE.exists() or LOG_FILE.stat().st_size == 0
    
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(["timestamp", "service", "src_ip", "src_port", "action", "details"])
        
        timestamp = format_timestamp()
        writer.writerow([timestamp, service, src_ip, src_port, action, details])
    
    print(f"[{service}] {src_ip}:{src_port} - {action} - {details}")
    
    # Invia al server se configurato
    if SERVER_URL:
        try:
            import requests
            event = {
                'timestamp': timestamp,
                'src_ip': src_ip,
                'dst_port': HONEYPOT_SERVICES[service]["listen_port"],
                'protocol': service,
                'event_type': action,
                'command': details
            }
            requests.post(f"{SERVER_URL}/api/honeypot", json=event, timeout=5)
        except Exception as e:
            logging.error(f"Failed to send event to server: {e}")


def forward_data(source, destination, service, direction):
    """Inoltra i dati da source a destination"""
    try:
        while True:
            data = source.recv(4096)
            if not data:
                break
            destination.sendall(data)
    except Exception as e:
        logging.debug(f"[{service}] Forward {direction} error: {e}")
    finally:
        try:
            source.close()
            destination.close()
        except:
            pass


def handle_connection(client_conn, client_addr, service_name, config):
    """Gestisce una connessione e la reindirizza a T-Pot"""
    src_ip, src_port = client_addr
    log_connection(service_name, src_ip, src_port, "connection_attempt", 
                   f"Forwarding to {config['forward_host']}:{config['forward_port']}")
    
    try:
        # Connessione a T-Pot tramite VPN
        tpot_conn = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        tpot_conn.settimeout(10)
        tpot_conn.connect((config['forward_host'], config['forward_port']))
        
        log_connection(service_name, src_ip, src_port, "forwarded", 
                      f"Connected to T-Pot at {config['forward_host']}:{config['forward_port']}")
        
        # Crea due thread per inoltrare i dati bidirezionalmente
        client_to_tpot = threading.Thread(
            target=forward_data, 
            args=(client_conn, tpot_conn, service_name, "client->tpot"),
            daemon=True
        )
        tpot_to_client = threading.Thread(
            target=forward_data, 
            args=(tpot_conn, client_conn, service_name, "tpot->client"),
            daemon=True
        )
        
        client_to_tpot.start()
        tpot_to_client.start()
        
        client_to_tpot.join()
        tpot_to_client.join()
        
        log_connection(service_name, src_ip, src_port, "connection_closed")
        
    except socket.timeout:
        log_connection(service_name, src_ip, src_port, "error", "Connection to T-Pot timed out")
    except ConnectionRefusedError:
        log_connection(service_name, src_ip, src_port, "error", 
                      f"T-Pot refused connection at {config['forward_host']}:{config['forward_port']}")
    except Exception as e:
        log_connection(service_name, src_ip, src_port, "error", str(e))
    finally:
        try:
            client_conn.close()
        except:
            pass


def run_proxy_service(service_name, config):
    """Esegue un servizio proxy per un singolo honeypot"""
    try:
        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server.bind(("0.0.0.0", config['listen_port']))
        server.listen(5)
        
        print(f"[{service_name}] Proxy listening on port {config['listen_port']}, "
              f"forwarding to {config['forward_host']}:{config['forward_port']}")
        
        while True:
            client_conn, client_addr = server.accept()
            thread = threading.Thread(
                target=handle_connection,
                args=(client_conn, client_addr, service_name, config),
                daemon=True
            )
            thread.start()
            
    except Exception as e:
        print(f"[{service_name}] Error: {e}")


def start():
    """Avvia tutti i servizi proxy honeypot"""
    print("Starting Warden Proxy Honeypot...")
    print(f"Logs will be written to: {LOG_FILE}")
    print("\nForwarding configuration:")
    for service, config in HONEYPOT_SERVICES.items():
        print(f"  {service}: :{config['listen_port']} -> "
              f"{config['forward_host']}:{config['forward_port']}")
    
    threads = []
    for service_name, config in HONEYPOT_SERVICES.items():
        t = threading.Thread(target=run_proxy_service, args=(service_name, config), daemon=True)
        t.start()
        threads.append(t)
    
    print("\nProxy honeypot is running. Press Ctrl+C to stop.\n")
    
    try:
        for t in threads:
            t.join()
    except KeyboardInterrupt:
        print("\nShutting down proxy honeypot...")


if __name__ == "__main__":
    start()
