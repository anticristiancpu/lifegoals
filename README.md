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

1. Crea un container LXC **Debian 12**, unprivileged, 1 core, 128–256 MB RAM, 2 GB disco.
2. Copia la cartella nel container (dall'host Proxmox, con `<ID>` = numero del container):
   ```bash
   pct exec <ID> -- mkdir -p /opt/lifegoals
   pct push <ID> app.py /opt/lifegoals/app.py
   pct push <ID> index.html /opt/lifegoals/index.html
   pct push <ID> lifegoals.service /etc/systemd/system/lifegoals.service
   ```
3. Dentro il container (`pct enter <ID>`):
   ```bash
   useradd --system --home /opt/lifegoals --shell /usr/sbin/nologin lifegoals
   mkdir -p /opt/lifegoals/data && chown -R lifegoals: /opt/lifegoals
   systemctl daemon-reload && systemctl enable --now lifegoals
   ```
4. Apri `http://<IP-del-container>:8080`.

Per mettere una password: modifica `/etc/systemd/system/lifegoals.service` (righe `APP_USER` / `APP_PASSWORD`),
poi `systemctl daemon-reload && systemctl restart lifegoals`.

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
