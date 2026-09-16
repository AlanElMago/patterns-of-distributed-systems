#!/usr/bin/env bash
# Deploys kvstore and runs the load generator while killing and
# restarting the container 3 times mid-run, to exercise WAL recovery.
# `docker compose kill` sends SIGKILL -- no graceful shutdown, so any
# in-flight write that hadn't been flushed+fsynced is genuinely lost,
# and any entry torn mid-write must be caught by replay() on restart.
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

echo "==> Running load generator in the background, with 3 kill/restart cycles"
python3 scripts/load_generator.py --filepath traces/traces.csv --num-threads 4 &
LOAD_PID=$!

for i in 1 2 3; do
  sleep 2
  echo "==> [cycle $i] docker compose kill kvstore"
  docker compose kill kvstore

  sleep 1
  echo "==> [cycle $i] docker compose start kvstore"
  docker compose start kvstore

  wait_for_server
  echo "==> [cycle $i] kvstore back up"
done

echo "==> Waiting for load generator to finish"
wait "$LOAD_PID"

echo
echo "==> Done. Inspect kvstore/logs/wal.log and kvstore/logs/app.log to see recovery in action."
echo "==> Adjust the 'sleep 2' between cycles if your traces.csv runs faster/slower than expected."
