#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

docker compose -f infra/monitoring/docker-compose.yml stop
docker compose stop

echo "Infrastructure stopped. Database data preserved."
