from .cache import check_connection, clear_cache
from .cli import create_parser, validate_args
from .exceptions import CacheUnavailableError
from .proxy import start_proxy


def main() -> None:
    """Run the caching proxy command-line application."""
    parser = create_parser()
    args = parser.parse_args()

    validate_args(parser, args)

    try:
        if args.clear_cache:
            clear_cache()

            print("Cache cleared successfully.")

        else:
            check_connection()

            def notify_started() -> None:
                print("Caching proxy server started.")

            try:
                start_proxy(
                    port=args.port,
                    origin=args.origin,
                    on_started=notify_started,
                )

            except OSError:
                parser.exit(
                    1,
                    f"Failed to start proxy on port {args.port}\n",
                )

    except CacheUnavailableError as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
