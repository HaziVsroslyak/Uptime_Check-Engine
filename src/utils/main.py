import argparse
import logging
import sys

from . import url, engine


def main() -> None:
    logging.basicConfig(format='%(threadName)s %(name)s %(levelname)s: %(message)s', level=logging.DEBUG)
    parser = argparse.ArgumentParser(description="Uptime-Check Engine")
    parser.add_argument(
        "url",
        type=str,
        help="Адрес, передающийся в функцию parse_url"
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=5.0,
        help="Время ожидания ответа от сервера"
    )
    args = parser.parse_args()
    try:
        target = url.parse_url(args.url)
        is_alive, latency_ms = engine.check_resource(target, args.timeout)
        if is_alive:
            print(f"Server responded. Ping - {latency_ms:.0f} ms")
        else:
            print("Connection timeout. Server doesn't response.")
            sys.exit(1)
    except ValueError:
        print("Error while parsing URL, check your input.")
        sys.exit(2)

if __name__ == "__main__":
    main()