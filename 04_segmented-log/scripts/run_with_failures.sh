#!/usr/bin/env bash
# Deploys kvstore and runs the load generator while killing and
# restarting the container 3 times mid-run, to exercise segmented log
# recovery. `docker compose kill` sends SIGKILL -- no graceful shutdown,
# so any in-flight write that hadn't been flushed+fsynced is genuinely
# lost, and any entry torn mid-write must be caught by replay() on restart.
# The log rolls over to a new segment every 1,000 entries, so a kill can
# land in the middle of a roll; restart must still find every segment and
# replay them in log order.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
cd "$PROJECT_DIR"

wait_for_server() {
  until curl -s -o /dev/null "http://localhost:42000/red"; do
    sleep 0.5
  done
}

show_segments() {
  local count
  count="$(find kvstore/segments -type f ! -name .gitignore | wc -l)"
  echo "==> $count segment file(s) in kvstore/segments:"
  ls -l kvstore/segments
}

echo "==> Resetting app logs and log segments for a clean demo run"
rm -f kvstore/logs/*.log
find kvstore/segments -mindepth 1 ! -name .gitignore -delete

echo "==> Starting kvstore"
docker compose up -d --build

echo "==> Waiting for kvstore to accept connections"
wait_for_server
echo "==> kvstore is up"

echo "==> Running load generator in the background, with 3 kill/restart cycles"
python3 scripts/load_generator.py --filepath traces/traces.csv --num-threads 4 &
LOAD_PID=$!

for i in 1 2 3; do
  sleep 3
  echo "==> [cycle $i] docker compose kill kvstore"
  docker compose kill kvstore
  show_segments

  sleep 1
  echo "==> [cycle $i] docker compose start kvstore"
  docker compose start kvstore

  wait_for_server
  echo "==> [cycle $i] kvstore back up"
done

echo "==> Waiting for load generator to finish"
wait "$LOAD_PID"

show_segments
echo "==> Done. Inspect kvstore/segments/ and kvstore/logs/app.log to see recovery in action."
echo "==> Adjust the 'sleep 3' between cycles if your traces.csv runs faster/slower than expected."
