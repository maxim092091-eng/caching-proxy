from unittest.mock import Mock

import pytest
from caching_proxy import cache, proxy
from fakeredis import FakeRedis


@pytest.fixture()
def fake_redis(monkeypatch):
    fake = FakeRedis()
    monkeypatch.setattr(cache, "redis_cache", fake)

    cache.clear_cache()
    yield fake
    cache.clear_cache()


@pytest.fixture()
def mock_origin_request(monkeypatch):
    monkeypatch.setitem(proxy.app.config, "ORIGIN", "http://localhost:3000")

    upstream = Mock(
        content=b'{"ok": true}',
        status_code=201,
        headers={"Content-Type": "application/json"},
    )
    send_to_origin = Mock(return_value=upstream)
    monkeypatch.setattr(proxy.requests, "request", send_to_origin)

    return send_to_origin
