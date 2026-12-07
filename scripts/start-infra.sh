#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

echo "Starting CapacityDiff infrastructure..."
docker compose up -d

echo "Starting monitoring..."
docker compose -f infra/monitoring/docker-compose.yml up -d

echo "Infrastructure started."
docker compose ps
