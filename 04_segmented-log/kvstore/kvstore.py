from pathlib import Path
from typing import Generic, TypeVar

from segmentedwal import SegmentedWAL

SEGMENTS_DIR = Path('segments')

K = TypeVar('K')
V = TypeVar('V')




class KVStore(Generic[K, V]):
    _kv:   dict[K, V]
    _swal: SegmentedWAL

    def __init__(self, kv: dict[K, V], sl: SegmentedWAL):
        self._kv = kv
        self._swal = sl

    def get(self, key: K) -> V | None:
        return self._kv.get(key)

    def put(self, key: K, value: V) -> None:
        self._swal.append({'key': key, 'value': value})
        self._kv[key] = value

    @classmethod
    def build(cls) -> 'KVStore[K, V]':
        swal = SegmentedWAL(SEGMENTS_DIR)
        kv: dict[K, V] = {
            entry.data['key']: entry.data['value'] for entry in swal.replay()
        }

        return KVStore(kv, swal)
