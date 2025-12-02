#!/bin/bash

# Script di avvio per il container T-Pot con Docker-in-Docker

echo "Starting T-Pot Honeypot Container..."

# Avviare il servizio SSH
echo "Starting SSH service..."
service ssh start

# Verifica che Docker socket sia disponibile
if [ -S /var/run/docker.sock ]; then
    echo "Docker socket found, starting T-Pot services..."
    
    # Naviga alla directory di T-Pot
    cd /opt/tpot
    
    # Verifica se esiste docker-compose.yml
    if [ -f "docker-compose.yml" ]; then
        echo "Found docker-compose.yml, starting T-Pot containers..."
        docker-compose up -d 2>&1 | tee /var/log/tpot-startup.log
        
        # Mostra lo stato dei container
        sleep 10
        echo "T-Pot containers status:"
        docker-compose ps
    else
        echo "WARNING: docker-compose.yml not found in /opt/tpot"
        echo "T-Pot may require manual configuration"
    fi
else
    echo "WARNING: Docker socket not available"
    echo "T-Pot services cannot start without Docker"
fi

echo ""
echo "T-Pot container is running."
echo "Access T-Pot dashboard at: https://YOUR_SERVER_IP:64297"
echo ""

# Mantener il container in esecuzione e mostra i log
tail -f /var/log/tpot-startup.log 2>/dev/null || tail -f /dev/null
