"""Every prompt DeLLMa sends. The texts reproduce the authors' prompts verbatim.

A decision prompt is the user's problem P = (G, A, C) — context, goal, actions — followed by a
method-specific request.
"""

from collections.abc import Mapping, Sequence
from typing import Any

from dellma.beliefs import StateBeliefs
from dellma.context import ContextSource, UsdaReportConfig
from dellma.domain import Domain
from dellma.llm import Prompt
from dellma.problem import DecisionProblem
from dellma.sampling import StateActionSample
from dellma.templating import render, render_string

SECTION_BREAK = "\n\n"


class PromptBuilder:
    def __init__(self, domain: Domain, context: ContextSource, beliefs: StateBeliefs | None = None):
        self._domain = domain
        self._context = context
        self._beliefs = beliefs

    def direct_decision(self, problem: DecisionProblem) -> Prompt:
        """Zero-shot and self-consistency; the empty section is where DeLLMa puts the state."""
        return self._prompt(*self._problem_sections(problem), "", self._direct_question(problem))

    def ranking(self, problem: DecisionProblem, samples: Sequence[StateActionSample]) -> Prompt:
        """DeLLMa: rank a minibatch of state-action pairs."""
        return self._prompt(
            *self._problem_sections(problem),
            self._state_overview(problem),
            render(
                "ranking_request.j2",
                samples=samples,
                actions=problem.actions,
                **self._answer_guidance(),
            ),
        )

    def problem_statement(self, problem: DecisionProblem) -> str:
        """Context, goal and actions: what Jev sees when it scores state-action pairs."""
        return SECTION_BREAK.join(self._problem_sections(problem))

    def jev_decision_question(self) -> str:
        return render("jev_decision.j2")

    def jev_pair_utility(self, problem: DecisionProblem, sample: StateActionSample) -> str:
        return render("jev_pair_utility.j2", sample=sample, action=problem.actions[sample.action])

    def cot_jev_factors(self, problem: DecisionProblem) -> Prompt:
        """The first CoT step, asking for the factors only: Jev, not the LLM, decides."""
        return self._chain_step(problem, render("cot_jev_factors.j2"))

    def cot_jev_likelihoods(self, problem: DecisionProblem, factors: Any) -> Prompt:
        prompt = self.cot_likelihoods(problem, factors)
        return Prompt(prompt.system, prompt.user + SECTION_BREAK + render("no_decision.j2"))

    def cot_reasoning(self, factors: Any, likelihoods: Any) -> str:
        """The first two chain-of-thought answers, worded as in the CoT decision prompt."""
        return render("cot_reasoning.j2", factors=factors, likelihoods=likelihoods)

    def cot_factors(self, problem: DecisionProblem) -> Prompt:
        return self._chain_step(problem, render("cot_factors.j2"))

    def cot_likelihoods(self, problem: DecisionProblem, factors: Any) -> Prompt:
        config = self._domain.config
        return self._chain_step(
            problem,
            render(
                "cot_likelihoods.j2",
                factors=factors,
                period=config.period,
                values_per_variable=config.values_per_state_variable,
            ),
        )

    def cot_decision(self, problem: DecisionProblem, factors: Any, likelihoods: Any) -> Prompt:
        return self._chain_step(
            problem,
            render(
                "cot_decision.j2",
                factors=factors,
                likelihoods=likelihoods,
                question=self._direct_question(problem),
            ),
        )

    def belief_elicitation(self, fixed_values: Mapping[str, Sequence[str]] | None = None) -> Prompt:
        """State forecasting: verbal beliefs over the values of every state variable. The
        values of the variables in `fixed_values` are given to the LLM instead of asked."""
        problem = self._domain.full_problem()
        request = render(
            "belief_elicitation.j2",
            variables=problem.state_variables,
            values_per_variable=self._domain.config.values_per_state_variable,
            fixed_values=fixed_values or {},
        )
        return self._prompt(self._context.render(problem.products), request)

    def _problem_sections(self, problem: DecisionProblem) -> list[str]:
        return [
            self._context.render(problem.products),
            self._domain.goal,
            render("actions.j2", actions=problem.actions),
        ]

    def _chain_step(self, problem: DecisionProblem, step: str) -> Prompt:
        preamble = self.problem_statement(problem) + SECTION_BREAK
        return self._prompt(preamble + step)

    def _direct_question(self, problem: DecisionProblem) -> str:
        return render(
            "direct_question.j2", example_action=problem.actions[0].label, **self._answer_guidance()
        )

    def _state_overview(self, problem: DecisionProblem) -> str:
        if self._beliefs is None:
            raise ValueError("DeLLMa prompts need the state forecast (run `dellma forecast`)")
        return render(
            "state_overview.j2",
            beliefs=self._beliefs.for_variables(problem.state_variables),
            decision_topic=self._domain.config.decision_topic,
        )

    def _answer_guidance(self) -> dict[str, str]:
        config = self._domain.config
        return {
            "decision_maker": config.decision_maker,
            "explanation_hint": config.explanation_hint,
        }

    def _prompt(self, *sections: str) -> Prompt:
        return _prompt(self._domain, *sections)


def report_summary_prompt(domain: Domain, report: str) -> Prompt:
    """Report context: the LLM digests the report once, before any decision."""
    context = domain.config.context
    if not isinstance(context, UsdaReportConfig):
        raise ValueError(f"Domain {domain.config.name!r} has no report to summarize")
    product_focus = {
        product.id: render_string(context.wording.product_focus, product=product)
        for product in domain.products
    }
    request = render(
        "usda_report_summary.j2",
        report=report,
        products=domain.products,
        wording=context.wording,
        product_focus=product_focus,
    )
    return _prompt(domain, request)


def _prompt(domain: Domain, *sections: str) -> Prompt:
    return Prompt(system=domain.config.system_prompt, user=SECTION_BREAK.join(sections))
