# WireGuard Server Configuration for Warden

This directory contains WireGuard VPN configuration and management scripts for the Warden server.

## Setup Instructions

### 1. Install WireGuard
```bash
sudo apt-get update
sudo apt-get install -y wireguard wireguard-tools
```

### 2. Generate Keys
```bash
wg genkey | tee server_private.key | wg pubkey > server_public.key
```

**Important:** Share the `server_public.key` content with your Raspberry/PC client administrator.

### 3. Configure WireGuard
Copy the template and edit it:
```bash
cp wg-server.conf.template wg-server.conf
nano wg-server.conf
```
Fill in:
- `PrivateKey`: Content of `server_private.key`
- `PublicKey`: Public key from the client (Raspberry/PC)

### 4. Start WireGuard
```bash
sudo cp wg-server.conf /etc/wireguard/wg0.conf
sudo chmod 600 /etc/wireguard/wg0.conf
sudo wg-quick up wg0
```

### 5. Enable Auto-Start on Boot
```bash
sudo systemctl enable wg-quick@wg0
sudo systemctl start wg-quick@wg0
```

## Usage

### Manual Commands
```bash
# Start
sudo wg-quick up wg0
# Stop
sudo wg-quick down wg0
# Check status
sudo wg show wg0
```

## Testing Connection
Test if the tunnel is working:
```bash
# Ping the client through VPN
ping 10.8.0.2
```

## Security Notes
- **Never commit** `wg-server.conf` or private keys to git
- Keep private keys with `600` permissions (readable only by owner)
- Use strong, randomly generated keys
- Regularly rotate keys for better security
- Monitor connection logs for suspicious activity
