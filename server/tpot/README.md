# T-Pot Honeypot Container Setup

Questa cartella contiene la configurazione Docker per eseguire **T-Pot** (The Pot), un honeypot modulare ed interattivo.

## Contenuto

- **Dockerfile**: Definisce l'immagine Docker con Ubuntu Server 22.04 e T-Pot
- **docker-compose.yml**: Configurazione completa per l'orchestrazione del container
- **entrypoint.sh**: Script di avvio per il container
- **README.md**: Questo file

## Caratteristiche

- ✅ Ubuntu Server 22.04 LTS come base
- ✅ T-Pot honeypot pre-configurato
- ✅ Docker-in-Docker per gestire i microservizi di T-Pot
- ✅ Supporto per molteplici protocolli (SSH, HTTP, SMTP, FTP, ecc.)
- ✅ Persistenza dati con volumi Docker
- ✅ Integrazione con la rete Warden
- ✅ Limiti di risorse configurabili

## Prerequisiti

- Docker Engine 20.10+
- Docker Compose 1.29+
- Almeno 4GB di RAM disponibile
- 10GB di spazio su disco

## Utilizzo

### Build dell'immagine

```bash
cd server/tpot
docker-compose build
```

### Avvio del container

```bash
docker-compose up -d
```

### Visualizzare i log

```bash
docker-compose logs -f tpot
```

### Fermare il container

```bash
docker-compose down
```

### Accesso al container

```bash
docker exec -it tpot-honeypot bash
```

## Porte esposte

| Servizio | Porta | Descrizione |
|----------|-------|-------------|
| SSH | 22 | Secure Shell |
| Telnet | 23 | Telnet Protocol |
| SMTP | 25 | Mail Protocol |
| HTTP | 80 | Web Server |
| HTTPS | 443 | Secure Web Server |
| MySQL | 3306 | Database |
| PostgreSQL | 5432 | Database |
| VNC | 5900 | Remote Desktop |
| HTTP Alt | 8080 | Alternative Web Server |
| Jupyter | 8888 | Notebook Analytics |
| Elasticsearch | 9200 | Search Engine |

## Configurazione

### Personalizzare le risorse

Modificare i limiti di risorse nel `docker-compose.yml`:

```yaml
deploy:
  resources:
    limits:
      cpus: '2'        # Numero di CPU
      memory: 4G       # Memoria RAM
```

### Aggiungere volumi

Per persistere dati specifici, aggiungere al servizio tpot:

```yaml
volumes:
  - ./data:/opt/tpot/data
  - ./logs:/var/log/tpot
```

### Variabili di ambiente

Personalizzare le variabili di ambiente nel `docker-compose.yml`:

```yaml
environment:
  - TPOT_MODE=prod
  - CUSTOM_VAR=value
```

## Troubleshooting

### Il container non si avvia

```bash
# Controllare i log
docker-compose logs tpot

# Verificare le risorse disponibili
docker system df
```

### Permessi DNS

Se il container non riesce a raggiungere internet:

```yaml
# Nel docker-compose.yml, aggiungere:
networks:
  warden-network:
    driver: bridge
    driver_opts:
      com.docker.network.driver.mtu: 1450
```

## Integrazione con Warden

Il container è configurato per connettersi alla rete `warden-network`. Verificare che gli altri servizi utilizzino la stessa rete nel loro `docker-compose.yml`:

```yaml
networks:
  - warden-network
```

## Monitoring

I dati di T-Pot sono disponibili in:
- Dashboard web: `http://localhost:64297` (porta standard T-Pot)
- SSH: `localhost:22`
- API Elasticsearch: `localhost:9200`

## Documentazione ufficiale

- [T-Pot GitHub](https://github.com/telekom-security/tpotce)
- [T-Pot Documentation](https://github.com/telekom-security/tpotce/tree/master/docs)
- [Docker Documentation](https://docs.docker.com/)

## Licenza

T-Pot è distribuito sotto licenza GPL. Verificare la licenza nel repository ufficiale.
