from caching_proxy.cache import cache_response, clear_cache, get_cached_response

key = ("http://example.com/products", "en")
response = (
    b'{"products": ["oat", "milk"]}',
    200,
    {"Content-Type": "application/json"},
)


def test_cache_response(fake_redis):
    cache_response(key, response)

    assert get_cached_response(key) == response


def test_clear_cache(fake_redis):
    cache_response(key, response)

    clear_cache()

    assert get_cached_response(key) is None


def test_get_cached_response_with_existing_cache(fake_redis):
    cache_response(key, response)

    assert get_cached_response(key) == response


def test_get_cached_response_with_missing_cache(fake_redis):
    assert get_cached_response(key) is None
