"""Jinja2 rendering for prompt templates (src/dellma/prompts) and short templates in configs."""

from functools import cache
from typing import Any

import yaml
from jinja2 import Environment, PackageLoader, StrictUndefined, Template


def _to_yaml(value: Any) -> str:
    return yaml.dump(value, default_flow_style=False)


_ENVIRONMENT = Environment(
    loader=PackageLoader("dellma", "prompts"),
    undefined=StrictUndefined,
    trim_blocks=True,
    lstrip_blocks=True,
    autoescape=False,
)
_ENVIRONMENT.filters["yaml"] = _to_yaml


def render(template_name: str, **variables: Any) -> str:
    return _ENVIRONMENT.get_template(template_name).render(**variables)


def render_string(source: str, **variables: Any) -> str:
    return _compile(source).render(**variables)


@cache
def _compile(source: str) -> Template:
    return _ENVIRONMENT.from_string(source)
