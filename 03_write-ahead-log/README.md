# Write-Ahead Log

A write-ahead log (WAL) is a mechanism that records changes in durable storage
before each change is acknowledged so that state can be rebuilt. Whenever a
service stores data in volatile memory (e.g. RAM), it runs the risk of losing
its state due to an unexpected crash. The solution is to append each operation
as an entry to a log stored in disk before applying those changes in volatile
memory. If the service were to suddenly crash, upon reboot, it can read the WAL
to replay all the operations performed on the data so that the service can
return to the state it was before the crash.

## Assumptions

The correctness of this implementation depends on the following:

- **Single process, single event loop.** The server runs as one uvicorn
  process. Running multiple workers would give each its own in-memory store
  and have several processes appending to the same `wal.log`.
- **No `await` between a read and its write.** In `PUT /add/{key}`, the
  handler reads the current value and writes the new one without yielding to
  the event loop, so concurrent requests cannot interleave. Adding an `await`
  there, or moving the work to a thread pool, would introduce a race condition.
- **Stable storage.** Once an entry has been fsynced it is assumed to stay
  intact. Only the last entry can be torn by a crash, and `replay()` truncates
  it on startup.

# How to run the example

1. Open up a terminal and locate yourself on the `03_write-ahead-log`
   directory.

```bash
cd /path/to/patterns-of-distributed-systems/03_write-ahead-log
```

2. Generate a trace file. The resulting trace file will be written to the
   `traces` directory along with another file that contains additional
   information about the traces that were generated.

```bash
python scripts/trace_generator.py
```

Optional arguments:

 - `--num-traces`: number of operations to generate (default: 10,000)
 - `--trace-name`: name of the file where the traces will be stored.

3. Allow the shell scripts to be executable.

```bash
chmod u+x scripts/run_normal.sh scripts/run_with_failures.sh
```

4. Run the normal scenario simulation script, where the key-value database
   performs normally (no crashes) using the generated trace file and read the
   logs written to the `kvstore/logs` directory to observe the results.

```bash
./scripts/run_normal.sh
```

5. Stop and remove the running `kvstore` container.

```bash
docker compose down
```

6. Run the scenario with failures simulation script, where the key-value
   database is suddenly killed during operation (simulating a crash) using the
   same generated trace file and read the logs written to the `kvstore/logs`
   directory to observe the results.

```bash
./scripts/run_with_failures.sh
```
