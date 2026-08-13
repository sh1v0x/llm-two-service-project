from app.infra.celery_app import celery_app
from app.services import openrouter_client


@celery_app.task(name="llm_request")
def llm_request(
    prompt: str, system: str | None = None, temperature: float = 0.7
) -> str:
    messages: list[dict] = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    return openrouter_client.complete(messages, temperature=temperature)
