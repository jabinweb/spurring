#!/bin/bash
set -euo pipefail
cd /opt/spurring
git fetch origin main
LOCAL=$(git rev-parse HEAD)
REMOTE=$(git rev-parse origin/main)
if [ "$LOCAL" = "$REMOTE" ]; then
  exit 0
fi
echo "$(date -Is) new commit $REMOTE — deploying"
exec bash /opt/spurring/deploy.sh
