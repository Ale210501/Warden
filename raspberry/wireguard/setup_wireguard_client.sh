#!/bin/bash

# Script per configurare WireGuard su Raspberry Pi
# Eseguire come root o con sudo

echo "====================================="
echo "WireGuard Client Setup per Raspberry"
echo "====================================="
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

# Genera chiavi client
echo "[3/5] Generazione chiavi client..."
wg genkey | tee client_private.key | wg pubkey > client_public.key
chmod 600 client_private.key

# Mostra le chiavi
CLIENT_PRIVATE_KEY=$(cat client_private.key)
CLIENT_PUBLIC_KEY=$(cat client_public.key)

echo ""
echo "Chiavi generate:"
echo "  Private Key: $CLIENT_PRIVATE_KEY"
echo "  Public Key: $CLIENT_PUBLIC_KEY"
echo ""

# Richiedi informazioni del server
read -p "Inserisci la PUBLIC KEY del SERVER: " SERVER_PUBLIC_KEY
read -p "Inserisci l'IP PUBBLICO del SERVER: " SERVER_IP

# Crea configurazione
echo "[4/5] Creazione configurazione wg0.conf..."
cat > /etc/wireguard/wg0.conf << EOF
[Interface]
PrivateKey = $CLIENT_PRIVATE_KEY
Address = 10.8.0.2/24
DNS = 10.8.0.1, 8.8.8.8

[Peer]
PublicKey = $SERVER_PUBLIC_KEY
Endpoint = $SERVER_IP:51820
AllowedIPs = 10.8.0.0/24
PersistentKeepalive = 25
EOF

chmod 600 /etc/wireguard/wg0.conf

echo "[5/5] Configurazione completata!"
echo ""
echo "====================================="
echo "Setup completato!"
echo "====================================="
echo ""
echo "PROSSIMI PASSI:"
echo ""
echo "1. Sul SERVER, aggiungi questa PUBLIC KEY nella configurazione:"
echo "   $CLIENT_PUBLIC_KEY"
echo ""
echo "   Modifica /etc/wireguard/wg0.conf sul server e aggiungi:"
echo "   [Peer]"
echo "   PublicKey = $CLIENT_PUBLIC_KEY"
echo "   AllowedIPs = 10.8.0.2/32"
echo ""
echo "2. Avvia WireGuard sul Raspberry:"
echo "   sudo wg-quick up wg0"
echo "   sudo systemctl enable wg-quick@wg0"
echo ""
echo "3. Testa la connessione:"
echo "   ping 10.8.0.1"
echo "   sudo wg show"
echo ""
