"""The realized state: what the state variables did after the decision (agriculture only).

Price and yield outcomes are the relative changes between the current and the next season's
statistics, the same numbers the ground-truth utility is made of. The shared factors (climate,
supply chains) are not observed in the shipped data. A change within ±`stable_band` of zero is
called stable. Putting an outcome on the value grid a forecast uses reads the value labels
(keywords such as "increase", "slight", "no significant"), so a grid with unusual labels should
be checked by hand.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

from dellma.context import UsdaReportConfig
from dellma.datasets import leading_number, read_crop_statistics
from dellma.domain import DomainConfig
from dellma.ground_truth import NextSeasonRevenueConfig
from dellma.workspace import Workspace

DEFAULT_STABLE_BAND = 0.05
"""A realized change of the price or of the yield within ± this share is called stable."""
SIGNIFICANT_CHANGE = 0.15
"""Between several values of a grid that stand for the outcome's direction, a realized change
of at least this size picks the "significant" ones, a smaller one the "slight" ones."""
NOT_OBSERVED = "not observed"

_SYNONYMS = {
    "stable": ("stable", "no significant", "no change", "same", "middle"),
    "increase": ("increase", "high", "up"),
    "decrease": ("decrease", "low", "down"),
}


class RealizedStateError(ValueError):
    pass


@dataclass(frozen=True)
class RealizedState:
    changes: dict[str, float | None]
    """Per state variable: the realized relative change, None when it is not observed."""
    source: tuple[Path, Path]
    """The statistics of the current and of the next season."""

    @classmethod
    def load(
        cls, workspace: Workspace, domain: DomainConfig, variables: Iterable[str]
    ) -> "RealizedState":
        """The realized changes of `variables` between the two seasons of a domain whose ground
        truth is the next season's revenue."""
        if not isinstance(domain.context, UsdaReportConfig) or not isinstance(
            domain.ground_truth, NextSeasonRevenueConfig
        ):
            raise RealizedStateError(
                "Realized state outcomes are implemented only for agriculture-2021"
            )
        previous = read_crop_statistics(workspace.resolve(domain.context.statistics))
        realized = read_crop_statistics(workspace.resolve(domain.ground_truth.statistics))
        changes: dict[str, float | None] = {}
        for variable in variables:
            product_id, kind = product_and_kind(variable)
            if product_id is None:
                changes[variable] = None
                continue
            old = leading_number(getattr(previous[product_id], kind))
            new = leading_number(getattr(realized[product_id], kind))
            changes[variable] = new / old - 1.0
        return cls(changes, (domain.context.statistics, domain.ground_truth.statistics))

    def label(self, variable: str, stable_band: float = DEFAULT_STABLE_BAND) -> str:
        """`'+23.0% (increase)'`, or `NOT_OBSERVED`."""
        change = self.changes[variable]
        return NOT_OBSERVED if change is None else _label(change, stable_band)

    def value(
        self, variable: str, values: Sequence[str], stable_band: float = DEFAULT_STABLE_BAND
    ) -> str | None:
        """The value of `values` that stands for the realized outcome of `variable`: None when
        the outcome is not observed, and when no value of the grid can stand for it."""
        change = self.changes[variable]
        return None if change is None else value_of_change(change, values, stable_band)


def product_and_kind(variable: str) -> tuple[str, str] | tuple[None, None]:
    """The product and the statistic a state variable is the change of, e.g. of
    'apple price change'."""
    if variable.endswith(" price change"):
        return variable[: -len(" price change")], "price_per_unit"
    if variable.endswith(" yield change"):
        return variable[: -len(" yield change")], "yield_per_acre"
    return None, None


def value_of_change(change: float, values: Sequence[str], stable_band: float) -> str | None:
    """The value whose label stands for a realized change: by its direction and, between
    several, by the size of the change (`SIGNIFICANT_CHANGE`)."""
    synonyms = _SYNONYMS[category(change, stable_band)]
    candidates = [value for value in values if any(word in value.lower() for word in synonyms)]
    if len(candidates) > 1:
        magnitude = "significant" if abs(change) >= SIGNIFICANT_CHANGE else "slight"
        by_magnitude = [value for value in candidates if magnitude in value.lower()]
        if by_magnitude:
            candidates = by_magnitude
        else:
            plain = [
                value
                for value in candidates
                if not any(word in value.lower() for word in ("slight", "significant"))
            ]
            candidates = plain or candidates
    return candidates[0] if candidates else None


def category(change: float, stable_band: float) -> str:
    if abs(change) <= stable_band:
        return "stable"
    return "increase" if change > 0 else "decrease"


def direction(value: str) -> float:
    """What a value label says about the way a change goes: +1 increase, -1 decrease, 0 stable
    or neither; a label that spans stable and one direction (`stable to slight increase`) counts
    half."""
    words = value.lower()
    for way, sign in (("increase", 1.0), ("decrease", -1.0)):
        if any(word in words for word in _SYNONYMS[way]):
            stable = any(word in words for word in _SYNONYMS["stable"])
            return sign / 2 if stable else sign
    return 0.0


def _label(change: float, stable_band: float) -> str:
    percent = f"{change:+.1%}"
    if abs(change) <= stable_band:
        return f"{percent} (stable)"
    return f"{percent} ({'increase' if change > 0 else 'decrease'})"
