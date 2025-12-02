#!/bin/bash

# Script per configurare WireGuard su Server
# Eseguire come root o con sudo

echo "==================================="
echo "WireGuard Server Setup per Warden"
echo "==================================="
echo ""

# Verifica se è root
if [ "$EUID" -ne 0 ]; then 
    echo "Errore: Esegui come root (sudo $0)"
    exit 1
fi

# Installa WireGuard
echo "[1/5] Installazione WireGuard..."
apt-get update
apt-get install -y wireguard wireguard-tools

# Crea directory per le chiavi
echo "[2/5] Creazione directory chiavi..."
mkdir -p /etc/wireguard
cd /etc/wireguard

# Genera chiavi server
echo "[3/5] Generazione chiavi server..."
wg genkey | tee server_private.key | wg pubkey > server_public.key
chmod 600 server_private.key

# Mostra le chiavi
SERVER_PRIVATE_KEY=$(cat server_private.key)
SERVER_PUBLIC_KEY=$(cat server_public.key)

echo ""
echo "Chiavi generate:"
echo "  Private Key: $SERVER_PRIVATE_KEY"
echo "  Public Key: $SERVER_PUBLIC_KEY"
echo ""

# Crea configurazione
echo "[4/5] Creazione configurazione wg0.conf..."
cat > /etc/wireguard/wg0.conf << EOF
[Interface]
PrivateKey = $SERVER_PRIVATE_KEY
Address = 10.8.0.1/24
ListenPort = 51820

# Abilita IP forwarding
PostUp = sysctl -w net.ipv4.ip_forward=1
PostUp = iptables -A FORWARD -i wg0 -j ACCEPT
PostUp = iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE

PostDown = iptables -D FORWARD -i wg0 -j ACCEPT
PostDown = iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE

# Peer: Raspberry Pi (da aggiornare con la chiave pubblica del client)
[Peer]
# PublicKey = CLIENT_PUBLIC_KEY_HERE
# AllowedIPs = 10.8.0.2/32
EOF

chmod 600 /etc/wireguard/wg0.conf

# Abilita IP forwarding permanente
echo "[5/5] Configurazione IP forwarding..."
echo "net.ipv4.ip_forward=1" >> /etc/sysctl.conf
sysctl -p

echo ""
echo "==================================="
echo "Setup completato!"
echo "==================================="
echo ""
echo "PROSSIMI PASSI:"
echo ""
echo "1. Sul RASPBERRY, esegui lo script setup_wireguard_client.sh"
echo "2. Copia la PUBLIC KEY del Raspberry"
echo "3. Aggiungi la chiave al file /etc/wireguard/wg0.conf nella sezione [Peer]:"
echo "   PublicKey = CLIENT_PUBLIC_KEY"
echo "   AllowedIPs = 10.8.0.2/32"
echo ""
echo "4. Avvia WireGuard sul server:"
echo "   sudo wg-quick up wg0"
echo "   sudo systemctl enable wg-quick@wg0"
echo ""
echo "5. Verifica la connessione:"
echo "   sudo wg show"
echo ""
echo "La tua PUBLIC KEY del server (da dare al Raspberry):"
echo "$SERVER_PUBLIC_KEY"
echo ""
echo "Il tuo IP pubblico del server (da dare al Raspberry):"
curl -s ifconfig.me
echo ""
echo ""
