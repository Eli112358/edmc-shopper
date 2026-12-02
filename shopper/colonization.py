from pathlib import Path
from typing import Any

from .cached_json_data import CachedJsonData
from .workers import Worker

COLONIZATION_FILENAME = "colonization.json"


class Colonization(CachedJsonData, Worker):

    def _encode(self) -> object:
        return NotImplemented

    def _decode(self, data: Any):
        return NotImplemented

    def _get_file(self) -> Path:
        return self.shopper.data_dir / COLONIZATION_FILENAME

    @property
    def _commander_name(self) -> str:
        if self.shopper.commander is "":
            raise ValueError("commander_name cannot be empty")
        return self.shopper.commander

    def _get_data(self, endpoint: str):
        return NotImplemented

    def _get_active_build(self):
        return NotImplemented

    def _update_data(self):
        return NotImplemented

    def _check_completed(self):
        return NotImplemented

    def _gather_commodities_needed(self):
        return NotImplemented

    def get_commodities_needed(self) -> dict[str, int]:
        self._run_steps([
            self.load,
            self._check_completed,
            self._update_data,
            self._gather_commodities_needed,
        ])
        return self._commodities_needed
