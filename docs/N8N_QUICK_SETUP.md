# 🚀 GUIDA RAPIDA: Creare Workflow N8N per Warden

## PROBLEMA: Workflow non attivo/registrato

Il file JSON è vecchio formato. Creiamo il workflow **manualmente** in N8N (più semplice!).

---

## ✅ STEP-BY-STEP (5 minuti)

### 1. Apri N8N
- Vai su: http://localhost:5678
- Clicca **"New Workflow"** (pulsante + in alto)

### 2. Aggiungi Webhook Node
- Clicca sul **"+"** per aggiungere nodo
- Cerca **"Webhook"**
- Seleziona **"Webhook"** (trigger)
- Configuralo:
  ```
  HTTP Method: POST
  Path: send-alert
  Authentication: None
  Respond: Immediately
  Response Code: 200
  ```
- Clicca **"Listen for Test Event"** (importante!)

### 3. Testa il Webhook
Apri nuovo terminale PowerShell e esegui:

```powershell
$body = @{
    source_ip = "192.168.1.100"
    description = "TEST - Port scanning"
    severity = "high"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5678/webhook-test/send-alert" `
    -Method Post `
    -Body $body `
    -ContentType "application/json"
```

Dovresti vedere i dati apparire nel node Webhook in N8N!

### 4. Aggiungi Email Node
- Clicca sul **"+"** dopo il Webhook
- Cerca **"Send Email"** o **"Gmail"**
- Seleziona **"Send Email"** (se usi SMTP generico) o **"Gmail"** (se Gmail)

#### Per Gmail Node:
```
Account: [Crea credenziali Gmail OAuth2]
To: tua-email@dove-ricevere.com
Subject: 🚨 Warden Alert - {{$json.severity}} Severity
Message (HTML):
```html
<h2>🚨 Security Alert Detected</h2>
<p><strong>Source IP:</strong> {{$json.source_ip}}</p>
<p><strong>Description:</strong> {{$json.description}}</p>
<p><strong>Severity:</strong> {{$json.severity}}</p>
<p><strong>Timestamp:</strong> {{$json.timestamp}}</p>
<hr>
<p><em>Warden Network Security Monitoring System</em></p>
```

#### Per Send Email Node (SMTP):
```
From Email: your-email@gmail.com
To Email: where-to-receive@email.com
Subject: 🚨 Warden Alert - {{$json.severity}}

SMTP Settings:
  Host: smtp.gmail.com
  Port: 587
  SSL/TLS: Use STARTTLS
  Username: your-email@gmail.com
  Password: [Gmail App Password]
```

### 5. Collega i Nodi
- Trascina una connessione dal Webhook al Send Email
- Il workflow deve avere: **Webhook → Send Email**

### 6. Salva e Attiva
- In alto a sinistra: **"Save"** il workflow
- Nome: "Warden Alert Notifications"
- In alto a destra: **Toggle ON** (deve diventare verde/blu)
- Appare messaggio: "Workflow activated"

### 7. Ottieni Production Webhook URL
Una volta attivato, vedrai:
```
Production URL: http://localhost:5678/webhook/send-alert
```

Questo è l'URL che il server deve chiamare!

---

## 🧪 TEST FINALE

Con workflow **ATTIVO**, esegui:

```powershell
# Test con Production URL
$alert = @{
    source_ip = "10.20.30.40"
    dest_ip = "192.168.1.1"
    description = "Suspicious port scanning detected"
    severity = "high"
    timestamp = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss")
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5678/webhook/send-alert" `
    -Method Post `
    -Body $alert `
    -ContentType "application/json"

Write-Host "✓ Alert sent! Check your email!" -ForegroundColor Green
```

**Dovresti ricevere email in pochi secondi!** 📧

---

## 🔧 TROUBLESHOOTING

### ❌ "Webhook not registered"
**Causa**: Workflow non attivo
**Soluzione**: 
- Verifica toggle sia ON (verde/blu)
- Salva prima di attivare
- Refresh pagina N8N

### ❌ "Test URL works but Production doesn't"
**Causa**: Test URL ≠ Production URL
**Soluzione**:
- Test URL: `http://localhost:5678/webhook-test/send-alert`
- Production URL: `http://localhost:5678/webhook/send-alert`
- Usa **Production URL** quando workflow è attivo

### ❌ Email non arriva
**Causa**: Credenziali SMTP errate
**Soluzione**:
- Gmail: usa App Password, non password normale
- Verifica host/port corretti
- Controlla spam folder
- Testa manualmente credentials SMTP

### ❌ "Invalid JSON"
**Causa**: Body malformato
**Soluzione**:
```powershell
# Assicurati di usare ConvertTo-Json
$data | ConvertTo-Json
```

---

## 📊 Verifica Workflow Attivo

```powershell
# 1. Container running?
docker ps --filter "name=n8n"

# 2. Workflow attivo?
# Vai su http://localhost:5678/workflows
# Vedi workflow con toggle ON

# 3. Test webhook
curl -X POST http://localhost:5678/webhook/send-alert `
  -H "Content-Type: application/json" `
  -d '{"source_ip":"1.2.3.4","description":"Test","severity":"low"}'
```

---

## 🎯 URL CORRETTO PER SERVER API

Nel file `server/api/routes.py`, l'URL deve essere:

```python
n8n_url = "http://localhost:5678/webhook/send-alert"  # Production URL
```

**NON usare `/webhook-test/` in produzione!**

---

## ✅ CHECKLIST FINALE

- [ ] N8N container running (`docker ps`)
- [ ] Workflow creato in N8N
- [ ] Webhook node configurato (path: `send-alert`)
- [ ] Email node configurato con SMTP
- [ ] Nodi collegati (Webhook → Email)
- [ ] Workflow salvato
- [ ] Workflow ATTIVATO (toggle ON)
- [ ] Production URL testato
- [ ] Email ricevuta con successo

---

**Una volta completato, sei pronto per ricevere alert automatici! 🚨**
