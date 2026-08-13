# Итоговый проект. Двухсервисная система LLM-консультаций

Запуск:

```bash
docker compose up --build
```

- Swagger Auth Service — http://localhost:8000/docs
- Веб-интерфейс — http://localhost:8001/
- RabbitMQ Management — http://localhost:15672 (guest/guest)

Ключ OpenRouter указывается в `web_service/.env`.

Тесты (без Docker и внешних сервисов):

```bash
cd auth_service && uv sync && uv run pytest -v
cd web_service && uv sync && uv run pytest -v
```

## Auth Service

Регистрация:

![Регистрация](docs/screenshots/auth_1_swagger_register.png)

Логин:

![Логин](docs/screenshots/auth_2_swagger_login.png)

/auth/me:

![Профиль](docs/screenshots/auth_3_swagger_me.png)

## Web Service

![Начальное состояние](docs/screenshots/web_1_initial.png)

![Токен сохранён](docs/screenshots/web_2_token_saved.png)

![Запрос в очереди](docs/screenshots/web_3_request_accepted.png)

![Ответ модели](docs/screenshots/web_4_model_answer.png)

## RabbitMQ

![Очередь с сообщениями](docs/screenshots/rabbitmq_1_queue_with_message.png)

![Подключения](docs/screenshots/rabbitmq_2_connections.png)

![Очереди с consumer](docs/screenshots/rabbitmq_3_queues_consumers.png)

## Тесты

![Тесты Auth Service](docs/screenshots/tests_1_auth_service.png)

![Тесты Web Service](docs/screenshots/tests_2_web_service.png)
