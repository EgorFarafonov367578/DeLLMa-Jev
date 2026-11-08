"""Context C: what the decision maker knows at decision time, rendered into the prompt."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Literal, Protocol

import pandas as pd
from pydantic import BaseModel, ConfigDict

from dellma.datasets import CropStatistics, price_on, read_crop_statistics, read_stock_prices
from dellma.problem import Product
from dellma.templating import render, render_string
from dellma.workspace import Workspace


class ReportWording(BaseModel):
    """Domain-specific phrases of the report prompts. The defaults are the authors' agriculture
    texts; `product_focus` and `statistics` are Jinja templates rendered with `product` (and the
    product's `statistics` row)."""

    model_config = ConfigDict(extra="forbid")

    source: str = "an agriculture report published by the USDA"
    scope: str = "the fruit and nut market in the United States"
    summary_focus: str = (
        "price, yield, production, and other information relevant to a farmer making decisions"
        " about what to plant. You should also include key factors, such as weather, supply"
        " chain, and demand, that affect the market."
    )
    product_focus: str = "{{ product.id }} prices and production"
    statistics: str = (
        "California Price and Yield Statistics: the average {{ product.id }} yield is"
        " {{ statistics.yield_per_acre }} and the average price per unit is"
        " {{ statistics.price_per_unit }}."
    )


class UsdaReportConfig(BaseModel):
    """A market report summarized by the LLM, plus this season's statistics per product."""

    model_config = ConfigDict(extra="forbid")

    kind: Literal["usda_report"] = "usda_report"
    report: Path
    statistics: Path
    wording: ReportWording = ReportWording()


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
    """The LLM's summary of a market report plus this season's statistics per product."""

    def __init__(
        self,
        summary: ReportSummary,
        statistics: Mapping[str, CropStatistics],
        wording: ReportWording,
    ):
        self._summary = summary
        self._statistics = statistics
        self._wording = wording

    def render(self, products: Sequence[Product]) -> str:
        return render(
            "usda_report_context.j2",
            products=products,
            summary=self._summary,
            wording=self._wording,
            statistics={product.id: self._statistics_line(product) for product in products},
        )

    def _statistics_line(self, product: Product) -> str:
        return render_string(
            self._wording.statistics, product=product, statistics=self._statistics[product.id]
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
        self._histories: dict[str, _StockHistory] = {}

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
        """Read once per stock: the context is rendered for every minibatch, and each
        `pd.read_csv` keeps about 0.4 MB that is never given back (pandas 2.2)."""
        if product.id not in self._histories:
            self._histories[product.id] = self._read_history(product)
        return self._histories[product.id]

    def _read_history(self, product: Product) -> _StockHistory:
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
            return UsdaReportContext(summary, statistics, config.wording)
        case PriceHistoryConfig():
            return PriceHistoryContext(config, workspace.resolve(config.prices_dir), budget, unit)
