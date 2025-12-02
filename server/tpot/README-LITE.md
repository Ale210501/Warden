# T-Pot Lite - Honeypot Collection Dockerizzato

Setup semplificato di T-Pot usando container individuali invece del sistema completo.

## Componenti

- **Cowrie**: SSH/Telnet honeypot (porte 2222, 2223)
- **Dionaea**: Multi-protocol honeypot (FTP, SMB, MySQL, MSSQL, SIP)
- **Honeytrap**: Network honeypot (HTTP/HTTPS su 8080, 8443)
- **Mailoney**: SMTP honeypot (porte 25, 587)
- **ELK Stack**: Elasticsearch + Logstash + Kibana per dashboard

## Avvio

```bash
cd server/tpot
docker-compose -f docker-compose-lite.yml up -d
```

## Dashboard

Accedi a Kibana: http://localhost:5601

## Risorse

- **RAM necessaria**: ~2GB minimo
- **Disco**: ~5GB per i log

## Stop

```bash
docker-compose -f docker-compose-lite.yml down
```

## Integrazione con Warden

I log degli honeypot sono disponibili in volumi Docker condivisi che possono essere letti dal backend Warden per l'analisi AI.
