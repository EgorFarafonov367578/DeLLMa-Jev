"""Decision methods: the DeLLMa agent and the baselines it is compared with."""

from typing import Annotated, Any

from pydantic import Field

from dellma.methods.base import SINGLE_VARIANT, Decision, Method
from dellma.methods.chain_of_thought import ChainOfThought, ChainOfThoughtConfig
from dellma.methods.dellma import DeLLMa, DeLLMaConfig
from dellma.methods.direct import DirectConfig, DirectPrompting

MethodConfig = Annotated[
    DirectConfig | ChainOfThoughtConfig | DeLLMaConfig, Field(discriminator="kind")
]


def build_method(config: DirectConfig | ChainOfThoughtConfig | DeLLMaConfig) -> Method[Any, Any]:
    match config:
        case DirectConfig():
            return DirectPrompting(config)
        case ChainOfThoughtConfig():
            return ChainOfThought(config)
        case DeLLMaConfig():
            return DeLLMa(config)


__all__ = ["SINGLE_VARIANT", "Decision", "Method", "MethodConfig", "build_method"]
