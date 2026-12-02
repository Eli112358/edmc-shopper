from dataclasses import dataclass, asdict
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import quote

from requests import get, Response

from .cached_json_data import CachedJsonData
from .config import Config
from .data_network import RavenColonial
from .workers import Worker

COLONIZATION_FILENAME = "colonization.json"


# noinspection SpellCheckingInspection
@dataclass
class Construction:
    timestamp: str
    eTag: str
    buildId: str
    sumNeed: int
    maxNeed: int
    complete: bool
    commodities: dict[str, int]
    ready: list
    linkedFC: list
    buildType: str
    buildName: str
    marketId: int
    systemAddress: int
    systemName: str
    starPos: list[float]
    bodyNum: int
    bodyName: str
    factionName: str | None
    architectName: str
    discordLink: str | None
    timeDue: str | None
    timeCompleted: str | None
    timestarted: str | None
    isPrimaryPort: bool
    commanders: dict[str, list]
    notes: str
    bodyType: object | None
    bodyFeatures: object | None
    systemFeatures: object | None
    reserveLevel: object | None


class Colonization(CachedJsonData, Worker):
    _commodities_needed: dict[str, int] = {}
    _pretty_print: bool = True
    _worker_name: str = "colonization"
    constructions: list[Construction] = []

    def _encode(self) -> object:
        return [asdict(construction) for construction in self.constructions]

    def _decode(self, data: Any):
        self.constructions = [Construction(**entry) for entry in data]

    def _get_file(self) -> Path:
        return self.shopper.data_dir / COLONIZATION_FILENAME

    @property
    def _commander_name(self) -> str:
        if self.shopper.commander is "":
            raise ValueError("commander_name cannot be empty")
        return self.shopper.commander

    @staticmethod
    def _get_data(endpoint: str) -> Response:
        response = get(f"https://{RavenColonial.SERVER_NAME}{endpoint}")
        if response.status_code != 200:
            raise ValueError(f"Got status code: {response.status_code}; {response.text=}")
        return response

    def _get_active_build(self):
        self._decode(self._get_data(RavenColonial.ACTIVE.format(commander=quote(self._commander_name))).json())
        self.save()

    def _update_data(self):
        if len(self.constructions) == 0:
            self._get_active_build()
            return
        for construction in self.constructions:
            if self.stopped:
                self._stopping()
                break
            data = self._get_data(RavenColonial.LAST.format(projectId=construction.buildId)).text.strip('"')
            cached_timestamp: datetime = datetime.fromisoformat(construction.timestamp)
            fetched_timestamp: datetime = datetime.fromisoformat(data)
            out_dated = fetched_timestamp > cached_timestamp
            if out_dated:
                self._get_active_build()
                break

    def _check_completed(self):
        for construction in self.constructions:
            if self.stopped:
                self._stopping()
                break
            data = self._get_data(RavenColonial.PROJECT.format(projectId=construction.buildId))
            fetched_construction = Construction(**data.json())
            if fetched_construction.complete:
                Config.MODES.COLONIZATION.CONSTRUCTION_STATES.pop(fetched_construction.buildId, None)

    def _gather_commodities_needed(self):
        self._commodities_needed = {}
        for construction in self.constructions:
            if self.stopped:
                self._stopping()
                break
            if Config.MODES.COLONIZATION.get_construction_state(construction.buildId, construction.buildName).get():
                for commodity, quantity in construction.commodities.items():
                    if commodity not in self._commodities_needed:
                        self._commodities_needed[commodity] = 0
                    self._commodities_needed[commodity] += quantity

    def get_commodities_needed(self) -> dict[str, int]:
        self._run_steps([
            self.load,
            self._check_completed,
            self._update_data,
            self._gather_commodities_needed,
        ])
        return self._commodities_needed
