from collections.abc import Callable

import requests
from flask import Flask, Response, request
from flask.typing import ResponseReturnValue
from werkzeug.serving import make_server

from .cache import cache_response, get_cached_response
from .exceptions import CacheUnavailableError

app = Flask(__name__)


HTTP_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "HEAD", "OPTIONS"]


def start_proxy(port: int, origin: str, on_started: Callable | None = None) -> None:
    """Start the proxy server on 127.0.0.1 and serve requests indefinitely."""
    app.config["ORIGIN"] = origin

    server = make_server(
        "127.0.0.1",
        port,
        app,
        threaded=True,
    )

    try:
        if on_started is not None:
            on_started()

        server.serve_forever()
    finally:
        server.server_close()


@app.route(
    "/",
    defaults={"path": ""},
    methods=HTTP_METHODS,
    provide_automatic_options=False,
)
@app.route(
    "/<path:path>",
    methods=HTTP_METHODS,
    provide_automatic_options=False,
)
def handle_request(path: str) -> ResponseReturnValue:
    """Handle a proxy request, using the cache for GET responses."""
    origin = app.config["ORIGIN"]

    query_string = (
        f"?{request.query_string.decode('utf-8')}" if request.query_string else ""
    )

    url = build_origin_url(origin, path, query_string)

    key = (
        url,
        request.headers.get("Accept-Language", ""),
    )

    try:
        if request.method == "GET":
            cached = get_cached_response(key)

            if cached is not None:
                body, status, headers = cached
                return make_response(body, status, headers, "HIT")

        body, status, headers = forward_request(url)

        if request.method == "GET" and 200 <= status < 400:
            cache_response(key, (body, status, headers))
            cache_status = "MISS"

        else:
            cache_status = "BYPASS"

    except CacheUnavailableError as exc:
        return make_response(
            str(exc).encode("utf-8"),
            503,
            {
                "Content-Type": "text/plain; charset=utf-8",
                "Retry-After": "5",
            },
            "BYPASS",
        )

    return make_response(body, status, headers, cache_status)


def build_origin_url(origin: str, path: str, query_string: str) -> str:
    """Build an origin URL from the origin, request path, and query string."""
    origin += "" if origin.endswith("/") else "/"
    url = f"{origin}{path}{query_string}"

    return url


def forward_request(url: str) -> tuple[bytes, int, dict[str, str]]:
    """Forward the current request and return its body, status, and headers."""
    try:
        upstream = requests.request(
            method=request.method,
            url=url,
            headers=clear_headers(dict(request.headers)),
            data=request.get_data(),
            timeout=(3, 20),
            allow_redirects=False,
        )

    except requests.exceptions.Timeout:
        return b"Gateway Timeout", 504, {}

    except requests.exceptions.RequestException:
        return b"Bad Gateway", 502, {}

    return (
        upstream.content,
        upstream.status_code,
        clear_headers(dict(upstream.headers), is_response=True),
    )


def clear_headers(headers: dict[str, str], is_response: bool = False) -> dict[str, str]:
    """Remove hop-by-hop and proxy-regenerated headers."""
    connection_value = next(
        (value for name, value in headers.items() if name.lower() == "connection"),
        "",
    )

    connection_tokens = {
        token.strip().lower() for token in connection_value.split(",") if token.strip()
    }

    ignored = HOP_BY_HOP | connection_tokens | {"host", "content-length"}

    if is_response:
        ignored.add("content-encoding")

    return {
        name: value for name, value in headers.items() if name.lower() not in ignored
    }


def make_response(
    body: bytes, status: int, headers: dict[str, str], cache_status: str
) -> Response:
    """Build a Flask response and add the proxy cache-status header."""
    response = Response(body, status=status)

    for name, value in headers.items():
        response.headers[name] = value

    response.headers["X-Cache"] = cache_status
    return response


HOP_BY_HOP = {
    "connection",
    "keep-alive",
    "proxy-authenticate",
    "proxy-authorization",
    "proxy-connection",
    "te",
    "trailer",
    "transfer-encoding",
    "upgrade",
}
