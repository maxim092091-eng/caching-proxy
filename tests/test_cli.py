import sys
from unittest.mock import ANY, Mock

import pytest
from caching_proxy import main


def test_main_parses_arguments_and_starts_proxy(monkeypatch):
    check_connection_mock = Mock()
    monkeypatch.setattr(main, "check_connection", check_connection_mock)

    start_proxy_mock = Mock()
    monkeypatch.setattr(main, "start_proxy", start_proxy_mock)

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "caching-proxy",
            "--port",
            "8080",
            "--origin",
            "https://localhost:3000",
        ],
    )

    main.main()

    check_connection_mock.assert_called_once_with()
    start_proxy_mock.assert_called_once_with(
        port=8080,
        origin="https://localhost:3000",
        on_started=ANY,
    )


@pytest.mark.parametrize(
    "argv",
    [
        ["caching-proxy", "--port", "8080"],
        [
            "caching-proxy",
            "--port",
            "8080",
            "--origin",
            "https://localhost:3000",
            "--clear-cache",
        ],
        ["caching-proxy"],
    ],
)
def test_main_parse_raise_error(monkeypatch, argv):
    monkeypatch.setattr(sys, "argv", argv)

    with pytest.raises(SystemExit) as error:
        main.main()

    assert error.value.code == 2


def test_parse_cache_clear(monkeypatch):
    clear_cache_mock = Mock()
    monkeypatch.setattr(main, "clear_cache", clear_cache_mock)

    monkeypatch.setattr(
        sys,
        "argv",
        [
            "caching-proxy",
            "--clear-cache",
        ],
    )

    main.main()

    clear_cache_mock.assert_called_once_with()
