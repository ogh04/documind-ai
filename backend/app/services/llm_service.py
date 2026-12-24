import time

import httpx

from app.core.config import settings
from app.schemas.answer import AnswerSource
from app.services.answer_service import (
    NO_ANSWER_MESSAGE,
    build_context_from_sources,
    build_grounded_draft_answer,
)


MAX_RATE_LIMIT_RETRIES = 3
MAX_RATE_LIMIT_WAIT_SECONDS = 65.0


def build_rag_prompt(
    question: str,
    sources: list[AnswerSource],
) -> str:
    context = build_context_from_sources(sources)

    return f"""
You are DocuMind AI, a strict document question-answering assistant.

You must follow these rules:
1. Answer only using the provided document context.
2. Do not use outside knowledge.
3. Do not guess.
4. Do not invent missing details.
5. The document context may be written in a different language than the question.
6. If the answer is clearly present in another language, translate the meaning and answer the user's question.
7. Negative statements count as valid evidence. For example, if the context says that a project "does not aim to" do something, answer "No" and explain using that evidence.
8. Do not refuse only because the wording or language is different.
9. Refuse only when the information is genuinely absent from the context.
10. If the answer is genuinely absent from the context, return exactly:
{NO_ANSWER_MESSAGE}

Question:
{question}

Document context:
{context}

Answer:
""".strip()


def get_provider() -> str:
    return settings.llm_provider.lower().strip()


def is_llm_configured() -> bool:
    api_keys = {
        "mistral": settings.mistral_api_key,
        "groq": settings.groq_api_key,
    }

    return bool(api_keys.get(get_provider(), "").strip())


def fit_sources_to_provider(sources: list[AnswerSource]) -> list[AnswerSource]:
    """Keep the best sources that fit in one request. Only Groq needs a limit."""
    if get_provider() != "groq":
        return sources

    kept: list[AnswerSource] = []
    used_characters = 0

    for source in sources:
        used_characters += len(source.text)

        if kept and used_characters > settings.groq_max_context_characters:
            break

        kept.append(source)

    return kept


def generate_answer(
    question: str,
    sources: list[AnswerSource],
) -> str:
    if not sources:
        return NO_ANSWER_MESSAGE

    if not is_llm_configured():
        return build_grounded_draft_answer(
            question=question,
            sources=sources,
        )

    messages = build_messages(
        question=question,
        sources=fit_sources_to_provider(sources),
    )

    if get_provider() == "groq":
        return request_chat_completion(
            url=settings.groq_api_url,
            api_key=settings.groq_api_key,
            payload={
                "model": settings.groq_model,
                "messages": messages,
                "temperature": 0.1,
                # This limit also counts the tokens the model uses to think
                "max_completion_tokens": 1200,
                "reasoning_effort": "low",
                "include_reasoning": False,
            },
        )

    return request_chat_completion(
        url=settings.mistral_api_url,
        api_key=settings.mistral_api_key,
        payload={
            "model": settings.mistral_model,
            "messages": messages,
            "temperature": 0.1,
            "max_tokens": 500,
        },
    )


def build_messages(
    question: str,
    sources: list[AnswerSource],
) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "You are a strict grounded RAG assistant. "
                "Answer only from the provided document context. "
                "The context may be in a different language than the question. "
                "If the answer is present in another language, translate the meaning and answer. "
                "Negative evidence is valid evidence. "
                "Do not refuse only because the wording or language differs. "
                f"If the answer is genuinely absent, return exactly: {NO_ANSWER_MESSAGE}"
            ),
        },
        {
            "role": "user",
            "content": build_rag_prompt(
                question=question,
                sources=sources,
            ),
        },
    ]


def request_chat_completion(
    url: str,
    api_key: str,
    payload: dict,
) -> str:
    """Call a chat API. When it answers "too many requests", wait as told and retry."""
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    with httpx.Client(timeout=60) as client:
        for attempt in range(MAX_RATE_LIMIT_RETRIES + 1):
            response = client.post(url, headers=headers, json=payload)

            if response.status_code != 429 or attempt == MAX_RATE_LIMIT_RETRIES:
                break

            wait_seconds = float(response.headers.get("retry-after", 10))

            # A long wait means the daily limit is used up, so waiting does not help
            if wait_seconds > MAX_RATE_LIMIT_WAIT_SECONDS:
                break

            time.sleep(wait_seconds)

    response.raise_for_status()

    return response.json()["choices"][0]["message"]["content"].strip()
