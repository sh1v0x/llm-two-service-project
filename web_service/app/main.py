import uuid
from pathlib import Path

from celery.result import AsyncResult
from fastapi import FastAPI, Request
from fastapi.responses import RedirectResponse, Response
from fastapi.templating import Jinja2Templates

from app.core.config import settings
from app.core.jwt import TokenExpiredError, TokenValidationError, decode_token
from app.infra.celery_app import celery_app
from app.infra.redis import delete_token, load_token, save_token
from app.tasks.llm_tasks import llm_request

app = FastAPI(title=settings.APP_NAME)

templates = Jinja2Templates(directory=str(Path(__file__).parent / "templates"))

CLIENT_COOKIE = "client_id"
COOKIE_MAX_AGE = 60 * 60 * 24 * 30

ERROR_TEXTS = {
    "no_token": "Токен не найден. Получите JWT в Auth Service и сохраните его в форме слева.",
    "invalid_token": "Токен невалиден. Получите новый JWT в Auth Service.",
    "token_expired": "Срок действия токена истёк. Получите новый JWT в Auth Service.",
}


def get_or_create_client_id(request: Request) -> tuple[str, bool]:
    client_id = request.cookies.get(CLIENT_COOKIE)
    if client_id:
        return client_id, False
    return uuid.uuid4().hex, True


def set_client_cookie(response: Response, client_id: str) -> None:
    response.set_cookie(CLIENT_COOKIE, client_id, max_age=COOKIE_MAX_AGE, httponly=True)


def get_task_state(task_id: str) -> tuple[str, str | None, str | None]:
    async_result = AsyncResult(task_id, app=celery_app)
    status = async_result.status
    if status == "SUCCESS":
        return status, str(async_result.result), None
    if status == "FAILURE":
        return status, None, f"Задача завершилась с ошибкой: {async_result.result}"
    return status, None, None


async def render_home(request: Request) -> Response:
    client_id, is_new = get_or_create_client_id(request)
    has_token = await load_token(client_id) is not None

    error = ERROR_TEXTS.get(request.query_params.get("error", ""))
    task_id = request.query_params.get("task_id")
    task_status = result = None
    if task_id:
        task_status, result, task_error = get_task_state(task_id)
        error = error or task_error

    response = templates.TemplateResponse(
        request,
        "index.html",
        {
            "message": None,
            "error": error,
            "has_token": has_token,
            "task_id": task_id,
            "task_status": task_status,
            "result": result,
        },
    )
    if is_new:
        set_client_cookie(response, client_id)
    return response


async def handle_save_token(request: Request, token: str) -> Response:
    client_id, is_new = get_or_create_client_id(request)
    try:
        decode_token(token.strip())
    except TokenExpiredError:
        url = "/?error=token_expired"
    except TokenValidationError:
        url = "/?error=invalid_token"
    else:
        await save_token(client_id, token.strip())
        url = "/?message=token_saved"

    response = RedirectResponse(url, status_code=303)
    if is_new:
        set_client_cookie(response, client_id)
    return response


async def handle_ask(request: Request, prompt: str) -> Response:
    client_id, is_new = get_or_create_client_id(request)
    token = await load_token(client_id)
    if token is None:
        url = "/?error=no_token"
    else:
        try:
            decode_token(token)
        except TokenExpiredError:
            await delete_token(client_id)
            url = "/?error=token_expired"
        except TokenValidationError:
            await delete_token(client_id)
            url = "/?error=invalid_token"
        else:
            task = llm_request.delay(prompt)
            url = f"/?message=request_accepted&task_id={task.id}"

    response = RedirectResponse(url, status_code=303)
    if is_new:
        set_client_cookie(response, client_id)
    return response


from app.api.routes_web import router as web_router

app.include_router(web_router)
