# Configurazione proxy_honeypot.py per ambiente senza VPN

# Se Raspberry e Server sono sulla stessa rete locale (es. 192.168.1.0/24)
# e non vuoi usare WireGuard, modifica HONEYPOT_SERVICES in:
# raspberry/honeypot/proxy_honeypot.py

HONEYPOT_SERVICES = {
    # Sostituisci 10.8.0.1 con l'IP locale del server (es. 192.168.1.100)
    "SSH": {"listen_port": 2222, "forward_host": "192.168.1.100", "forward_port": 2222},
    "HTTP": {"listen_port": 8080, "forward_host": "192.168.1.100", "forward_port": 8080},
    "FTP": {"listen_port": 2121, "forward_host": "192.168.1.100", "forward_port": 21},
}

# OPPURE se usi Docker e containers sulla stessa network:
HONEYPOT_SERVICES = {
    "SSH": {"listen_port": 2222, "forward_host": "tpot-cowrie", "forward_port": 2222},
    "HTTP": {"listen_port": 8080, "forward_host": "tpot-honeytrap", "forward_port": 8080},
    "FTP": {"listen_port": 2121, "forward_host": "tpot-dionaea", "forward_port": 21},
}
