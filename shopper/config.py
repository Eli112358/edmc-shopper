from dataclasses import dataclass, fields
from pathlib import Path
from tkinter import Variable, BooleanVar, IntVar, StringVar
from typing import Any, Callable

# noinspection unresolved-references
from config import appname as edmc_app_name, config as edmc_config

# Heavily inspired by https://github.com/karolnowacki/edmc-colonisation-plugin

SupportedTypes = bool | int | str | list[str]
NOT_IMPLEMENTED_TEMPLATE: str = "Cannot handle get value of type {}"

ROOT: Path = Path("shopper")

class ConfigField:
    default: bool | int | str | list[str]
    description: str
    key: str
    var_type: str
    edmc_config_getters: dict[str, Callable[..., Any]] = {
        'bool': lambda self: edmc_config.get_bool(self.key, default=self.default),
        'int': lambda self: edmc_config.get_int(self.key, default=self.default),
        'str': lambda self: edmc_config.get_str(self.key, default=self.default),
        'list': lambda self: edmc_config.get_list(self.key, default=self.default)
    }
    tk_vars: dict[str, Callable[..., Variable]] = {
        'bool': lambda self: BooleanVar(value=self.edmc_config_getters['bool']()),
        'int': lambda self: IntVar(value=self.edmc_config_getters['int']()),
        'str': lambda self: StringVar(value=self.edmc_config_getters['str']()),
    }

    def __init__(self, path: Path, default: SupportedTypes, description: str):
        self.description = description
        self.default = default
        self.key = str(path).replace("/", ".")
        self.var_type = type(default).__name__

    def __str__(self):
        return self.key.split(".")[-1]

    @classmethod
    def save_all(cls):
        for key in cls.__dict__.keys():
            cls.__dict__[key].save()

    def get(self) -> SupportedTypes:
        if self.var_type not in self.edmc_config_getters.keys():
            raise NotImplementedError(NOT_IMPLEMENTED_TEMPLATE.format(self.var_type))
        return self.edmc_config_getters.get(self.var_type, lambda x: -1)(self)

    def save(self):
        self.set(self.tk_var().get())

    def set(self, value: SupportedTypes):
        edmc_config.set(self.key, value)

    def tk_var(self) -> Variable:
        if self.var_type not in self.tk_vars.keys():
            raise NotImplementedError(NOT_IMPLEMENTED_TEMPLATE.format(self.var_type))
        return self.tk_vars.get(self.var_type, lambda x: BooleanVar(value=False))(self)

    def tk_str_var(self) -> StringVar:
        return StringVar(value=str(self.get()))


class ConfigGroup:
    _ROOT: Path

    @classmethod
    def save_all(cls):
        for key, item in cls.__dict__.items():
            if type(item) is ConfigGroup:
                item.save_all()
            if type(item) is ConfigField:
                item.save()
            raise TypeError(f"Unknown config field '{cls._ROOT / key}' of type '{type(item)}'")


class GeneralTrade(ConfigGroup):
    _ROOT: Path = ROOT / "mode" / "general_trade"
    ENABLED: ConfigField = ConfigField(_ROOT / "enabled", True, "Weather or not to fill remaining cargo space with profitable commodities")

class Colonization(ConfigGroup):
    _ROOT: Path = ROOT / "mode" / "colonization"
    CONSTRUCTIONS: ConfigField = ConfigField(_ROOT / "constructions", [], "List of colonization construction build IDs")
    CONSTRUCTION_STATES: dict[str, ConfigField] = {}
    ENABLED: ConfigField = ConfigField(_ROOT / "enabled", True, "Shop for colony resources")

    def get_construction_state(self, build_id: str, build_name: str) -> ConfigField:
        if build_id not in self.CONSTRUCTION_STATES.keys():
            self.CONSTRUCTION_STATES[build_id] = ConfigField(self._ROOT / build_id, True, build_name)
        return self.CONSTRUCTION_STATES[build_id]


class Modes(ConfigGroup):
    _ROOT: Path = ROOT / "modes"
    COLONIZATION: Colonization = Colonization()
    GENERAL_TRADE: GeneralTrade = GeneralTrade()


class Starmap(ConfigGroup):
    _ROOT: Path = ROOT / "star_map"
    RADIUS: ConfigField = ConfigField(_ROOT / "radius", 50, "Radius to get star system coordinates from Starmap")


@dataclass
class Config:
    MODES: Modes = Modes()
    STAR_MAP: Starmap = Starmap()

    @classmethod
    def app_name(cls) -> str:
        return edmc_app_name

    @classmethod
    def save_all(cls):
        field: ConfigGroup
        for field in fields(cls):
            field.save_all()
