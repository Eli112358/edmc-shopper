from json import load, dump
from logging import Logger
from pathlib import Path
from threading import Event
from typing import TYPE_CHECKING, Any, Callable

if TYPE_CHECKING:
    from .shopper import Shopper


class Module:
    logger: Logger
    shopper: Shopper

    def __init__(self, shopper: Shopper):
        self.shopper = shopper

    @property
    def logger(self) -> Logger:
        return self.shopper.logger


class CachedJsonData(Module):
    _path: Path
    _loaded: bool
    _pretty_print: bool = False

    def __init__(self, shopper: Shopper):
        super().__init__(shopper)
        self._path = self._get_path()
        self._loaded: bool = False

    def _encode(self) -> object:
        return NotImplemented

    def _decode(self, data: Any):
        return NotImplemented

    def _get_path(self) -> Path:
        return NotImplemented

    def load(self):
        if not self._path.exists():
            self.save()
        self._decode(load(open(self._path)))
        # noinspection unbound-local-variable
        self._loaded = True

    def save(self):
        parent: Path = self._path.parent
        if not parent.exists():
            parent.mkdir(parents=False, exist_ok=True)
        indent = 4 if self._pretty_print else 0
        dump(self._encode(), open(self._path, "w"), indent=indent)


class Commodities(dict[str, int]):
    # noinspection method-overriding
    def update(self, other: dict[str, int], /) -> None:
        for key in other.keys():
            if key not in self.keys():
                self[key] = 0
            self[key] += other[key]


class Worker(Module):
    _stop_event: Event
    _worker_name: str

    def _run_steps(self, steps: list[Callable[[], None]], pre_checks: list[Callable[[], bool]] | None = None):
        if pre_checks is None:
            pre_checks = []
        self.logger.debug(f"Worker {self._worker_name} started...")
        for step in steps:
            if self.stopped:
                self._stopping()
                return
            for pre_check in pre_checks:
                if pre_check():
                    return
            step()
        self.logger.debug(f"Worker {self._worker_name} finished.")

    def _stopping(self):
        self.logger.debug(f"Stopping {self._worker_name} worker...")

    @property
    def stopped(self) -> bool:
        if self._worker_name == "main":
            return self._stop_event.is_set()
        return self.shopper.worker.stopped
