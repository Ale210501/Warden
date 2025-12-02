# Dockerfile per T-Pot honeypot su Ubuntu Server
FROM ubuntu:22.04

LABEL maintainer="Your Name"
LABEL description="T-Pot honeypot deployment container"

# Impostare le variabili di ambiente
ENV DEBIAN_FRONTEND=noninteractive
ENV TPOT_VERSION=latest

# Aggiornare il sistema e installare le dipendenze di base
RUN apt-get update && apt-get upgrade -y && \
    apt-get install -y \
    build-essential \
    curl \
    wget \
    git \
    sudo \
    openssh-server \
    openssh-client \
    net-tools \
    vim \
    nano \
    htop \
    docker.io \
    docker-compose \
    python3 \
    python3-pip \
    lsb-release \
    && rm -rf /var/lib/apt/lists/*

# Creare un utente non-root per l'installazione
RUN useradd -m -s /bin/bash tpot && \
    usermod -aG sudo tpot && \
    echo "tpot ALL=(ALL) NOPASSWD: ALL" >> /etc/sudoers

# Dare permessi completi all'utente tpot su /opt
RUN mkdir -p /opt && \
    chown -R tpot:tpot /opt

# Passare all'utente tpot per l'installazione
USER tpot
WORKDIR /home/tpot

# Clonare il repository T-Pot
RUN git clone https://github.com/telekom-security/tpotce.git tpotce

# Eseguire l'installazione di T-Pot
# Usare 'n' per le domande interattive per evitare di eseguire come root
WORKDIR /home/tpot/tpotce
RUN chmod +x install.sh && \
    (echo "n" | ./install.sh) || true

# Tornare a root per la configurazione finale
USER root

# Creare il link simbolico finale
RUN ln -sf /home/tpot/tpotce /opt/tpot && \
    chown -R tpot:tpot /home/tpot/tpotce

# Esporre le porte comuni
EXPOSE 22 23 25 80 443 3306 5432 5900 8080 8888 9200 64297

# Script di avvio
COPY entrypoint.sh /usr/local/bin/entrypoint.sh
RUN chmod +x /usr/local/bin/entrypoint.sh && \
    sed -i 's/\r$//' /usr/local/bin/entrypoint.sh

WORKDIR /opt/tpot

ENTRYPOINT ["/usr/local/bin/entrypoint.sh"]
CMD ["/bin/bash"]
