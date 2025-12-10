# Configurazione Logstash per T-Pot Honeypot

## ✅ Completata il 10 Dicembre 2025

### Obiettivo
Configurare Logstash per parsare i log di Cowrie (SSH honeypot) e Dionaea (FTP/SMB/MySQL honeypot) e inviarli a Elasticsearch, poi visualizzarli su Kibana dashboard.

---

## 📁 File Creati

### Pipeline Logstash

1. **`server/tpot/logstash/pipeline/cowrie.conf`**
   - Parser per log JSON di Cowrie
   - Estrae: login attempts, comandi, sessioni
   - GeoIP enrichment per IP sorgenti
   - Severity classification
   - Output: Index `cowrie-YYYY.MM.dd`

2. **`server/tpot/logstash/pipeline/dionaea.conf`**
   - Parser per log di Dionaea
   - Estrae: connessioni FTP, SMB, MySQL, MSSQL, SIP
   - Protocol detection automatico
   - Output: Index `dionaea-YYYY.MM.dd`

### Documentazione

3. **`docs/KIBANA_SETUP.md`**
   - Guida completa setup Kibana
   - Query KQL utili
   - Dashboard templates
   - Troubleshooting

### Scripts

4. **`scripts/restart_tpot_logstash.ps1`**
   - Riavvia T-Pot con nuova configurazione
   - Verifica stato containers

5. **`scripts/setup_kibana.ps1`**
   - Configura automaticamente index patterns
   - Crea `cowrie-*` e `dionaea-*` patterns
   - Verifica connessione Elasticsearch

---

## 🚀 Setup e Avvio

### Step 1: Riavvia T-Pot con Logstash

```powershell
cd C:\Users\ale20\OneDrive\Desktop\Warden
.\scripts\restart_tpot_logstash.ps1
```

**Cosa fa:**
- Ferma containers T-Pot esistenti
- Rimuove vecchio container Logstash
- Avvia T-Pot con nuova configurazione Logstash
- Logstash legge pipeline da `server/tpot/logstash/pipeline/`

**Output atteso:**
```
✓ T-Pot restarted with Logstash configuration!
Container Status:
tpot-cowrie       Up 10 seconds
tpot-dionaea      Up 10 seconds
tpot-elasticsearch Up 10 seconds
tpot-kibana       Up 10 seconds
tpot-logstash     Up 10 seconds
```

### Step 2: Aspetta che tutto sia pronto

```powershell
# Aspetta 2-3 minuti per startup completo
Start-Sleep -Seconds 120

# Verifica Logstash logs
docker logs tpot-logstash --tail 30

# Dovresti vedere:
# "Pipeline started successfully"
# "Pipelines running" (cowrie.conf, dionaea.conf)
```

### Step 3: Genera Traffico Test

```powershell
# Test SSH honeypot (Cowrie)
ssh -p 2222 root@localhost
# Prova username: admin, password: admin123
# Esegui comandi: ls, pwd, whoami

# Test FTP honeypot (Dionaea)
ftp localhost 21
# Prova login anonimo

# Aspetta 30 secondi che Logstash processi i log
Start-Sleep -Seconds 30
```

### Step 4: Configura Kibana

```powershell
.\scripts\setup_kibana.ps1
```

**Cosa fa:**
- Aspetta che Kibana sia pronto
- Verifica indices in Elasticsearch
- Crea index pattern `cowrie-*`
- Crea index pattern `dionaea-*`

**Output atteso:**
```
✓ Kibana setup completed successfully!
Next steps:
  1. Open Kibana: http://localhost:5601
  2. Go to Discover to view honeypot data
  3. Create dashboards and visualizations
```

### Step 5: Visualizza Dati in Kibana

1. **Apri Kibana**: http://localhost:5601
2. **Vai a Discover** (menu laterale)
3. **Seleziona index pattern**: `cowrie-*`
4. **Imposta time range**: Last 1 hour
5. **Vedi eventi SSH honeypot!**

---

## 🔍 Verifiche

### 1. Verifica Containers

```powershell
docker ps --filter "name=tpot"
```

Tutti i container devono essere `Up`:
- tpot-cowrie
- tpot-dionaea
- tpot-elasticsearch
- tpot-kibana
- tpot-logstash

### 2. Verifica Elasticsearch Indices

```powershell
Invoke-RestMethod -Uri "http://localhost:9200/_cat/indices?v"
```

Dovresti vedere:
```
health status index                docs.count
yellow open   cowrie-2025.12.10    42
yellow open   dionaea-2025.12.10   15
```

### 3. Verifica Logstash Pipeline

```powershell
docker exec tpot-logstash ls -lh /usr/share/logstash/pipeline/
```

Deve mostrare:
```
cowrie.conf
dionaea.conf
README.md
```

### 4. Verifica Kibana Index Patterns

```powershell
Invoke-RestMethod -Uri "http://localhost:5601/api/data_views" `
    -Headers @{"kbn-xsrf"="true"}
```

Deve contenere `cowrie-*` e `dionaea-*`.

---

## 📊 Kibana - Visualizzazioni

### Query KQL Utili

```kql
# Login SSH riusciti
eventid: "cowrie.login.success"

# Login SSH falliti
eventid: "cowrie.login.failed"

# Comandi eseguiti
eventid: "cowrie.command.input"

# Eventi critici
severity: "critical"

# IP specifico
src_ip: "192.168.1.100"

# Ultimi 1000 eventi da un paese
geoip.country_name: "China"
```

### Dashboard Templates

#### 1. SSH Attacks Overview

**Visualizations:**
- Timeline: Line chart con eventid split
- Top Attacker IPs: Data table con src_ip
- Geographic Map: World map con geoip.location
- Username/Password Cloud: Tag cloud
- Severity Pie: Distribution by severity

#### 2. Commands Executed

**Visualizations:**
- Top Commands: Bar chart con command.keyword
- Commands Timeline: Area chart
- Commands per Session: Data table

#### 3. Protocol Analysis

**Visualizations:**
- Protocols Distribution: Pie chart (SSH, FTP, SMB, MySQL)
- Attacks per Protocol: Bar chart
- Protocol Timeline: Line chart

---

## 🔧 Troubleshooting

### ❌ Nessun dato in Kibana

**Causa:** Logstash non sta processando log

**Fix:**
```powershell
# 1. Verifica Cowrie sta generando log
docker exec tpot-cowrie ls -lh /cowrie/cowrie-git/var/log/cowrie/
# Dovrebbe esserci cowrie.json

# 2. Verifica Logstash vede i file
docker exec tpot-logstash ls -lh /logs/cowrie/
# Dovrebbe mostrare file .json

# 3. Verifica configurazione pipeline
docker exec tpot-logstash cat /usr/share/logstash/pipeline/cowrie.conf

# 4. Riavvia Logstash
docker restart tpot-logstash

# 5. Monitora logs in real-time
docker logs -f tpot-logstash
```

### ❌ Index pattern non trovato

**Causa:** Nessun indice ancora creato

**Fix:**
```powershell
# Genera traffico test
ssh -p 2222 root@localhost

# Aspetta 30 secondi
Start-Sleep -Seconds 30

# Verifica indici
Invoke-RestMethod -Uri "http://localhost:9200/_cat/indices?v"

# Se ancora nessun indice, controlla Logstash
docker logs tpot-logstash --tail 50
```

### ❌ Logstash in crash loop

**Causa:** Errore configurazione pipeline

**Fix:**
```powershell
# Test configurazione
docker exec tpot-logstash logstash -f /usr/share/logstash/pipeline/cowrie.conf --config.test_and_exit

# Vedi errori dettagliati
docker logs tpot-logstash | Select-String "ERROR"

# Verifica sintassi file
Get-Content server\tpot\logstash\pipeline\cowrie.conf
```

### ❌ Elasticsearch non risponde

**Causa:** Elasticsearch non avviato o fuori memoria

**Fix:**
```powershell
# Verifica status
Invoke-RestMethod -Uri "http://localhost:9200/_cluster/health"

# Aumenta memoria se necessario (docker-compose-lite.yml)
# ES_JAVA_OPTS=-Xms512m -Xmx512m → -Xms1g -Xmx1g

# Riavvia container
docker restart tpot-elasticsearch
```

---

## 📈 Performance

### Log Retention

**Default:** Indices infiniti (occupano spazio)

**Recommended:** ILM Policy per cancellazione automatica

```bash
# Kibana → Management → Index Lifecycle Policies
# Create policy "honeypot-logs"
# Hot phase: Rollover dopo 30 giorni o 50GB
# Delete phase: Cancella dopo 90 giorni
```

### Logstash Tuning

Se Logstash è lento, aumenta risorse in `docker-compose-lite.yml`:

```yaml
environment:
  - "LS_JAVA_OPTS=-Xms512m -Xmx512m"  # Aumenta a -Xms1g -Xmx1g
```

### Elasticsearch Shards

Per piccoli deployment, riduci shards:

```bash
# Dev Tools → Console
PUT _template/honeypot_template
{
  "index_patterns": ["cowrie-*", "dionaea-*"],
  "settings": {
    "number_of_shards": 1,
    "number_of_replicas": 0
  }
}
```

---

## 🎨 Esempi Dashboard Export

Dashboard pre-configurate in `docs/kibana_dashboards/`:

1. **`ssh_attacks_overview.ndjson`**
   - Timeline login attempts
   - Top attackers
   - Geographic distribution
   - Credentials attempted

2. **`commands_analysis.ndjson`**
   - Most executed commands
   - Commands by IP
   - Dangerous commands (rm, wget, curl)

3. **`honeypot_overview.ndjson`**
   - All protocols
   - Attack distribution
   - Severity levels
   - Time-based trends

**Import:**
1. Kibana → Management → Saved Objects
2. Import → Select `.ndjson` file
3. Click Import

---

## 🔗 Integrazione con Warden Dashboard

Il Dashboard Streamlit può interrogare Elasticsearch:

```python
# dashboard/elk_integration.py
from elasticsearch import Elasticsearch

es = Elasticsearch(['http://localhost:9200'])

def get_recent_attacks(limit=100):
    response = es.search(
        index="cowrie-*",
        body={
            "query": {"match_all": {}},
            "size": limit,
            "sort": [{"@timestamp": "desc"}]
        }
    )
    return [hit['_source'] for hit in response['hits']['hits']]

def get_top_attackers(limit=10):
    response = es.search(
        index="cowrie-*",
        body={
            "size": 0,
            "aggs": {
                "top_ips": {
                    "terms": {"field": "src_ip.keyword", "size": limit}
                }
            }
        }
    )
    return response['aggregations']['top_ips']['buckets']
```

---

## 📚 Risorse

### Documentazione

- **Logstash Grok Patterns**: https://github.com/logstash-plugins/logstash-patterns-core
- **Kibana Query Language (KQL)**: https://www.elastic.co/guide/en/kibana/current/kuery-query.html
- **Elasticsearch DSL**: https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl.html

### Cowrie

- **GitHub**: https://github.com/cowrie/cowrie
- **Log Format**: https://cowrie.readthedocs.io/en/latest/INSTALL.html#json-logging

### T-Pot

- **GitHub**: https://github.com/telekom-security/tpotce
- **Documentation**: https://github.com/telekom-security/tpotce/tree/master/docs

---

## ✅ Checklist Completamento

- [x] Pipeline Logstash `cowrie.conf` creata
- [x] Pipeline Logstash `dionaea.conf` creata
- [x] Docker Compose aggiornato con mount pipeline
- [x] Script `restart_tpot_logstash.ps1` creato
- [x] Script `setup_kibana.ps1` creato
- [x] Documentazione `KIBANA_SETUP.md` creata
- [x] Guida completa `LOGSTASH_CONFIGURATION.md`

### Prossimi Passi (Opzionali)

- [ ] Creare dashboard pre-configurate (`.ndjson` export)
- [ ] Configurare ILM policy per retention
- [ ] Integrare Elasticsearch nel Dashboard Streamlit
- [ ] Configurare alerts in Kibana Watcher
- [ ] Aggiungere GeoIP database update automatico
- [ ] Configurare Logstash per Honeytrap logs

---

**Documentazione creata il:** 10 Dicembre 2025  
**Versione:** 1.0.0  
**Tempo stimato setup:** 20 minuti
