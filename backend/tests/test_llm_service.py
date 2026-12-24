import httpx
import pytest

from app.core.config import settings
from app.schemas.answer import AnswerSource
from app.services import llm_service


def make_source(number: int, characters: int = 100) -> AnswerSource:
    return AnswerSource(
        document_id=1,
        page_number=number,
        chunk_index=number,
        source_filename="article.pdf",
        document_chunk_id=number,
        score=1.0,
        text="x" * characters,
    )


@pytest.fixture
def groq(monkeypatch):
    monkeypatch.setattr(settings, "llm_provider", "groq")
    monkeypatch.setattr(settings, "groq_api_key", "test-key")


def use_replies(monkeypatch, replies):
    requests = []

    def handler(request):
        requests.append(request)
        return replies[len(requests) - 1]

    real_client = httpx.Client
    monkeypatch.setattr(
        llm_service.httpx,
        "Client",
        lambda **_kwargs: real_client(transport=httpx.MockTransport(handler)),
    )
    return requests


def answer_reply(text):
    return httpx.Response(200, json={"choices": [{"message": {"content": text}}]})


def test_groq_is_called_when_selected(groq, monkeypatch):
    requests = use_replies(monkeypatch, [answer_reply(" HNSW ")])

    assert llm_service.generate_answer("Which index?", [make_source(1)]) == "HNSW"
    assert str(requests[0].url) == settings.groq_api_url


def test_rate_limit_waits_then_retries(groq, monkeypatch):
    waits = []
    monkeypatch.setattr(llm_service.time, "sleep", waits.append)
    use_replies(
        monkeypatch,
        [httpx.Response(429, headers={"retry-after": "7"}), answer_reply("ok")],
    )

    assert llm_service.generate_answer("Question?", [make_source(1)]) == "ok"
    assert waits == [7.0]


def test_daily_limit_fails_without_waiting(groq, monkeypatch):
    monkeypatch.setattr(llm_service.time, "sleep", lambda _s: pytest.fail("waited"))
    use_replies(monkeypatch, [httpx.Response(429, headers={"retry-after": "3000"})])

    with pytest.raises(httpx.HTTPStatusError):
        llm_service.generate_answer("Question?", [make_source(1)])


def test_sources_are_limited_for_groq_only(groq, monkeypatch):
    sources = [make_source(number, 4000) for number in range(10)]

    assert len(llm_service.fit_sources_to_provider(sources)) == 4

    monkeypatch.setattr(settings, "llm_provider", "mistral")
    assert len(llm_service.fit_sources_to_provider(sources)) == 10
