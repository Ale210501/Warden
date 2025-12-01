#!/bin/bash

# Script di avvio per il container T-Pot

# Avviare il servizio SSH
service ssh start

# Avviare Docker
dockerd &

# Attendi che Docker sia pronto
sleep 5

# Navigare alla directory di T-Pot e avviare i servizi
cd /opt/tpot

# Avviare i contenitori T-Pot
docker-compose up -d

# Mantener il container in esecuzione
tail -f /dev/null
