"""Start the optional command-line interface."""

import sys


def start() -> int | None:
    """Run the CLI or print how to install its dependencies.

    :return: Exit status 1 when CLI dependencies are missing.
    """

    try:
        from .app import run
    except ModuleNotFoundError as error:
        if error.name not in {"polars", "rich"}:
            raise
        print(
            "The CLI requires Polars and Rich. Install with: pip install 'pyganizer[cli]'",
            file=sys.stderr,
        )
        return 1
    return run()
