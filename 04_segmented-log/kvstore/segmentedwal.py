import io
import logging
import os
import pickle
import time
from collections.abc import Generator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Final

SEGMENT_PREFIX: Final[str] = 'segment_'
SEGMENT_SIZE:   Final[int] = 1000  # entries




log = logging.getLogger('uvicorn.app')




@dataclass
class WALEntry:
    idx:       int
    timestamp: int
    data:      Any

class WALSegment:
    _file:       io.BufferedRandom
    _init_idx:   int
    _offest_idx: int

    def __init__(self, file: io.BufferedRandom, init_idx: int):
        self._file       = file
        self._init_idx   = init_idx
        self._offest_idx = 0

    def __iter__(self):
        return self

    def __next__(self) -> WALEntry:
        curr_pos = self._file.tell()

        try:
            if not self._file.peek(1):
                raise StopIteration

            len_prefix = self._file.read(4)

            if len(len_prefix) < 4:
                log.error('truncated entry detected')
                self._handle_truncated_entry(pos=curr_pos)
                raise StopIteration

            entry_len   = int.from_bytes(len_prefix)
            entry_bytes = self._file.read(entry_len)

            if len(entry_bytes) < entry_len:
                log.error('truncated entry detected')
                self._handle_truncated_entry(pos=curr_pos)
                raise StopIteration

            entry: WALEntry = pickle.loads(entry_bytes)

            self._offest_idx += 1
        except pickle.UnpicklingError as e:
            log.error(e)
            self._handle_truncated_entry(pos=curr_pos)
            raise StopIteration

        return entry

    def _handle_truncated_entry(self, pos: int) -> None:
        log.info('truncating write-ahead log at last valid entry...')
        self._file.truncate(pos)

    @property
    def init_idx(self) -> int:
        return self._init_idx

    @property
    def offset_idx(self) -> int:
        return self._offest_idx

    def append(self, data: Any) -> None:
        idx   = self._init_idx + self._offest_idx
        entry = WALEntry(idx, time.time_ns(), data)
        entry_bytes = pickle.dumps(entry)
        entry_len   = len(entry_bytes).to_bytes(4)

        self._file.write(entry_len)
        self._file.write(entry_bytes)
        self._file.flush()

        os.fsync(self._file)

        self._offest_idx += 1

    def close(self) -> None:
        self._file.close()

    def forward(self, n: int) -> None:
        for _ in range(n):
            try:
                next(self)
            except StopIteration:
                raise ValueError(f'idx {self._init_idx + n} out of bounds')

    @classmethod
    def build(cls, path: Path) -> 'WALSegment':
        file     = open(path, 'a+b')  # ruff: ignore[SIM115]
        init_idx = int(path.stem.removeprefix(SEGMENT_PREFIX))

        file.seek(0)

        return cls(file, init_idx)

class SegmentedWAL:
    _segments_dir: Path
    _curr_segment: WALSegment | None

    def __init__(self, dir: Path):
        self._segments_dir = dir
        self._curr_segment = None

    def __del__(self) -> None:
        if self._curr_segment is not None:
            self._curr_segment.close()

    def append(self, data: Any) -> None:
        if self._curr_segment is None:
            raise ValueError('no segment opened to append data')

        if self._curr_segment.offset_idx >= SEGMENT_SIZE:  # maybe roll
            self._curr_segment.close()

            segment_idx = self._curr_segment.init_idx + SEGMENT_SIZE
            filename = SEGMENT_PREFIX + str(segment_idx).zfill(10) + '.log'
            path = self._segments_dir / filename

            self._curr_segment = WALSegment.build(path)

        self._curr_segment.append(data)

    def replay(self, from_idx: int=0) -> Generator[WALEntry, None, None]:
        curr_segment: WALSegment | None = None
        target_segment_idx = (from_idx // SEGMENT_SIZE) * SEGMENT_SIZE

        for path in sorted(self._segments_dir.iterdir()):
            if path.name == '.gitignore':
                continue

            curr_segment_idx = int(path.stem.removeprefix(SEGMENT_PREFIX))

            if target_segment_idx >= curr_segment_idx + SEGMENT_SIZE:
                continue

            log.info(f'replaying write-ahead-log {path.name}...')

            curr_segment = WALSegment.build(path)
            curr_segment.forward(from_idx - curr_segment.init_idx)

            yield from curr_segment

            if curr_segment.offset_idx >= SEGMENT_SIZE:
                curr_segment.close()

                log.info(f'write-ahead-log {path.name} replay complete')

        if curr_segment is not None:
            self._curr_segment = curr_segment
            return

        if from_idx > 0:
            raise ValueError(f'idx {from_idx} out of bounds')

        filename = SEGMENT_PREFIX + ('0' * 10) + '.log'
        path = self._segments_dir / filename
        self._curr_segment = WALSegment.build(path)
