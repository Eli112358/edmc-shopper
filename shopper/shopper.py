from logging import Logger, getLogger
from os import getenv
from pathlib import Path
from platform import system
from typing import Callable

from semantic_version import Version

from .colonization import Colonization
from .config import Config
from .preferences import Preferences
from .ui import UI
from .workers import MainWorker

JsonData = dict[str, object]
DATA_DIRS: dict[str, Callable[[], str]] = {
    'Darwin': lambda: "~/Library/Application Support",
    'Linux': lambda: getenv("XDG_DATA_HOME", "~/.local/share"),
    'Windows': lambda: getenv("LOCALAPPDATA", "")
}


class Shopper:
    commander: str = ""
    data_dir: Path
    plugin_dir: Path

    def __init__(self, plugin_name: str, version: Version):
        self.plugin_name: str = plugin_name
        self.version: Version = version
        self.logger: Logger = getLogger(f"{Config.app_name()}.{self.plugin_name}")
        self.preferences = Preferences(self)
        self.ui: UI = UI(self)
        system_type = system()
        if system_type not in DATA_DIRS.keys():
            fallback_system_type = "Windows"
            self.logger.warning(f"System {system_type} not supported. Falling back to {fallback_system_type}")
            system_type = fallback_system_type
        self.data_dir = Path(DATA_DIRS[system_type]()).expanduser() / "EDMarketConnector" / self.plugin_name
        self.colonization: Colonization = Colonization(self)
        self.worker = MainWorker(self)

    def start(self, plugin_dir: str):
        self.logger.debug(f"Starting plugin {self.plugin_name} from {plugin_dir}")
        self.plugin_dir = Path(plugin_dir)
        return self.plugin_name.title()

    def stop(self):
        self.logger.debug(f"Stopping plugin {self.plugin_name}")
        self.worker.stop()
        self.worker.join()
        self.logger.debug(f"Stopped plugin {self.plugin_name}")

    def journal_entry(self, cmdr: str, is_beta: bool, start_system: str, station: str, entry: JsonData, state: JsonData):
        if cmdr != self.commander:
            self.commander = cmdr
            self.worker.start()

    def capi_fleet_carrier(self, data: JsonData):
        pass
