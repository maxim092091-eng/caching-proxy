import json
from unittest.mock import Mock

from caching_proxy import proxy
from caching_proxy.cache import get_cached_response
from caching_proxy.proxy import clear_headers, make_response


def test_start_proxy(monkeypatch):
    fake_app = Mock()
    fake_app.config = {}
    server = Mock()
    make_server = Mock(return_value=server)
    started = []

    monkeypatch.setattr(proxy, "app", fake_app)
    monkeypatch.setattr(proxy, "make_server", make_server)

    def on_started() -> None:
        started.append(True)

    proxy.start_proxy(
        port=8080,
        origin="http://localhost:3000",
        on_started=on_started,
    )

    assert fake_app.config["ORIGIN"] == "http://localhost:3000"
    assert started == [True]
    server.serve_forever.assert_called_once_with()
    server.server_close.assert_called_once_with()


def test_make_response():
    body, status_code, headers = (
        b'{"products": ["oat", "milk"]}',
        200,
        {"Content-Type": "application/json"},
    )

    response = make_response(body, status_code, headers, "MISS")

    assert response.get_json() == {"products": ["oat", "milk"]}
    assert response.status_code == 200
    assert response.headers["Content-Type"] == "application/json"
    assert response.headers["X-Cache"] == "MISS"


def test_clear_headers():
    headers = clear_headers(
        {
            "Trailer": "123",
            "Transfer-encoding": "123",
            "host": "123",
            "Valid_header": "yes",
        }
    )

    assert headers == {"Valid_header": "yes"}


PRODUCTS_PATH = "/products"

REQUEST_ARGS = {
    "json": {"name": "tea"},
    "headers": {"ID": "123"},
}


def test_handle_request_without_cache(mock_origin_request, fake_redis):
    response = proxy.app.test_client().post(PRODUCTS_PATH, **REQUEST_ARGS)

    assert response.status_code == 201
    assert json.loads(mock_origin_request.call_args.kwargs["data"]) == {"name": "tea"}
    assert response.headers["X-Cache"] == "BYPASS"
    assert mock_origin_request.call_args.kwargs["method"] == "POST"
    assert mock_origin_request.call_args.kwargs["url"] == (
        "http://localhost:3000/products"
    )
    assert get_cached_response(("http://localhost:3000/products", "")) is None


def test_handle_request_dont_cached(mock_origin_request, fake_redis):
    response = proxy.app.test_client().get(PRODUCTS_PATH, **REQUEST_ARGS)

    assert response.status_code == 201
    assert json.loads(mock_origin_request.call_args.kwargs["data"]) == {"name": "tea"}
    assert response.headers["X-Cache"] == "MISS"
    assert mock_origin_request.call_args.kwargs["method"] == "GET"
    assert mock_origin_request.call_args.kwargs["url"] == (
        "http://localhost:3000/products"
    )
    assert get_cached_response(("http://localhost:3000/products", "")) == (
        b'{"ok": true}',
        201,
        {"Content-Type": "application/json"},
    )


def test_handle_request_cached(mock_origin_request, fake_redis):
    proxy.app.test_client().get(PRODUCTS_PATH, **REQUEST_ARGS)

    response = proxy.app.test_client().get(PRODUCTS_PATH, **REQUEST_ARGS)

    assert response.status_code == 201
    assert json.loads(mock_origin_request.call_args.kwargs["data"]) == {"name": "tea"}
    assert response.headers["X-Cache"] == "HIT"
    assert mock_origin_request.call_args.kwargs["method"] == "GET"
    assert mock_origin_request.call_args.kwargs["url"] == (
        "http://localhost:3000/products"
    )


def test_handle_request_return_error_bad_gateway(monkeypatch, fake_redis):
    monkeypatch.setitem(proxy.app.config, "ORIGIN", "http://localhost:3000")
    monkeypatch.setattr(
        proxy.requests,
        "request",
        Mock(side_effect=proxy.requests.exceptions.ConnectionError),
    )

    response = proxy.app.test_client().get(PRODUCTS_PATH, **REQUEST_ARGS)

    assert response.status_code == 502
    assert response.get_data(as_text=True) == "Bad Gateway"


def test_handle_request_timeout(monkeypatch, fake_redis):
    monkeypatch.setitem(proxy.app.config, "ORIGIN", "http://localhost:3000")
    monkeypatch.setattr(
        proxy.requests,
        "request",
        Mock(side_effect=proxy.requests.exceptions.Timeout),
    )

    response = proxy.app.test_client().get(PRODUCTS_PATH, **REQUEST_ARGS)

    assert response.status_code == 504
    assert response.get_data(as_text=True) == "Gateway Timeout"
