#!/usr/bin/env bash
# Deploys kvstore and runs the load generator uninterrupted.
# Baseline for comparison against run_with_failures.sh: with no crashes,
# the log should roll over cleanly into multiple segments.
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

echo "==> Running load generator (no interruptions)"
python3 scripts/load_generator.py --filepath traces/traces.csv --num-threads 4

show_segments
echo "==> Done. Inspect kvstore/segments/ and kvstore/logs/app.log."
