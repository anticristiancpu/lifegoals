# 🎯 Life Goals

App self-hosted minimale per gestire i propri obiettivi di vita.

- **Fasi** della vita al centro (es. "Fase 1 · 2026 – 2027"), ordinate e mostrate come timeline nella barra laterale.
  La fase in corso è la prima che ha ancora obiettivi da raggiungere
- **Obiettivi** dentro ogni fase, da spuntare quando raggiunti, con data e note facoltative
- **Categorie** (icona, nome, colore) per raggruppare gli obiettivi all'interno di ogni fase
- Vista "Tutte le fasi" con l'intero percorso, oppure una fase alla volta
- Login opzionale (Basic Auth) e backup con un click

Zero dipendenze: solo Python 3 (già presente su Debian/Ubuntu). I dati stanno in un unico file `data/goals.json`.
Consuma ~15 MB di RAM.

## Installazione su Proxmox (LXC, consigliata)

### 1. Crea il container

Nell'interfaccia web di Proxmox:

1. Seleziona lo storage `local` → **CT Templates** → **Templates** → scarica `debian-12-standard`.
2. **Create CT** (in alto a destra):
   - *General*: hostname `lifegoals`, imposta la password di root, lascia "Unprivileged container" spuntato
   - *Template*: `debian-12-standard`
   - *Disks*: 2 GB · *CPU*: 1 core · *Memory*: 256 MB, swap 256 MB
   - *Network*: `vmbr0`, IPv4 **DHCP** (o un IP statico, es. `192.168.1.50/24` con gateway)
   - *Confirm*: spunta "Start after created"
3. Nelle *Options* del container imposta **Start at boot = Yes**, così riparte con il server.

### 2. Installa l'app

Apri la **Console** del container (login `root`) ed esegui:

```bash
apt update && apt install -y git
git clone https://github.com/anticristiancpu/lifegoals.git /opt/lifegoals
bash /opt/lifegoals/install.sh
```

Il repository è privato: quando `git clone` chiede le credenziali, usa il tuo utente GitHub e come password
un **token** (GitHub → Settings → Developer settings → Personal access tokens → Fine-grained,
accesso in sola lettura a *Contents* del solo repository `lifegoals`).

Alla fine lo script stampa l'indirizzo, es. `http://192.168.1.50:8080`: aprilo dal browser.

### 3. Password (consigliata)

```bash
nano /etc/systemd/system/lifegoals.service
```

Togli il `#` dalle righe `APP_USER` e `APP_PASSWORD` e scegli la password, poi:

```bash
systemctl daemon-reload && systemctl restart lifegoals
```

### Aggiornare l'app

```bash
cd /opt/lifegoals && git pull && bash install.sh
```

I tuoi dati (`/opt/lifegoals/data/`) e la password restano intatti.

### Comandi utili

```bash
systemctl status lifegoals     # stato
journalctl -u lifegoals -f     # log
```

> La Basic Auth su HTTP manda la password in chiaro: va bene in LAN; se esponi l'app fuori, mettila dietro un reverse proxy con HTTPS (Nginx Proxy Manager, Caddy, Traefik…).

## In alternativa: Docker

```bash
docker compose up -d --build
```

## Backup

- Pulsante ⬇️ nell'app, oppure copia `/opt/lifegoals/data/goals.json`.
- Per ripristinare basta rimettere il file al suo posto e riavviare il servizio.
- Anche i backup/snapshot di Proxmox del container lo includono.

## Configurazione

| Variabile      | Default              | Descrizione                         |
|----------------|----------------------|-------------------------------------|
| `PORT`         | `8080`               | Porta HTTP                          |
| `DATA_FILE`    | `./data/goals.json`  | File dei dati                       |
| `APP_USER`     | `admin`              | Utente per il login                 |
| `APP_PASSWORD` | *(vuota)*            | Se impostata, abilita il login      |
