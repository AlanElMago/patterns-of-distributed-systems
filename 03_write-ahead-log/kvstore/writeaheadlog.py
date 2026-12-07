import io
import logging
import os
import pickle
import time
from collections.abc import Generator
from pathlib import Path
from typing import Any

log = logging.getLogger('uvicorn.app')




class WALEntry:
    idx:       int
    timestamp: int
    data:      Any

    def __init__(self, idx: int, timestamp: int, data: Any):
        self.idx       = idx
        self.timestamp = timestamp
        self.data      = data




class WriteAheadLog:
    _curr_idx: int
    _file:     io.BufferedRandom

    def __init__(self, file: io.BufferedRandom, curr_idx: int = 0):
        self._file = file
        self._curr_idx = curr_idx

    def __del__(self) -> None:
        self._file.close()

    def _handle_truncated_entry(self, pos: int) -> None:
        log.info('truncating write-ahead log at last valid entry...')
        self._file.truncate(pos)

    def append(self, data: Any) -> None:
        entry = WALEntry(self._curr_idx, time.time_ns(), data)
        entry_bytes = pickle.dumps(entry)
        entry_len   = len(entry_bytes).to_bytes(4)

        self._file.write(entry_len)
        self._file.write(entry_bytes)
        self._file.flush()
        os.fsync(self._file)

        self._curr_idx += 1

    def replay(self) -> Generator[WALEntry, None, None]:
        log.info('replaying write-ahead log...')

        self._file.seek(0)
        curr_pos = 0

        while self._file.peek(1):
            try:
                len_prefix = self._file.read(4)

                if len(len_prefix) < 4:
                    log.error('truncated entry detected')
                    self._handle_truncated_entry(pos=curr_pos)

                    break

                entry_len   = int.from_bytes(len_prefix)
                entry_bytes = self._file.read(entry_len)

                if len(entry_bytes) < entry_len:
                    log.error('truncated entry detected')
                    self._handle_truncated_entry(pos=curr_pos)

                    break

                entry: WALEntry = pickle.loads(entry_bytes)

                self._curr_idx = entry.idx
                curr_pos = self._file.tell()

                yield entry
            except pickle.UnpicklingError as e:
                log.error(e)
                self._handle_truncated_entry(pos=curr_pos)

                break

        log.info('write-ahead log replay complete')

    @classmethod
    def build(cls, path: Path) -> 'WriteAheadLog':
        file = open(path, 'a+b')  # ruff: ignore[SIM115]

        return cls(file)
