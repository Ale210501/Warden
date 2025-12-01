# Dockerfile per Raspberry Pi - Warden Network Monitor
FROM python:3.11-slim

# Imposta la directory di lavoro
WORKDIR /app

# Installa dipendenze di sistema per Scapy e network tools
RUN apt-get update && apt-get install -y \
    tcpdump \
    libpcap-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copia i requirements e installa le dipendenze Python
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia il codice sorgente
COPY . .

# Copia anche i moduli condivisi
COPY ../shared /app/shared

# Espone la porta per comunicazioni (se necessario)
EXPOSE 8080

# Variabili d'ambiente
ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=INFO

# Comando di avvio
CMD ["python", "main.py"]
