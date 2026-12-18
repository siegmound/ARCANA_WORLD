"""Bounded cache of already independently SHA-verified immutable blocks."""
from collections import OrderedDict
from restart_writer import RestartWriter

class CachedRestartWriter(RestartWriter):
    def __init__(self,root,readonly=True,cache_bytes=6_000_000_000):
        if not readonly:
            raise ValueError("verification cache is read-only")
        super().__init__(root,readonly=True)
        self.cache=OrderedDict()
        self.cached_bytes=0
        self.cache_bytes=cache_bytes
        self.hits=0
        self.misses=0
        original=self.archive.read_block
        def read_block(key,seen=None):
            if seen is not None and key in seen:
                raise ValueError("delta cycle")
            if key in self.cache:
                self.hits+=1
                raw=self.cache.pop(key)
                self.cache[key]=raw
                return raw
            self.misses+=1
            raw=original(key,seen)
            if len(raw)<=self.cache_bytes:
                while self.cached_bytes+len(raw)>self.cache_bytes and self.cache:
                    _,removed=self.cache.popitem(last=False)
                    self.cached_bytes-=len(removed)
                self.cache[key]=raw
                self.cached_bytes+=len(raw)
            return raw
        self.archive.read_block=read_block

    def close(self):
        self.cache.clear()
        super().close()

from copy import deepcopy
from arcana_worldsim.r6.store import HistoryStore

class CachedHistoryStore(HistoryStore):
    """Reuse typed records only within one immutable committed read view."""
    def __init__(self,root):
        self._states_cache=None
        self._provenance_cache={}
        super().__init__(root)
        self._verified_view_id=self._load_committed_view().view_id

    def _check_view(self):
        if self._active_read_view().view_id!=self._verified_view_id:
            raise ValueError("history changed during independent verification")

    def states(self):
        self._check_view()
        if self._states_cache is None:
            self._states_cache=super().states()
        return self._states_cache

    def read_provenance(self,record_id):
        self._check_view()
        key=str(record_id)
        if key not in self._provenance_cache:
            self._provenance_cache[key]=super().read_provenance(key)
        return deepcopy(self._provenance_cache[key])

    def append_transaction(self,*args,**kwargs):
        raise RuntimeError("immutable verification history")
