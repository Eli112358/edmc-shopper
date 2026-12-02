from threading import Thread, Event
from typing import TYPE_CHECKING, Callable

from .config import Config
from .flight_plan import FlightPlan
from .module import Module

if TYPE_CHECKING:
    from .shopper import Shopper


class Worker(Module):
    _stop_event: Event
    _worker_name: str

    def __init__(self, shopper: Shopper):
        super().__init__(shopper)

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


class MainWorker(Worker, Thread):
    _shopping_list_worker: ShoppingListWorker
    _stop_event: Event = Event()
    _worker_name: str = "main"

    def __init__(self, shopper: Shopper):
        Thread.__init__(self)
        Worker.__init__(self, shopper)
        self._shopping_list_worker = ShoppingListWorker(shopper)

    @property
    def shopping_list(self) -> dict[str, int]:
        return self._shopping_list_worker.shopping_list

    def run(self):
        self._run_steps([
            self._shopping_list_worker.compile_shopping_list,
        ])

    def stop(self):
        self.logger.debug("Signaling main worker thread to stop...")
        self._stop_event.set()


class ShoppingListWorker(Worker):
    shopping_list: dict[str, int] = {}
    _worker_name: str = "shopping list"

    def _get_colony_data(self):
        self.logger.debug("Getting colony data...")
        if not Config.MODES.COLONIZATION.ENABLED.get():
            return None
        return NotImplemented

    def _get_community_goals_data(self):
        self.logger.debug("Getting community goals data...")
        if not Config.MODES.COMMUNITY_GOALS.ENABLED.get():
            return None
        return NotImplemented

    def _get_missions_data(self):
        self.logger.debug("Getting missions data...")
        if not Config.MODES.MISSIONS.ENABLED.get():
            return None
        return NotImplemented

    def _is_shopping_list_not_empty(self):
        self.logger.debug(f"{self.shopping_list=}")
        return len(self.shopping_list.keys()) > 0

    def compile_shopping_list(self):
        self.logger.debug("Compiling shopping list...")
        self.shopping_list = {}
        self._run_steps([
            self._get_missions_data,
            self._get_community_goals_data,
            self._get_colony_data,
        ], [
            self._is_shopping_list_not_empty,
        ])
