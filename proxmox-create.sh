#!/usr/bin/env bash
# Crea un container LXC Debian 12 su Proxmox e ci installa Life Goals.
# Da eseguire come root nella shell dell'host Proxmox.
#
# Valori modificabili anteponendoli al comando, es.:
#   STORAGE=local-zfs IP=192.168.1.50/24 GW=192.168.1.1 bash proxmox-create.sh
set -euo pipefail

CTID=${CTID:-$(pvesh get /cluster/nextid)}   # numero del container (default: il primo libero)
CT_NAME=${CT_NAME:-lifegoals}
STORAGE=${STORAGE:-}                         # dove creare il disco (default: rilevato in automatico)
TEMPLATE_STORAGE=${TEMPLATE_STORAGE:-local}  # dove stanno i template
BRIDGE=${BRIDGE:-vmbr0}
IP=${IP:-dhcp}                               # oppure es. 192.168.1.50/24
GW=${GW:-}                                   # gateway, solo con IP statico
REPO=https://github.com/anticristiancpu/lifegoals.git

echo "==> Template Debian 12"
pveam update >/dev/null
TEMPLATE=$(pveam available --section system | awk '/debian-12-standard/ {print $2}' | sort -V | tail -1)
[ -n "$TEMPLATE" ] || { echo "Template Debian 12 non trovato"; exit 1; }
pveam list "$TEMPLATE_STORAGE" | grep -q "$TEMPLATE" || pveam download "$TEMPLATE_STORAGE" "$TEMPLATE"

if [ -z "$STORAGE" ]; then
  # primo storage attivo che può ospitare dischi di container
  STORAGE=$(pvesm status --content rootdir 2>/dev/null | awk 'NR>1 && $3=="active" {print $1; exit}')
  [ -n "$STORAGE" ] || { echo "Nessuno storage per container trovato: indica STORAGE=<nome>"; pvesm status; exit 1; }
fi
echo "==> Storage per il disco: $STORAGE"

NET="name=eth0,bridge=$BRIDGE,ip=$IP"
[ -n "$GW" ] && NET="$NET,gw=$GW"

echo "==> Creo il container $CTID ($CT_NAME)"
pct create "$CTID" "$TEMPLATE_STORAGE:vztmpl/$TEMPLATE" \
  --hostname "$CT_NAME" --cores 1 --memory 256 --swap 256 \
  --rootfs "$STORAGE:2" --net0 "$NET" \
  --unprivileged 1 --features nesting=1 --onboot 1 --start 1

echo "==> Attendo la rete"
for _ in $(seq 30); do
  pct exec "$CTID" -- getent hosts github.com >/dev/null 2>&1 && break
  sleep 2
done

echo "==> Installo Life Goals"
pct exec "$CTID" -- bash -c "export DEBIAN_FRONTEND=noninteractive
  apt-get update -qq && apt-get install -y -qq git >/dev/null
  git clone -q $REPO /opt/lifegoals && bash /opt/lifegoals/install.sh"

echo "==> Fatto. Per entrare nel container: pct enter $CTID"
