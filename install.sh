#!/usr/bin/env bash
# Installa o aggiorna Life Goals in un container Debian/Ubuntu.
# Uso (come root, dalla cartella del repository):  bash install.sh
set -euo pipefail
cd "$(dirname "$0")"
DIR=$(pwd)

command -v python3 >/dev/null || { apt-get update && apt-get install -y python3; }
id lifegoals &>/dev/null || useradd --system --home "$DIR" --shell /usr/sbin/nologin lifegoals
mkdir -p "$DIR/data"
chown -R lifegoals: "$DIR/data"

# Il servizio viene creato solo la prima volta, così la password impostata non viene sovrascritta.
if [ ! -f /etc/systemd/system/lifegoals.service ]; then
  sed "s#/opt/lifegoals#$DIR#g" lifegoals.service > /etc/systemd/system/lifegoals.service
fi
systemctl daemon-reload
systemctl enable lifegoals >/dev/null 2>&1
systemctl restart lifegoals

echo "Life Goals attivo su http://$(hostname -I | awk '{print $1}'):8080"
