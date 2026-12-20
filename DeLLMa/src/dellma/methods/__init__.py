"""Decision methods: the DeLLMa agent and the baselines it is compared with."""

from typing import Annotated, Any

from pydantic import Field

from dellma.jev import Jev
from dellma.methods.base import SINGLE_VARIANT, Decision, Method
from dellma.methods.chain_of_thought import ChainOfThought, ChainOfThoughtConfig
from dellma.methods.cot_jev import CotJev, CotJevConfig
from dellma.methods.dellma import DeLLMa, DeLLMaConfig
from dellma.methods.direct import DirectConfig, DirectPrompting
from dellma.methods.fixed_utility import FixedUtility, FixedUtilityConfig
from dellma.methods.jev_zero_shot import JevZeroShot, JevZeroShotConfig

type AnyMethodConfig = (
    DirectConfig
    | ChainOfThoughtConfig
    | DeLLMaConfig
    | FixedUtilityConfig
    | JevZeroShotConfig
    | CotJevConfig
)
MethodConfig = Annotated[AnyMethodConfig, Field(discriminator="kind")]


def uses_jev(config: AnyMethodConfig) -> bool:
    return (
        isinstance(config, DeLLMaConfig | FixedUtilityConfig | JevZeroShotConfig | CotJevConfig)
        and config.uses_jev
    )


def build_method(config: AnyMethodConfig, jev: Jev | None = None) -> Method[Any, Any]:
    """`jev` is only needed to elicit with a method that asks Jev, not to decide."""
    match config:
        case DirectConfig():
            return DirectPrompting(config)
        case ChainOfThoughtConfig():
            return ChainOfThought(config)
        case DeLLMaConfig():
            return DeLLMa(config, jev)
        case FixedUtilityConfig():
            return FixedUtility(config)
        case JevZeroShotConfig():
            return JevZeroShot(config, jev)
        case CotJevConfig():
            return CotJev(config, jev)


__all__ = ["SINGLE_VARIANT", "Decision", "Method", "MethodConfig", "build_method", "uses_jev"]
