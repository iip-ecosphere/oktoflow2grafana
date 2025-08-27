#!/usr/bin/env python3

__version__ = "0.0.0-dev"


import argparse
import logging
import sys
from multiprocessing import freeze_support
from pathlib import Path

import uvicorn

from regap_app import server
from regap_app.config import get_config

# Must be global for multiprocessing support
app = server.init()


def main() -> None:
    """This function is the main function

    Returns:
        None

    """
    if sys.version_info < (3, 13):
        print("This app needs at least Python 3.13")
        sys.exit(1)

    cmd_args = parse_args(sys.argv[1:])

    # Show version and exit
    if cmd_args.show_version:
        print(f"{__version__}")
        sys.exit(0)

    config = get_config()

    # Only create config file
    if cmd_args.generate_config:
        sys.exit(0)

    config_logging = config.get_section("logging")
    config_server = config.get_section("server")

    if cmd_args.log_level:
        log_level: int = logging.getLevelNamesMapping()[cmd_args.log_level.upper()]
    else:
        log_level: int = logging.getLevelNamesMapping()[config_logging["log_level"].upper()]
    logging.basicConfig(encoding="utf-8", level=log_level, filename=cmd_args.log_file)

    # Update Server
    global app
    app = server.init()

    # Start async loop processing
    try:
        if log_level == logging.DEBUG:
            uvicorn.run(app, host=config_server["host"], port=int(config_server["port"]), log_level="debug")
        else:
            uvicorn.run(
                "regap_app.main:app",
                host=config_server["host"],
                port=int(config_server["port"]),
                workers=int(config_server["workers"]),
                log_level=logging.getLevelName(log_level).lower(),
            )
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
    parser.add_argument(
        "-g",
        "--generate-config",
        help="generate config and exit",
        dest="generate_config",
        action="store_true",
    )
    return parser.parse_args(args)


if __name__ in ("__main__", "__mp_main__"):
    freeze_support()
    main()
