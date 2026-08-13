from starlette.requests import Request

from app.main import CLIENT_COOKIE, get_or_create_client_id


def build_request(cookie: str | None = None) -> Request:
    headers = []
    if cookie is not None:
        headers.append((b"cookie", f"{CLIENT_COOKIE}={cookie}".encode()))
    scope = {
        "type": "http",
        "method": "GET",
        "path": "/",
        "headers": headers,
        "query_string": b"",
    }
    return Request(scope)


def test_new_client_id_generated_without_cookie():
    client_id, is_new = get_or_create_client_id(build_request())
    assert is_new is True
    assert len(client_id) == 32


def test_existing_client_id_reused():
    client_id, is_new = get_or_create_client_id(build_request(cookie="abc123"))
    assert is_new is False
    assert client_id == "abc123"


def test_generated_ids_are_unique():
    first, _ = get_or_create_client_id(build_request())
    second, _ = get_or_create_client_id(build_request())
    assert first != second
