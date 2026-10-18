"""Ground-truth utility of each action, observed after the decision (paper §4)."""

from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Literal, Protocol

from pydantic import BaseModel, ConfigDict

from dellma.datasets import (
    CropStatistics,
    leading_number,
    price_on,
    read_crop_statistics,
    read_stock_prices,
)
from dellma.problem import Product
from dellma.workspace import Workspace


class NextSeasonRevenueConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["next_season_revenue"] = "next_season_revenue"
    statistics: Path


class HoldingReturnConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["holding_return"] = "holding_return"
    prices_dir: Path
    buy_date: str
    sell_date: str


GroundTruthConfig = NextSeasonRevenueConfig | HoldingReturnConfig


class GroundTruth(Protocol):
    def utilities(self, products: Sequence[Product]) -> list[float]: ...


class NextSeasonRevenue:
    """Agriculture: price x yield per acre in the season after the report."""

    def __init__(self, statistics: Mapping[str, CropStatistics]):
        self._statistics = statistics

    def utilities(self, products: Sequence[Product]) -> list[float]:
        return [self._revenue(self._statistics[product.id]) for product in products]

    @staticmethod
    def _revenue(statistics: CropStatistics) -> float:
        return leading_number(statistics.yield_per_acre) * leading_number(statistics.price_per_unit)


class HoldingReturn:
    """Stocks: relative return of buying at the open of `buy_date` and selling at the close of
    `sell_date`."""

    def __init__(self, config: HoldingReturnConfig, prices_dir: Path):
        self._config = config
        self._prices_dir = prices_dir

    def utilities(self, products: Sequence[Product]) -> list[float]:
        return [self._return(product) for product in products]

    def _return(self, product: Product) -> float:
        prices = read_stock_prices(self._prices_dir, product.id)
        bought = price_on(prices, self._config.buy_date, "Open")
        sold = price_on(prices, self._config.sell_date, "Close")
        return sold / bought - 1


def build_ground_truth(config: GroundTruthConfig, workspace: Workspace) -> GroundTruth:
    match config:
        case NextSeasonRevenueConfig():
            return NextSeasonRevenue(read_crop_statistics(workspace.resolve(config.statistics)))
        case HoldingReturnConfig():
            return HoldingReturn(config, workspace.resolve(config.prices_dir))
