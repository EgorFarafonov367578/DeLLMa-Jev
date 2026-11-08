"""The LLM client against a fake OpenAI-compatible server (an httpx mock transport)."""

import asyncio
import json

import httpx2
import openai
import pytest

from dellma.answers import DecisionAnswer, FreeformAnswer, RankingAnswer
from dellma.llm import (
    LLM,
    InvalidAnswerError,
    LLMConfig,
    Prompt,
    ProviderError,
    TranscriptMismatchError,
)
from dellma.problem import Action, Product
from dellma.transcript import Transcript

PROMPT = Prompt(system="You are an expert.", user="Rank the pairs.")
RANKING = {"decision": "State-Action Pair 2", "rank": [2, 1], "explanation": "because"}


def completion(content: str | None, *, cost: float = 0.5, finish: str = "stop", choices=True):
    message = {"role": "assistant", "content": content}
    return {
        "id": "completion",
        "object": "chat.completion",
        "created": 0,
        "model": "fake",
        "choices": [{"index": 0, "finish_reason": finish, "message": message}] if choices else None,
        "usage": {"prompt_tokens": 100, "completion_tokens": 10, "total_tokens": 110, "cost": cost},
    }


def provider_error(code: int, message: str) -> dict:
    """How routerai reports an upstream error: in the body of a 200 response."""
    return {"error": {"message": message, "code": code, "metadata": {"provider_name": "Baidu"}}}


class FakeServer:
    def __init__(self, *replies: dict):
        self.replies = list(replies)
        self.requests: list[dict] = []

    def handle(self, request: httpx2.Request) -> httpx2.Response:
        self.requests.append(json.loads(request.content))
        return httpx2.Response(200, json=self.replies.pop(0))

    def llm(self, transcript: Transcript, **config) -> LLM:
        client = openai.AsyncOpenAI(
            api_key="test",
            base_url="http://llm.test/v1",
            http_client=openai.DefaultAsyncHttpxClient(transport=httpx2.MockTransport(self.handle)),
            max_retries=0,
        )
        return LLM(LLMConfig(name="fake", model="fake/model", **config), client, transcript)


def ask(llm: LLM, answer_type=RankingAnswer, prompt: Prompt = PROMPT, call_id: str = "p/rank-0"):
    return asyncio.run(llm.ask(call_id, prompt, answer_type, temperature=0.0))


@pytest.fixture
def transcript(tmp_path) -> Transcript:
    return Transcript(tmp_path / "transcript.jsonl")


def test_structured_answer_uses_a_strict_json_schema(transcript):
    server = FakeServer(completion(json.dumps(RANKING)))
    answer = ask(server.llm(transcript, provider="Baidu"))
    assert answer == RankingAnswer.model_validate(RANKING)
    request = server.requests[0]
    assert request["response_format"]["type"] == "json_schema"
    assert request["response_format"]["json_schema"]["strict"] is True
    assert request["messages"] == [
        {"role": "system", "content": PROMPT.system},
        {"role": "user", "content": PROMPT.user},
    ]
    assert request["reasoning"] == {"enabled": False}
    assert request["provider"]["order"] == ["Baidu"]


def test_answers_with_model_chosen_keys_use_json_mode(transcript):
    server = FakeServer(completion('{"drought": "likely"}'))
    answer = ask(server.llm(transcript), answer_type=FreeformAnswer)
    assert answer.root == {"drought": "likely"}
    assert server.requests[0]["response_format"] == {"type": "json_object"}
    assert server.requests[0]["messages"][1]["content"] == PROMPT.user + "<json>"
    assert transcript.answered("p/rank-0").prompt == PROMPT.user


def test_json_object_fallback_still_validates(transcript):
    server = FakeServer(completion(json.dumps(RANKING)))
    ask(server.llm(transcript, structured_output="json_object"))
    assert server.requests[0]["response_format"] == {"type": "json_object"}


def test_decision_must_be_one_of_the_actions():
    apple = Product("apple", "apple")
    answer_type = DecisionAnswer.for_actions([Action(0, apple, "Action 1. apple: 10 acres")])
    answer = answer_type(decision=" action 1. APPLE: 10 acres", explanation="")
    assert answer.decision == "Action 1. apple: 10 acres"
    with pytest.raises(ValueError):
        answer_type(decision="Action 2. pear: 10 acres", explanation="")


def test_invalid_answers_are_asked_again_and_their_cost_counted(transcript):
    server = FakeServer(
        completion(None, choices=False, cost=0.1),
        completion('{"rank": "not a list"}', cost=0.2),
        completion('{"decision": "', finish="length", cost=0.3),
        completion(json.dumps(RANKING), cost=0.4),
    )
    with pytest.raises(InvalidAnswerError):
        ask(server.llm(transcript))
    assert transcript.answered("p/rank-0") is None
    assert transcript.usage().calls == 3
    assert transcript.usage().cost == pytest.approx(0.6)


def test_an_overloaded_provider_is_waited_out(transcript, monkeypatch):
    monkeypatch.setattr("dellma.llm.BUSY_RETRY_DELAYS_S", (0, 0))
    busy = provider_error(503, "temporarily rate-limited upstream")
    server = FakeServer(busy, busy, completion(json.dumps(RANKING)))
    assert ask(server.llm(transcript)) == RankingAnswer.model_validate(RANKING)
    assert len(server.requests) == 3
    assert transcript.answered("p/rank-0").usage.calls == 1


def test_provider_errors_are_reported_with_the_providers_message(transcript, monkeypatch):
    monkeypatch.setattr("dellma.llm.BUSY_RETRY_DELAYS_S", (0,))
    busy = provider_error(503, "temporarily rate-limited upstream")
    with pytest.raises(ProviderError, match="Baidu: temporarily rate-limited upstream"):
        ask(FakeServer(busy, busy).llm(transcript))
    refused = FakeServer(provider_error(400, "messages must contain the word json"))
    with pytest.raises(ProviderError, match="must contain the word json"):
        ask(refused.llm(transcript))
    assert len(refused.requests) == 1


def test_a_valid_retry_is_logged_with_the_cost_of_all_attempts(transcript):
    server = FakeServer(completion("{}", cost=0.2), completion(json.dumps(RANKING), cost=0.4))
    ask(server.llm(transcript))
    entry = transcript.answered("p/rank-0")
    assert entry.usage.calls == 2
    assert entry.usage.cost == pytest.approx(0.6)


def test_logged_answers_are_replayed_without_asking(tmp_path):
    path = tmp_path / "transcript.jsonl"
    ask(FakeServer(completion(json.dumps(RANKING))).llm(Transcript(path)))
    silent = FakeServer()
    assert ask(silent.llm(Transcript(path))) == RankingAnswer.model_validate(RANKING)
    assert silent.requests == []


def test_replaying_a_changed_prompt_fails(tmp_path):
    path = tmp_path / "transcript.jsonl"
    ask(FakeServer(completion(json.dumps(RANKING))).llm(Transcript(path)))
    changed = Prompt(system=PROMPT.system, user="Another prompt")
    with pytest.raises(TranscriptMismatchError):
        ask(FakeServer().llm(Transcript(path)), prompt=changed)


def test_a_truncated_transcript_line_is_ignored(tmp_path):
    path = tmp_path / "transcript.jsonl"
    ask(FakeServer(completion(json.dumps(RANKING))).llm(Transcript(path)))
    with path.open("a") as file:
        file.write('{"call_id": "p/rank-1", "mod')
    assert Transcript(path).answered("p/rank-0") is not None
