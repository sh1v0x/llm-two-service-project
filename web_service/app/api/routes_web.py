from fastapi import APIRouter, Form, Request
from fastapi.responses import Response

router = APIRouter()


@router.get("/")
async def home(request: Request) -> Response:
    from app.main import render_home

    return await render_home(request)


@router.post("/token")
async def save_token(request: Request, token: str = Form(...)) -> Response:
    from app.main import handle_save_token

    return await handle_save_token(request, token)


@router.post("/ask")
async def ask(request: Request, prompt: str = Form(...)) -> Response:
    from app.main import handle_ask

    return await handle_ask(request, prompt)


@router.get("/health")
async def health() -> dict:
    from app.core.config import settings

    return {"status": "ok", "service": settings.APP_NAME, "env": settings.ENV}
