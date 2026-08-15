#!/bin/bash
set -euo pipefail

APP_DIR="/opt/spurring"
BRANCH="${DEPLOY_BRANCH:-main}"
LOCK_FILE="/var/lock/spurring-deploy.lock"

cd "$APP_DIR"

exec 9>"$LOCK_FILE"
if ! flock -n 9; then
  echo "Deploy already running, exiting"
  exit 0
fi

echo "==> Fetching $BRANCH"
git fetch origin "$BRANCH"
git reset --hard "origin/$BRANCH"
chmod +x deploy.sh scripts/*.sh 2>/dev/null || true

echo "==> Building and restarting containers"
if docker compose version >/dev/null 2>&1; then
  COMPOSE="docker compose"
else
  COMPOSE="docker-compose"
fi

$COMPOSE build
$COMPOSE up -d --remove-orphans

echo "==> Deploy complete"
$COMPOSE ps
