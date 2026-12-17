from threading import Thread, Event
from typing import TYPE_CHECKING

from .config import Config
from .flight_plan import FlightPlan
from .util import Worker

if TYPE_CHECKING:
    from .shopper import Shopper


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
