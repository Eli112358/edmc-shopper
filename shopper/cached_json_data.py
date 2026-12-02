from json import load, dump
from pathlib import Path
from typing import Any, TYPE_CHECKING

from .module import Module

if TYPE_CHECKING:
    from .shopper import Shopper


class CachedJsonData(Module):
    _file: Path
    _loaded: bool
    _pretty_print: bool = False

    def __init__(self, shopper: Shopper):
        super().__init__(shopper)
        self._file = self._get_file()
        self._loaded: bool = False

    def _encode(self) -> object:
        return NotImplemented

    def _decode(self, data: Any):
        return NotImplemented

    def _get_file(self) -> Path:
        return NotImplemented

    def load(self):
        if not self._file.exists():
            self.save()
        self._decode(load(open(self._file)))
        # noinspection unbound-local-variable
        self._loaded = True

    def save(self):
        parent: Path = self._file.parent
        if not parent.exists():
            parent.mkdir(parents=False, exist_ok=True)
        indent = 4 if self._pretty_print else 0
        dump(self._encode(), open(self._file, "w"), indent=indent)
