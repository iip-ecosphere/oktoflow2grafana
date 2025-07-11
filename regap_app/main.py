#!/usr/bin/env python3

__version__ = "0.0.0-dev"


import argparse
import asyncio
import logging
import sys
from pathlib import Path

from regap_app.config import get_config
from regap_app.grafana_api import manipulate_dashboard


def main() -> None:
    """This function is the main function

    Returns:
        None

    """
    if sys.version_info < (3, 12):
        print("This app needs at least Python 3.12")
        sys.exit(1)

    cmd_args = parse_args(sys.argv[1:])

    # Show version and exit
    if cmd_args.show_version:
        print(f"{__version__}")
        sys.exit(0)

    config = get_config()
    config_logging = config.get_section("logging")

    if cmd_args.log_level:
        log_level: int = logging.getLevelNamesMapping()[cmd_args.log_level.upper()]
    else:
        log_level: int = logging.getLevelNamesMapping()[config_logging["log_level"].upper()]
    logging.basicConfig(encoding="utf-8", level=log_level, filename=cmd_args.log_file)

    # Start async loop processing
    try:
        asyncio.run(manipulate_dashboard())
    except RuntimeError as err:
        logging.critical(err.args[0])
    except KeyboardInterrupt:
        logging.info("Interrupted by user command")

    logging.info("All asynchronous tasks done")

    print("Goodbye")
    logging.shutdown()
    sys.exit(0)


def parse_args(args) -> argparse.ArgumentParser:
    # Arguments
    parser = argparse.ArgumentParser(description=f"ReGap App v{__version__}")
    # subparsers = parser.add_subparsers(help="sub-command help")
    parser.add_argument(
        "-V",
        "--version",
        help="show binary version and exit",
        dest="show_version",
        action="store_true",
    )
    parser.add_argument(
        "-ll",
        "--log-level",
        help="overwrite the log level (off,critical,error,warning,info,debug)",
        dest="log_level",
        metavar="<LOGLEVEL>",
        type=str,
        action="store",
    )
    parser.add_argument(
        "-lf",
        "--log-file",
        help="send log output to log file",
        dest="log_file",
        metavar="<LOGFILE>",
        type=Path,
        action="store",
    )
    return parser.parse_args(args)


if __name__ == "__main__":
    main()
