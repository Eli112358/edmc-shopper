from dataclasses import dataclass


@dataclass
class Inara:
    _ORIGIN = "https://inara.cz/elite"
    SERVER_NAME = "inara.cz"
    SEARCH: str = _ORIGIN + "/commodities/?formbrief=1&pi1=1&pa1%5B%5D={commodity_id}&ps1={system}&pi10=3&pi11={max_star_dist}&pi3=3&pi9={max_station_dist}&pi4={include_surface}&pi8=1&pi13=2&pi5={max_age}&pi12=0&pi7={min_supply}&pi14=0&ps3="
    STATION_MARKET: str = _ORIGIN + "/station-market/{market_id}"
    SYSTEM: str = _ORIGIN + "/starsystems/?search={system}"
    TRADE_ROUTE_SEARCH: str = _ORIGIN + "/market-traderoutes-search/?ps1={source_station}+%5B+{source_system}%5D&ps2={target_station}+%5B+{target_system}%5D&pi1={max_distance}&pi3={max_price_hours}&pi4=3&pi5=0&pi6=0&pi7=0&pi2={min_supply}&pi13={min_demand}&pi10={cargo_capacity}&pi8=0"
    TRADE_ROUTE_SEARCH_SYSTEM: str = _ORIGIN + "/market-traderoutes-search/?ps1={source_station}+%5B+{source_system}%5D&ps2={target_system}&pi1={max_distance}&pi3={max_price_hours}&pi4=3&pi5=0&pi6=0&pi7=0&pi2={min_supply}&pi13={min_demand}&pi10={cargo_capacity}&pi8=0"


@dataclass
class RavenColonial:
    SERVER_NAME: str = "ravencolonial100-awcbdvabgze4c5cq.canadacentral-01.azurewebsites.net"
    ACTIVE: str = "/api/cmdr/{commander}/active"
    PROJECT: str = "/api/project/{projectId}"
    LAST: str = "/api/project/{projectId}/last"


@dataclass
class StarMap:
    SERVER_NAME: str = "www.edsm.net"
    SYSTEMS: str = "/api-v1/sphere-systems?systemName={system_name}&showCoordinates=1&radius={radius}"
