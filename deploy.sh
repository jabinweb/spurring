#!/bin/bash
set -euo pipefail

APP_DIR="/opt/spurring"
BRANCH="${DEPLOY_BRANCH:-main}"

cd "$APP_DIR"

echo "==> Fetching $BRANCH"
git fetch origin "$BRANCH"
git reset --hard "origin/$BRANCH"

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
