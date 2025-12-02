# WireGuard Setup Guide per Warden

Guida completa per configurare il tunnel VPN WireGuard tra Raspberry Pi e Server.

## Architettura

```
Raspberry Pi (10.8.0.2) ←→ WireGuard VPN ←→ Server (10.8.0.1)
```

---

## Setup Server

### 1. Esegui lo script di setup

Sul **Server**:

```bash
cd server/wireguard
chmod +x setup_wireguard_server.sh
sudo ./setup_wireguard_server.sh
```

Lo script:
- Installa WireGuard
- Genera chiavi pubbliche/private
- Crea configurazione `/etc/wireguard/wg0.conf`
- Abilita IP forwarding

### 2. Annota le chiavi

Lo script mostrerà:
- **Public Key del Server** (da dare al Raspberry)
- **IP pubblico del Server** (da dare al Raspberry)

---

## Setup Raspberry Pi

### 1. Esegui lo script di setup

Sul **Raspberry Pi**:

```bash
cd raspberry/wireguard
chmod +x setup_wireguard_client.sh
sudo ./setup_wireguard_client.sh
```

Inserisci quando richiesto:
- Public Key del Server
- IP pubblico del Server

### 2. Annota la Public Key

Lo script mostrerà la **Public Key del Raspberry** (da aggiungere al Server)

---

## Collegamento delle configurazioni

### Sul Server

Modifica `/etc/wireguard/wg0.conf` e aggiungi nella sezione `[Peer]`:

```ini
[Peer]
PublicKey = RASPBERRY_PUBLIC_KEY_QUI
AllowedIPs = 10.8.0.2/32
```

Poi riavvia WireGuard:

```bash
sudo wg-quick down wg0 2>/dev/null
sudo wg-quick up wg0
sudo systemctl enable wg-quick@wg0
```

---

## Test della Connessione

### Dal Raspberry:

```bash
# Verifica tunnel attivo
sudo wg show

# Testa connettività
ping 10.8.0.1

# Verifica routing
ip route | grep wg0
```

### Dal Server:

```bash
# Verifica tunnel attivo
sudo wg show

# Testa connettività
ping 10.8.0.2
```

---

## Troubleshooting

### Il tunnel non si connette

1. Verifica firewall sul Server (porta 51820 UDP):
   ```bash
   sudo ufw allow 51820/udp
   ```

2. Verifica IP forwarding:
   ```bash
   sysctl net.ipv4.ip_forward
   # Deve essere = 1
   ```

3. Controlla i log:
   ```bash
   sudo journalctl -u wg-quick@wg0 -f
   ```

### Non raggiunge il server

1. Verifica le chiavi pubbliche siano corrette
2. Verifica l'IP pubblico del server sia corretto
3. Controlla NAT/Port Forwarding sul router del server

---

## Comandi Utili

```bash
# Avvia WireGuard
sudo wg-quick up wg0

# Ferma WireGuard
sudo wg-quick down wg0

# Stato connessione
sudo wg show

# Abilita all'avvio
sudo systemctl enable wg-quick@wg0

# Disabilita all'avvio
sudo systemctl disable wg-quick@wg0

# Riavvia
sudo wg-quick down wg0 && sudo wg-quick up wg0
```

---

## Configurazione Firewall (opzionale)

### Sul Server

```bash
# Permetti WireGuard
sudo ufw allow 51820/udp

# Permetti traffico dall'interfaccia VPN
sudo ufw allow in on wg0
```

---

## Prossimi Passi

Dopo aver configurato WireGuard:

1. ✅ Testa la connessione con `ping`
2. Modifica `proxy_honeypot.py` sul Raspberry per usare `10.8.0.1` come IP di T-Pot
3. Aggiorna `raspberry_settings.yaml` con l'URL del server via VPN
4. Testa il flusso completo: Raspberry → VPN → Server

---

## Note di Sicurezza

- Le chiavi private NON devono mai essere condivise
- Mantieni backup sicuri delle configurazioni
- Usa porte non standard se esposto a internet
- Considera fail2ban per proteggere la porta WireGuard
