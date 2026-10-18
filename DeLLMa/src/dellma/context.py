"""Context C: what the decision maker knows at decision time, rendered into the prompt."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol

import pandas as pd
from pydantic import BaseModel, ConfigDict

from dellma.datasets import CropStatistics, price_on, read_crop_statistics, read_stock_prices
from dellma.problem import Product
from dellma.templating import render
from dellma.workspace import Workspace


class UsdaReportConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["usda_report"] = "usda_report"
    report: Path
    statistics: Path


class PriceHistoryConfig(BaseModel):
    model_config = ConfigDict(extra="forbid")

    kind: Literal["price_history"] = "price_history"
    prices_dir: Path
    buy_date: str
    sell_date: str
    history_months: int = 24


ContextConfig = UsdaReportConfig | PriceHistoryConfig


class ReportSummary(BaseModel):
    """The LLM's digest of a market report, produced once per LLM by `dellma forecast`."""

    summary: str
    products: dict[str, str]
    factors: list[str]


class ContextSource(Protocol):
    def render(self, products: Sequence[Product]) -> str: ...


class UsdaReportContext:
    """Agriculture: the LLM's summary of a USDA report plus this season's price and yield."""

    def __init__(self, summary: ReportSummary, statistics: Mapping[str, CropStatistics]):
        self._summary = summary
        self._statistics = statistics

    def render(self, products: Sequence[Product]) -> str:
        return render(
            "usda_report_context.j2",
            products=products,
            summary=self._summary,
            statistics=self._statistics,
        )


@dataclass(frozen=True)
class _StockHistory:
    id: str
    name: str
    current_price: float
    monthly_prices: list[tuple[str, float]]


class PriceHistoryContext:
    """Stocks: today's price and the monthly average closing prices of the last months."""

    def __init__(self, config: PriceHistoryConfig, prices_dir: Path, budget: int, unit: str):
        self._config = config
        self._prices_dir = prices_dir
        self._budget = budget
        self._unit = unit

    def render(self, products: Sequence[Product]) -> str:
        return render(
            "price_history_context.j2",
            products=products,
            stocks=[self._history(product) for product in products],
            config=self._config,
            budget=self._budget,
            unit=self._unit,
        )

    def _history(self, product: Product) -> _StockHistory:
        prices = read_stock_prices(self._prices_dir, product.id)
        monthly = prices.groupby(pd.PeriodIndex(prices["Date"], freq="M"))["Close"].mean()
        months = monthly.index[-self._config.history_months - 1 : -1]
        return _StockHistory(
            id=product.id,
            name=product.name,
            current_price=price_on(prices, self._config.buy_date, "Open"),
            monthly_prices=[(str(month), monthly[month]) for month in months],
        )


def build_context_source(
    config: ContextConfig,
    workspace: Workspace,
    *,
    budget: int,
    unit: str,
    summary: ReportSummary | None,
) -> ContextSource:
    match config:
        case UsdaReportConfig():
            if summary is None:
                raise ValueError("The USDA report context needs the LLM's report summary")
            statistics = read_crop_statistics(workspace.resolve(config.statistics))
            return UsdaReportContext(summary, statistics)
        case PriceHistoryConfig():
            return PriceHistoryContext(config, workspace.resolve(config.prices_dir), budget, unit)
