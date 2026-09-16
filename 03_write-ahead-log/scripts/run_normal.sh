#!/usr/bin/env bash
# Deploys kvstore and runs the load generator uninterrupted.
# Baseline for comparison against run_with_failures.sh.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

wait_for_server() {
  until curl -s -o /dev/null "http://localhost:42000/red"; do
    sleep 0.5
  done
}

echo "==> Resetting local WAL/app logs for a clean demo run"
rm -f kvstore/logs/*.log

echo "==> Starting kvstore"
docker compose up -d --build

echo "==> Waiting for kvstore to accept connections"
wait_for_server
echo "==> kvstore is up"

echo "==> Running load generator (no interruptions)"
python3 scripts/load_generator.py --filepath traces/traces.csv --num-threads 4

echo
echo "==> Done. Inspect kvstore/logs/wal.log and kvstore/logs/app.log."
