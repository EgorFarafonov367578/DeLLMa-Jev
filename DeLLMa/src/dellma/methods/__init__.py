"""Decision methods: the DeLLMa agent and the baselines it is compared with."""

from typing import Annotated, Any

from pydantic import Field

from dellma.jev import JevFactory
from dellma.methods.base import SINGLE_VARIANT, Decision, Method
from dellma.methods.chain_of_thought import ChainOfThought, ChainOfThoughtConfig
from dellma.methods.dellma import DeLLMa, DeLLMaConfig
from dellma.methods.direct import DirectConfig, DirectPrompting
from dellma.methods.jev_zero_shot import JevZeroShot, JevZeroShotConfig

type AnyMethodConfig = DirectConfig | ChainOfThoughtConfig | DeLLMaConfig | JevZeroShotConfig
MethodConfig = Annotated[AnyMethodConfig, Field(discriminator="kind")]


def build_method(config: AnyMethodConfig, jevs: JevFactory | None = None) -> Method[Any, Any]:
    """`jevs` is only needed to elicit with a method that asks Jev, not to decide."""
    match config:
        case DirectConfig():
            return DirectPrompting(config)
        case ChainOfThoughtConfig():
            return ChainOfThought(config)
        case DeLLMaConfig():
            return DeLLMa(config, jevs)
        case JevZeroShotConfig():
            return JevZeroShot(config, jevs)


__all__ = ["SINGLE_VARIANT", "Decision", "Method", "MethodConfig", "build_method"]
