# Raspberry Pi - Edge Device

## 📋 Componenti

### 🔍 Sniffer
Scanner di rete per catturare pacchetti e traffico di rete

### 🍯 Honeypot
Honeypot locale per attirare attaccanti e raccogliere informazioni

### 🔒 WireGuard
VPN client per comunicazione sicura con il server

## 🚀 Installazione

```bash
# Installa dipendenze
pip install -r requirements.txt

# Configura WireGuard
cd wireguard/
sudo bash setup_wireguard.sh

# Avvia lo sniffer
cd sniffer/
python sniffer.py
```

## ⚙️ Configurazione

Modifica `config/raspberry_settings.yaml` per personalizzare:
- Interfaccia di rete da monitorare
- Server endpoint (indirizzo WireGuard)
- Porte honeypot
- Intervallo di invio dati

## 📊 Output

I dati catturati vengono inviati in tempo reale al server tramite WireGuard VPN.
