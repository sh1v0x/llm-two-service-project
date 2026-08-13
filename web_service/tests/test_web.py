from types import SimpleNamespace

from app.infra.redis import load_token, save_token, token_key
from app.tasks.llm_tasks import llm_request
from tests.conftest import make_token

CLIENT_ID = "test-client"


async def test_home_renders_html(client):
    response = await client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "JWT-токен" in response.text
    assert "Вопрос к модели" in response.text
    assert "client_id" in response.headers.get("set-cookie", "")


async def test_home_shows_no_token_status(client):
    response = await client.get("/")
    assert "Токен ещё не сохранён" in response.text


async def test_save_valid_token(client, fake_redis):
    client.cookies.set("client_id", CLIENT_ID)
    token = make_token()
    response = await client.post("/token", data={"token": token})
    assert response.status_code == 303
    assert response.headers["location"] == "/?message=token_saved"
    assert await fake_redis.get(token_key(CLIENT_ID)) == token


async def test_save_invalid_token_rejected(client, fake_redis):
    client.cookies.set("client_id", CLIENT_ID)
    response = await client.post("/token", data={"token": "not-a-jwt"})
    assert response.status_code == 303
    assert response.headers["location"] == "/?error=invalid_token"
    assert await fake_redis.get(token_key(CLIENT_ID)) is None


async def test_save_expired_token_rejected(client):
    client.cookies.set("client_id", CLIENT_ID)
    response = await client.post(
        "/token", data={"token": make_token(expires_in_minutes=-10)}
    )
    assert response.headers["location"] == "/?error=token_expired"


async def test_home_shows_token_saved_status(client):
    client.cookies.set("client_id", CLIENT_ID)
    await save_token(CLIENT_ID, make_token())
    response = await client.get("/")
    assert "Токен сохранён" in response.text


async def test_ask_without_token_denied(client, mocker):
    delay = mocker.patch.object(llm_request, "delay")
    client.cookies.set("client_id", CLIENT_ID)
    response = await client.post("/ask", data={"prompt": "Привет"})
    assert response.status_code == 303
    assert response.headers["location"] == "/?error=no_token"
    delay.assert_not_called()


async def test_ask_with_expired_token_denied_and_token_deleted(client, mocker):
    delay = mocker.patch.object(llm_request, "delay")
    client.cookies.set("client_id", CLIENT_ID)
    await save_token(CLIENT_ID, make_token(expires_in_minutes=-10))
    response = await client.post("/ask", data={"prompt": "Привет"})
    assert response.headers["location"] == "/?error=token_expired"
    assert await load_token(CLIENT_ID) is None
    delay.assert_not_called()


async def test_ask_with_valid_token_enqueues_celery_task(client, mocker):
    delay = mocker.patch.object(
        llm_request, "delay", return_value=SimpleNamespace(id="task-123")
    )
    client.cookies.set("client_id", CLIENT_ID)
    await save_token(CLIENT_ID, make_token())
    response = await client.post("/ask", data={"prompt": "Что такое JWT?"})
    assert response.status_code == 303
    assert response.headers["location"] == "/?message=request_accepted&task_id=task-123"
    delay.assert_called_once_with("Что такое JWT?")


async def test_result_rendered_when_task_finished(client, mocker):
    mocker.patch(
        "app.main.get_task_state", return_value=("SUCCESS", "Это ответ модели", None)
    )
    client.cookies.set("client_id", CLIENT_ID)
    response = await client.get("/?task_id=task-123")
    assert response.status_code == 200
    assert "Ответ модели" in response.text
    assert "Это ответ модели" in response.text


async def test_pending_task_shows_waiting_status(client, mocker):
    mocker.patch("app.main.get_task_state", return_value=("PENDING", None, None))
    client.cookies.set("client_id", CLIENT_ID)
    response = await client.get("/?task_id=task-123")
    assert "Ожидание ответа" in response.text
    assert 'http-equiv="refresh"' in response.text


async def test_health(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
