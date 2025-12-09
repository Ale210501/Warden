# 📧 Guida Configurazione N8N - Notifiche Email Warden

## 🚀 STEP 1: Accedi a N8N

N8N è già avviato! Aperto in: http://localhost:5678

**Prima volta?**
- Crea account N8N (email + password)
- Completa setup iniziale

---

## 📥 STEP 2: Importa Workflow

1. Nel menu laterale sinistro, clicca su **"Workflows"**
2. Clicca sul pulsante **"+"** o **"Import from File"**
3. Seleziona il file:
   ```
   server\n8n\workflows\send_alert_email.json
   ```
4. Il workflow "Warden Alert Email" verrà importato

---

## ⚙️ STEP 3: Configura Email Node

Nel workflow importato, devi configurare il nodo **"Send Email"**:

### 📮 **Per Gmail** (consigliato):

1. **Clicca sul nodo "Send Email"** nel workflow
2. Compila i campi:

```yaml
SMTP Host: smtp.gmail.com
SMTP Port: 587
Security: STARTTLS
From Email: tua-email@gmail.com
From Name: Warden Security Alert
To Email: destinatario@email.com  # Dove vuoi ricevere gli alert
Username: tua-email@gmail.com
Password: [Vedi sotto per App Password]
```

#### 🔐 Come ottenere Gmail App Password:

1. Vai su: https://myaccount.google.com/security
2. Abilita **"2-Step Verification"** (se non già attiva)
3. Cerca **"App passwords"** nella barra di ricerca
4. Clicca su "App passwords"
5. Seleziona:
   - App: **Mail**
   - Device: **Windows Computer**
6. Clicca **"Generate"**
7. Copia la password generata (16 caratteri, es: `abcd efgh ijkl mnop`)
8. Usa questa password nel campo "Password" di N8N (senza spazi)

---

### 📮 **Per Outlook/Hotmail**:

```yaml
SMTP Host: smtp.office365.com
SMTP Port: 587
Security: STARTTLS
From Email: tua-email@outlook.com
To Email: destinatario@email.com
Username: tua-email@outlook.com
Password: tua-password-outlook
```

---

### 📮 **Per Yahoo Mail**:

```yaml
SMTP Host: smtp.mail.yahoo.com
SMTP Port: 587
Security: STARTTLS
From Email: tua-email@yahoo.com
To Email: destinatario@email.com
Username: tua-email@yahoo.com
Password: [App Password Yahoo]
```

---

## ✅ STEP 4: Attiva Workflow

1. Dopo aver configurato l'email, clicca **"Save"** in alto a destra
2. Clicca sul **toggle switch** in alto per attivare il workflow
3. Il workflow diventerà **"Active"** (verde)

---

## 🧪 STEP 5: Test Email

Testa se funziona inviando un alert di prova:

```powershell
# Dalla root del progetto Warden
.\scripts\test_n8n.ps1
```

Oppure manualmente:

```powershell
$body = @{
    source_ip = "192.168.1.100"
    dest_ip = "10.0.0.1"
    description = "TEST ALERT - Port scanning detected"
    timestamp = (Get-Date).ToString("yyyy-MM-ddTHH:mm:ss")
    severity = "high"
    alert_type = "malicious_traffic"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5678/webhook/send-alert" `
    -Method Post `
    -Body $body `
    -ContentType "application/json"

Write-Host "Test alert inviato! Controlla la tua email." -ForegroundColor Green
```

**Dovresti ricevere un'email con:**
- Subject: "🚨 Warden Security Alert - Malicious Traffic Detected"
- Body con dettagli dell'alert (IP, descrizione, timestamp, severity)

---

## 🔗 STEP 6: Verifica Webhook URL

Il webhook deve essere:
```
http://localhost:5678/webhook/send-alert
```

Questo URL è già configurato nel Server API (`server/api/routes.py`) per inviare alert automaticamente quando l'AI rileva traffico malevolo.

---

## 🎯 Come funziona nel Sistema Completo

```
1. Raspberry cattura pacchetto malevolo
   ↓
2. Invia al Server API (POST /api/packets)
   ↓
3. AI analizza e rileva anomalia
   ↓
4. Server chiama N8N webhook (POST /webhook/send-alert)
   ↓
5. N8N invia email con dettagli alert
   ↓
6. Ricevi email istantaneamente! 📧
```

---

## 🐛 Troubleshooting

### ❌ Errore: "Authentication failed"

**Soluzione Gmail**:
- Assicurati di usare **App Password**, non la password normale Gmail
- Verifica che 2-Step Verification sia abilitata
- Controlla che non ci siano spazi nella password

**Soluzione Outlook**:
- Verifica username e password corretti
- Potrebbe essere necessario abilitare "Less secure app access"

---

### ❌ Errore: "Connection refused"

**Soluzione**:
- Verifica che n8n sia in esecuzione: `docker ps | Select-String "n8n"`
- Controlla firewall Windows non blocchi porta 5678
- Prova ad accedere: http://localhost:5678

---

### ❌ Workflow non si attiva

**Soluzione**:
- Salva il workflow prima di attivarlo
- Verifica che tutti i nodi siano configurati correttamente (nessun errore rosso)
- Riavvia N8N: `docker restart n8n`

---

### ❌ Non ricevo email di test

**Soluzione**:
- Controlla cartella SPAM/Posta indesiderata
- Verifica log N8N: `docker logs n8n --tail 50`
- Testa connessione SMTP manualmente
- Verifica che l'email "To" sia corretta

---

## 📊 Verifica Configurazione

Esegui questo per verificare tutto:

```powershell
# 1. N8N running?
docker ps --filter "name=n8n"

# 2. Workflow attivo?
# Vai su http://localhost:5678/workflows
# Vedi "Warden Alert Email" con status "Active"

# 3. Webhook funziona?
curl -X POST http://localhost:5678/webhook/send-alert `
  -H "Content-Type: application/json" `
  -d '{"source_ip":"1.2.3.4","description":"Test"}'

# 4. Server API configurato per chiamare webhook?
# Verifica file: server/api/routes.py linea ~85
# Deve contenere: requests.post(n8n_url, ...)
```

---

## 🎉 Completato!

Una volta configurato:
- ✅ N8N in esecuzione
- ✅ Workflow importato e attivo
- ✅ Email configurata e testata
- ✅ Webhook pronto a ricevere alert

**Ora quando l'AI rileva traffico malevolo, riceverai email automaticamente!** 📧🚨

---

## 📝 Note Aggiuntive

### Personalizzazione Email

Puoi modificare il template email nel workflow N8N:
1. Clicca sul nodo "Send Email"
2. Modifica campi "Subject" e "Body"
3. Usa variabili: `{{$json["source_ip"]}}`, `{{$json["description"]}}`, etc.

### Email Multiple

Per inviare a più destinatari:
```
To Email: email1@example.com, email2@example.com, email3@example.com
```

### Priorità Email

Nel nodo email, puoi aggiungere:
```yaml
Headers:
  X-Priority: 1
  Importance: high
```

---

**Prossimo step**: Avvia Server API per attivare l'intero flusso!

```powershell
cd server
python -m uvicorn api.app:app --host 0.0.0.0 --port 8000
```
