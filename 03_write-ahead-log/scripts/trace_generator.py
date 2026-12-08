import argparse
import csv
import random
from pathlib import Path
from typing import cast

parser = argparse.ArgumentParser(
    description='Generate a CSV trace file with random weighted classes.'
)
_ = parser.add_argument(
    '--num-traces',
    type    = int,
    default = 10_000,
    help    = 'Number of trace rows to generate (default: 10000)'
)
_ = parser.add_argument(
    '--trace-name',
    type    = str,
    default = 'traces',
    help    = "Base name for output files (default: 'traces')"
)
args = parser.parse_args()

NUM_TRACES      = cast(int, args.num_traces)
TRACE_FILEPATH  = Path('traces') / f'{cast(str, args.trace_name)}.csv'
TOTALS_FILEPATH = Path('traces') / f'{cast(str, args.trace_name)}_totals.csv'

operation_dict: dict[str, float] = {
#   operation  weight
    'GET':     1.0,
    'PUT':     4.0,
}

color_dict: dict[str, float] = {
#   class      weight
    'red':     4.0,
    'yellow':  3.0,
    'green':   2.0,
    'blue':    1.0,
}

histogram: dict[str, int] = {}

with open(TRACE_FILEPATH, 'w', newline='') as csvfile:
    writer = csv.writer(csvfile)

    writer.writerow(['operation', 'color', 'increment'])

    operations = list(operation_dict.keys())
    operation_weights = list(operation_dict.values())
    colors = list(color_dict.keys())
    color_weights = list(color_dict.values())

    for _ in range(NUM_TRACES):
        operation = random.choices(operations, operation_weights)[0]
        color = random.choices(colors, color_weights)[0]
        increment = random.randint(1, 100) if operation == 'PUT' else 0

        trace = f'{operation},{color},{increment}'
        histogram[color] = histogram.get(color, 0) + increment

        writer.writerow([operation, color, increment])

with open(TOTALS_FILEPATH, 'w', newline='') as info_file:
    info_writer = csv.writer(info_file)
    info_writer.writerow(['num_traces', NUM_TRACES])

    for trace, count in histogram.items():
        info_writer.writerow([f'{trace}_total', count])

print(histogram)
