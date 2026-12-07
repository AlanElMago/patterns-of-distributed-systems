from pathlib import Path
from typing import Generic, TypeVar

from writeaheadlog import WriteAheadLog

WAL_FILEPATH = Path('logs') / 'wal.log'

K = TypeVar('K')
V = TypeVar('V')




class KVStore(Generic[K, V]):
    _kv:  dict[K, V]
    _wal: WriteAheadLog

    def __init__(self, kv: dict[K, V], wal: WriteAheadLog):
        self._kv  = kv
        self._wal = wal

    def get(self, key: K) -> V | None:
        return self._kv.get(key)

    def put(self, key: K, value: V) -> None:
        self._wal.append({'key': key, 'value': value})
        self._kv[key] = value

    @classmethod
    def build(cls) -> 'KVStore[K, V]':
        wal = WriteAheadLog.build(WAL_FILEPATH)
        kv: dict[K, V] = {
            entry.data['key']: entry.data['value'] for entry in wal.replay()
        }

        kvstore = KVStore(kv, wal)

        return kvstore
