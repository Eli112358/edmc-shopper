from logging import Logger
from typing import TYPE_CHECKING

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
