import argparse
import concurrent.futures
from typing import cast

import requests
from requests.adapters import HTTPAdapter

parser = argparse.ArgumentParser(
    description='Read a CSV trace file and generate load using n threads.'
)
_ = parser.add_argument(
    '--filepath',
    type    = str,
    default = 'traces/traces.csv',
    help    = "Path to the CSV trace file (default: 'traces/trace.csv')"
)
_ = parser.add_argument(
    '--num-threads',
    type    = int,
    default = 4,
    help    = "Number of threads to use (default: 4)"
)
args = parser.parse_args()

FILEPATH  = cast(str, args.filepath)
N_THREADS = cast(int, args.num_threads)
BASE_URL  = 'http://localhost:42000'

MAX_RETRIES_PER_REQUEST = 10
REQUEST_TIMEOUT = 5.0

colors = ['red', 'yellow', 'green', 'blue']

batches: dict[int, list[tuple[str, str, int]]] = {
    i: [] for i in range(N_THREADS)
}

def request_with_retry(
    session: requests.Session,
    method:  str,
    url:     str,
    **kwargs
):
    while True:
        try:
            return session.request(method, url, **kwargs)
        except requests.exceptions.ConnectionError:
            continue  # connection was reset/aborted, keep retrying

def run(batch: list[tuple[str, str, int]]):
    session = requests.Session()
    adapter = HTTPAdapter(max_retries=MAX_RETRIES_PER_REQUEST)
    session.mount('http://', adapter)

    for operation, color, increment in batch:
        if operation == 'GET':
            _ = request_with_retry(
                session = session,
                method  = 'GET',
                url     = f'{BASE_URL}/{color}',
                timeout = REQUEST_TIMEOUT
            )
        else:  # operation == 'PUT'
            _ = request_with_retry(
                session = session,
                method  = 'PUT',
                url     = f'{BASE_URL}/add/{color}',
                timeout = REQUEST_TIMEOUT,
                json    = {'value': increment}
            )

with open(FILEPATH, 'r') as f:
    traces = f.readlines()

for idx, trace in enumerate(traces):
    if idx == 0:  # skip the header
        continue

    operation, color, increment = trace.strip().split(',')
    n_thread = idx % N_THREADS
    batches[n_thread].append((operation, color, int(increment)))

with concurrent.futures.ThreadPoolExecutor(max_workers=N_THREADS) as executor:
    futures = [executor.submit(run, batches[i]) for i in range(N_THREADS)]
    _ = concurrent.futures.wait(futures)

for color in colors:
    response = requests.get(f'{BASE_URL}/{color}')
    print(f'{color}: {response.status_code} {response.text}')
