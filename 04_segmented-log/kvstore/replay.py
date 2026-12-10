import argparse
from pathlib import Path
from typing import Final

from segmentedwal import SegmentedWAL

SEGMENTS_DIR: Final[Path] = Path(__file__).parent / 'segments'




parser = argparse.ArgumentParser(
    description='Replay entries from a segmented WAL starting from a given index.'
)
_ = parser.add_argument(
    '--idx',
    type    = int,
    default = 0,
    help    = 'Index from which to start replaying the log entries (default: 0)'
)
args = parser.parse_args()




def main() -> None:
    swal = SegmentedWAL(SEGMENTS_DIR)

    for entry in swal.replay(from_idx=args.idx):
        print(entry)

if __name__ == '__main__':
    main()
