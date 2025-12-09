# GUIDA: Attivare Webhook N8N per Email Alerts

## PROBLEMA
Il webhook N8N non è registrato, quindi le email non vengono inviate.

## SOLUZIONE RAPIDA (2 minuti)

### Passo 1: Apri N8N
- Vai su: http://localhost:5678/workflows
- Dovresti vedere il workflow "Send Alert Email"

### Passo 2: Apri il Workflow
- Clicca sul nome del workflow per aprirlo
- Vedrai il canvas con i nodi

### Passo 3: Configura Webhook Node
Clicca sul nodo **Webhook** e verifica:
```
HTTP Method: POST
Path: send-alert
Authentication: None
Respond: Immediately
Response Code: 200
```

### Passo 4: Configura Email Node
Clicca sul nodo **Send Email** e configura:

#### Per Gmail:
```
From Email: tua-email@gmail.com
To Email: dove-ricevere-alert@gmail.com
Subject: 🚨 Warden Alert - {{$json.severity}}

SMTP Settings:
  Host: smtp.gmail.com
  Port: 587
  SSL/TLS: Use STARTTLS
  Username: tua-email@gmail.com
  Password: [Gmail App Password]
```

**IMPORTANTE**: Gmail richiede App Password, non la password normale!
- Vai su: https://myaccount.google.com/security
- Cerca "App passwords"
- Genera password per "Mail"
- Usa quella password nel campo Password di N8N

#### Per Outlook:
```
SMTP Settings:
  Host: smtp-mail.outlook.com
  Port: 587
  SSL/TLS: Use STARTTLS
  Username: tua-email@outlook.com
  Password: [password normale]
```

### Passo 5: SALVA e ATTIVA
1. Clicca **"Save"** in alto a sinistra
2. Clicca il **toggle** in alto a destra (deve diventare ON/verde)
3. Vedrai: "Workflow activated"

### Passo 6: Verifica Production URL
Una volta attivo, vedrai in basso nel webhook node:
```
Production URL: http://localhost:5678/webhook/send-alert
```

Questo è l'URL che il server chiama!

---

## TEST DOPO ATTIVAZIONE

Esegui nel terminale:
```powershell
.\scripts\test_n8n_active.ps1
```

Dovresti vedere:
- ✓✓✓ SUCCESSO!
- "Workflow was started"

Poi controlla email (anche spam)!

---

## TROUBLESHOOTING

### Webhook ancora non registrato?
- Assicurati che toggle sia ON (verde)
- Ricarica pagina N8N (F5)
- Salva di nuovo e attiva

### Email non arriva?
1. Controlla spam folder
2. Verifica credenziali SMTP corrette
3. Gmail: usa App Password (non password normale)
4. Testa manualmente SMTP in N8N (Execute Node)

### Errore "Workflow not found"?
- Il workflow deve essere salvato prima
- Dai un nome: "Send Alert Email"
- Salva con Ctrl+S o pulsante Save

---

## CONFIGURAZIONE COMPLETA MESSAGGIO EMAIL

Nel nodo Send Email, usa questo body HTML:

```html
<h2>🚨 Security Alert Detected</h2>
<table style="border-collapse: collapse; width: 100%;">
  <tr>
    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Source IP:</strong></td>
    <td style="padding: 8px; border: 1px solid #ddd;">{{$json.source_ip}}</td>
  </tr>
  <tr>
    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Destination IP:</strong></td>
    <td style="padding: 8px; border: 1px solid #ddd;">{{$json.dest_ip}}</td>
  </tr>
  <tr>
    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Description:</strong></td>
    <td style="padding: 8px; border: 1px solid #ddd;">{{$json.description}}</td>
  </tr>
  <tr>
    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Severity:</strong></td>
    <td style="padding: 8px; border: 1px solid #ddd;">
      <span style="color: red; font-weight: bold;">{{$json.severity}}</span>
    </td>
  </tr>
  <tr>
    <td style="padding: 8px; border: 1px solid #ddd;"><strong>Timestamp:</strong></td>
    <td style="padding: 8px; border: 1px solid #ddd;">{{$json.timestamp}}</td>
  </tr>
</table>

<hr>
<p style="color: #666; font-size: 12px;">
  <em>Warden Network Security Monitoring System</em>
</p>
```

---

## DOPO CONFIGURAZIONE

Una volta completato:
1. Il workflow sarà ATTIVO
2. Ogni pacchetto malevolo rilevato triggererà email
3. Puoi vedere executions in N8N > Executions tab

**Flusso completo:**
```
Pacchetto → Server API → AI Detection → N8N Webhook → Email → TUA INBOX
```

🎯 Ora configura N8N e poi testa con `.\scripts\test_system.ps1`
