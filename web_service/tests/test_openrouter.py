import pytest
import respx
from httpx import Response

from app.core.config import settings
from app.services.openrouter_client import OpenRouterError, complete
from app.tasks.llm_tasks import llm_request

CHAT_URL = f"{settings.OPENROUTER_BASE_URL}/chat/completions"


@pytest.fixture(autouse=True)
def api_key(monkeypatch):
    monkeypatch.setattr(settings, "OPENROUTER_API_KEY", "test-key")


@respx.mock
def test_complete_returns_model_answer():
    route = respx.post(CHAT_URL).mock(
        return_value=Response(
            200, json={"choices": [{"message": {"content": "Ответ модели"}}]}
        )
    )
    answer = complete([{"role": "user", "content": "Привет"}])
    assert answer == "Ответ модели"
    request = route.calls.last.request
    assert request.headers["Authorization"] == "Bearer test-key"


@respx.mock
def test_complete_raises_on_http_error():
    respx.post(CHAT_URL).mock(return_value=Response(500, text="Internal error"))
    with pytest.raises(OpenRouterError):
        complete([{"role": "user", "content": "Привет"}])


@respx.mock
def test_complete_raises_on_unexpected_shape():
    respx.post(CHAT_URL).mock(return_value=Response(200, json={"unexpected": True}))
    with pytest.raises(OpenRouterError):
        complete([{"role": "user", "content": "Привет"}])


def test_complete_raises_without_api_key(monkeypatch):
    monkeypatch.setattr(settings, "OPENROUTER_API_KEY", "")
    with pytest.raises(OpenRouterError):
        complete([{"role": "user", "content": "Привет"}])


@respx.mock
def test_llm_request_task_builds_messages():
    route = respx.post(CHAT_URL).mock(
        return_value=Response(200, json={"choices": [{"message": {"content": "ок"}}]})
    )
    result = llm_request.run("Вопрос", system="Ты ассистент", temperature=0.2)
    assert result == "ок"
    import json

    body = json.loads(route.calls.last.request.content)
    assert body["messages"][0] == {"role": "system", "content": "Ты ассистент"}
    assert body["messages"][1] == {"role": "user", "content": "Вопрос"}
    assert body["temperature"] == 0.2
