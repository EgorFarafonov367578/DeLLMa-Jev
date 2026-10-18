"""Readers for the raw data shipped in data/: USDA crop statistics and daily stock prices."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd


@dataclass(frozen=True)
class CropStatistics:
    yield_per_acre: str
    price_per_unit: str


def read_crop_statistics(path: Path) -> dict[str, CropStatistics]:
    table = pd.read_csv(path)
    return {
        row["Commodity"]: CropStatistics(row["Yield"], row["Price per Unit"])
        for _, row in table.iterrows()
    }


def read_stock_prices(prices_dir: Path, symbol: str) -> pd.DataFrame:
    return pd.read_csv(prices_dir / f"{symbol.upper()}.csv")


def price_on(prices: pd.DataFrame, date: str, column: str) -> float:
    return float(prices.loc[prices["Date"] == date, column].iloc[0])


def leading_number(text: str) -> float:
    """`'19,000 LB / ACRE'` -> 19000.0"""
    return float(text.split()[0].replace(",", ""))
