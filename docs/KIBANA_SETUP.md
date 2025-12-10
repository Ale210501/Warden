# Kibana Setup for T-Pot Honeypot Logs

## Accesso Kibana

Apri il browser: **http://localhost:5601**

---

## 1. Creare Index Patterns

### Cowrie SSH Honeypot

1. Vai a **Management** → **Stack Management** → **Index Patterns**
2. Click **Create index pattern**
3. Index pattern: `cowrie-*`
4. Time field: `@timestamp`
5. Click **Create index pattern**

### Dionaea Multi-Protocol Honeypot

1. Click **Create index pattern**
2. Index pattern: `dionaea-*`
3. Time field: `@timestamp`
4. Click **Create index pattern**

---

## 2. Visualizzare i Dati

### Discover View

1. Vai a **Discover**
2. Seleziona index pattern: `cowrie-*`
3. Imposta time range (es. Last 24 hours)
4. Vedi tutti gli eventi SSH honeypot

### Query Utili

```kql
# Login attempts (successi)
eventid: "cowrie.login.success"

# Login attempts (falliti)
eventid: "cowrie.login.failed"

# Comandi eseguiti
eventid: "cowrie.command.input"

# Filtra per IP specifico
src_ip: "192.168.1.100"

# Eventi critici
severity: "critical"

# Tutte le sessioni SSH
eventid: "cowrie.session.*"
```

---

## 3. Dashboard di Base

### Login Attempts Dashboard

**Visualizations:**

1. **Timeline di Login**
   - Type: Line chart
   - Y-axis: Count
   - X-axis: @timestamp (Date Histogram)
   - Split series: eventid

2. **Top 10 Attacker IPs**
   - Type: Data table
   - Metrics: Count
   - Buckets: src_ip (Top 10)

3. **Username/Password Combinations**
   - Type: Tag cloud
   - Buckets: username.keyword, password.keyword
   - Size: Count

4. **Geographic Map**
   - Type: Maps
   - Layer: Documents
   - Join field: geoip.location

5. **Severity Distribution**
   - Type: Pie chart
   - Slice by: severity.keyword

### Commands Dashboard

**Visualizations:**

1. **Most Executed Commands**
   - Type: Bar chart (Horizontal)
   - Y-axis: command.keyword (Top 20)
   - X-axis: Count

2. **Commands Timeline**
   - Type: Area chart
   - Y-axis: Count
   - X-axis: @timestamp

3. **Commands by Session**
   - Type: Data table
   - Columns: session_id, src_ip, command, @timestamp

---

## 4. Alerts Configuration

### Watcher Alert per Login Success

```json
{
  "trigger": {
    "schedule": {
      "interval": "5m"
    }
  },
  "input": {
    "search": {
      "request": {
        "indices": ["cowrie-*"],
        "body": {
          "query": {
            "bool": {
              "must": [
                {"match": {"eventid": "cowrie.login.success"}},
                {"range": {"@timestamp": {"gte": "now-5m"}}}
              ]
            }
          }
        }
      }
    }
  },
  "condition": {
    "compare": {
      "ctx.payload.hits.total": {
        "gte": 1
      }
    }
  },
  "actions": {
    "log": {
      "logging": {
        "text": "SSH Login Success: {{ctx.payload.hits.total}} events in last 5 minutes"
      }
    }
  }
}
```

---

## 5. Index Lifecycle Management

Per gestire lo spazio disco, configura ILM policy:

1. **Management** → **Index Lifecycle Policies**
2. Create policy: `honeypot-logs`
3. **Hot phase**: Rollover after 30 days or 50GB
4. **Delete phase**: Delete after 90 days
5. Applica a index templates `cowrie-*` e `dionaea-*`

---

## 6. Export/Import Dashboard

### Export Dashboard

```bash
# Export dashboard configuration
curl -X GET "localhost:5601/api/saved_objects/_export" \
  -H 'kbn-xsrf: true' \
  -H 'Content-Type: application/json' \
  -d '{"type": "dashboard"}' > dashboard_export.ndjson
```

### Import Dashboard

1. **Management** → **Saved Objects**
2. Click **Import**
3. Select `dashboard_export.ndjson`
4. Click **Import**

---

## 7. Performance Tips

### Ottimizzare Query

- Usa filtri invece di query string quando possibile
- Limita time range per query pesanti
- Usa aggregations invece di raw documents

### Index Settings

```json
{
  "index": {
    "number_of_shards": 1,
    "number_of_replicas": 0,
    "refresh_interval": "30s"
  }
}
```

---

## 8. Troubleshooting

### Nessun dato in Kibana

```bash
# Verifica Elasticsearch
curl http://localhost:9200/_cat/indices?v

# Dovrebbe mostrare:
# cowrie-2025.12.10
# dionaea-2025.12.10

# Verifica Logstash logs
docker logs tpot-logstash --tail 50

# Test manuale Logstash pipeline
docker exec -it tpot-logstash logstash -f /usr/share/logstash/pipeline/cowrie.conf --config.test_and_exit
```

### Index pattern non trovato

1. Verifica che ci siano dati: **Dev Tools** → Console
   ```
   GET cowrie-*/_search
   {
     "size": 1
   }
   ```

2. Se non ci sono dati, genera traffico test:
   ```bash
   # Test SSH connection
   ssh -p 2222 root@localhost
   # Prova qualsiasi password, sarà loggata
   ```

---

## 9. Query Avanzate (DSL)

### Trova tutti i malware scaricati

```json
GET cowrie-*/_search
{
  "query": {
    "match": {
      "eventid": "cowrie.session.file_download"
    }
  },
  "sort": [{"@timestamp": "desc"}],
  "size": 100
}
```

### Top 10 password provate

```json
GET cowrie-*/_search
{
  "size": 0,
  "aggs": {
    "top_passwords": {
      "terms": {
        "field": "password.keyword",
        "size": 10
      }
    }
  }
}
```

### Analisi geografica attacchi

```json
GET cowrie-*/_search
{
  "size": 0,
  "aggs": {
    "attacks_by_country": {
      "terms": {
        "field": "geoip.country_name.keyword",
        "size": 20
      }
    }
  }
}
```

---

## 10. Integrazione con Warden Dashboard

I dati Elasticsearch possono essere interrogati anche dal Dashboard Streamlit:

```python
from elasticsearch import Elasticsearch

es = Elasticsearch(['http://localhost:9200'])

# Get recent attacks
response = es.search(
    index="cowrie-*",
    body={
        "query": {"match_all": {}},
        "size": 100,
        "sort": [{"@timestamp": "desc"}]
    }
)

for hit in response['hits']['hits']:
    print(hit['_source'])
```

---

## Risorse Utili

- [Kibana Guide](https://www.elastic.co/guide/en/kibana/current/index.html)
- [KQL Query Language](https://www.elastic.co/guide/en/kibana/current/kuery-query.html)
- [Elasticsearch DSL](https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl.html)
- [Logstash Grok Patterns](https://github.com/logstash-plugins/logstash-patterns-core/blob/main/patterns/ecs-v1/grok-patterns)
