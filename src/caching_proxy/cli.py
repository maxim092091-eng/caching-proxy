import argparse
from argparse import ArgumentTypeError
from urllib.parse import urlparse


def create_parser() -> argparse.ArgumentParser:
    """Create and configure the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="caching-proxy",
        description="A caching proxy server that forwards requests and caches responses.",
    )

    parser.add_argument(
        "--port",
        type=int,
        choices=range(1, 65536),
        help="Port on which the proxy server will run.",
    )

    parser.add_argument(
        "--origin",
        type=validate_origin,
        help="Origin server URL to which requests will be forwarded.",
    )

    parser.add_argument(
        "--clear-cache",
        action="store_true",
        help="Clear the cache.",
    )

    return parser


def validate_origin(value: str) -> str:
    """Validate that the origin URL uses HTTP(S) and has a hostname."""
    parsed = urlparse(value)

    if parsed.scheme not in ("https", "http"):
        raise ArgumentTypeError("Origin must use the https or http scheme.")

    if not parsed.hostname:
        raise ArgumentTypeError("Origin must contain a hostname.")

    return value


def validate_args(
    parser: argparse.ArgumentParser,
    args: argparse.Namespace,
) -> None:
    """Validate command-line arguments."""
    has_proxy_args = args.port is not None or args.origin is not None

    if not args.clear_cache and not has_proxy_args:
        parser.error("Provide --port and --origin, or --clear-cache.")

    if has_proxy_args and args.clear_cache:
        parser.error("--clear-cache cannot be used with --port or --origin.")

    if (args.port is None) != (args.origin is None):
        parser.error("--port and --origin must be provided together.")
