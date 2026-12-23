"""Parse and execute CLI commands."""

from __future__ import annotations

import argparse
import sys
import typing as t
from datetime import datetime
from importlib.metadata import metadata

import httpx
from rich.status import Status

from ..api.client import TRACKERS, Pyganizer
from . import output, update_checker
from .output import FAIL, INFO, OK, WARN, console

if t.TYPE_CHECKING:
    from ..api.models import CommentsResult, Issue, SearchResult

__all__ = ["parse_args", "run"]

PACKAGE_METADATA = metadata("pyganizer")


def parse_args() -> argparse.Namespace:
    """
    Parse command-line arguments and return the populated namespace.

    :return: Parsed arguments with the selected subcommand function in ``.func``.
    """

    parser = argparse.ArgumentParser(
        prog=PACKAGE_METADATA["Name"],
        description=f"{PACKAGE_METADATA['Summary']}.",
        epilog=f"{PACKAGE_METADATA['License-Expression']} © {datetime.now().astimezone().year} {PACKAGE_METADATA['Author']}",
    )
    parser.add_argument(
        "-r",
        "--raw",
        action="store_true",
        help="show raw output",
    )
    parser.add_argument(
        "--no-pager",
        action="store_true",
        help="print results straight to the terminal instead of paging them",
    )
    parser.add_argument(
        "-x",
        "--proxy",
        metavar="PROXY_URL",
        help="proxy URL for all requests (e.g. http://localhost:8080)",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=int,
        default=30,
        metavar="SECONDS",
        help="request timeout (default %(default)s)",
    )
    parser.add_argument(
        "-v",
        "--version",
        action="version",
        version=f"{PACKAGE_METADATA['Name']} {PACKAGE_METADATA['Version']}",
    )
    export_parser = argparse.ArgumentParser(add_help=False)
    export_parser.add_argument(
        "-e",
        "--export",
        action="append",
        choices=output.EXPORT_FORMATS,
        help="export output to a file in the specified format (repeatable)",
    )

    subparsers = parser.add_subparsers(dest="command", required=True)

    # search
    search_parser = subparsers.add_parser(
        "search", parents=[export_parser], help="search for issues"
    )
    search_parser.add_argument("query", help="search query")
    search_parser.add_argument(
        "-t",
        "--tracker",
        action="append",
        choices=[tracker["slug"] for tracker in TRACKERS],
        help="tracker slug",
    )
    search_parser.add_argument(
        "-p",
        "--per-page",
        type=int,
        default=25,
        choices=[25, 50, 100, 250],
        help="results per page (default: 25)",
    )
    search_parser.add_argument(
        "-c",
        "--count",
        type=int,
        default=None,
        metavar="N",
        help="total results to fetch",
    )

    search_parser.set_defaults(func=search)

    # get
    issue_parser = subparsers.add_parser(
        "issue", parents=[export_parser], help="get a single issue"
    )
    issue_parser.add_argument("issue_id", type=int, help="issue ID")
    issue_parser.set_defaults(func=issue)

    # batch
    issues_parser = subparsers.add_parser(
        "issues", parents=[export_parser], help="batch get issues"
    )
    issues_parser.add_argument("issue_ids", type=int, nargs="+", help="issue IDs")
    issues_parser.set_defaults(func=issues)

    # comments
    comments_parser = subparsers.add_parser(
        "comments", parents=[export_parser], help="get comments on an issue"
    )
    comments_parser.add_argument("issue_id", type=int, help="issue ID")
    comments_parser.set_defaults(func=comments)

    # trackers
    subparsers.add_parser("trackers", help="list available trackers")

    # echo (health check)
    echo_parser = subparsers.add_parser(
        "echo",
        help="check whether buganizer is reachable",
        description=(
            "Ping the Buganizer backend (GET /action/yes) and print its "
            "response. 'yes' means the backend is reachable and healthy; "
            "'no' means it is unreachable or returned an error."
        ),
    )
    echo_parser.set_defaults(func=echo)

    args = parser.parse_args()
    if args.command == "search" and args.count is not None and args.count < 0:
        parser.error("'-c/--count' must be zero or greater")
    return args


def search(client: Pyganizer, args: argparse.Namespace, status: Status):
    """
    Handle the 'search' subcommand.

    :param client: Shared API client instance.
    :param args: Parsed arguments with ``.query``, ``.per_page``, and ``.count``.
    :param status: Rich status spinner for progress updates.
    """

    query: str = args.query
    per_page: int = args.per_page
    count: int = args.count
    tracker_label: str = ", ".join(args.tracker) if args.tracker else "all"

    status.update(
        f"[dim][bold]Searching [italic]{tracker_label}[/] issues for [bold green]{query}[/bold green]…[/dim]"
    )
    result: SearchResult = client.search(query=query, per_page=per_page)
    issues = result.issues.copy()

    while count is not None and result.has_more and len(issues) < count:
        status.update(
            f"[dim]Collected [cyan]{len(issues)}[/] of [cyan]{count}[/] issues…[/dim]"
        )
        page: SearchResult | None = client.next_page(result=result)
        if page is None:
            break
        result = page
        issues.extend(result.issues)
    if count is not None:
        issues = issues[:count]

    console.log(
        f"{OK} Got {len(issues)} of ~{result.total_count}+ issues for '{query}'"
    )
    console.print("[dim]…[/]")
    status.stop()
    output.printer(output=issues, as_raw=args.raw, no_pager=args.no_pager)

    if args.export:
        output.writer(output=issues, file_formats=args.export)

    if result.has_more:
        console.log(
            f"{INFO} ~{result.total_count - len(issues)}+ more results available"
        )


def issue(client: Pyganizer, args: argparse.Namespace, status: Status):
    """
    Handle the 'issue' subcommand.

    :param client: Shared API client instance.
    :param args: Parsed arguments with ``.issue_id``.
    :param status: Rich status spinner for progress updates.
    """

    issue_id: int = args.issue_id
    status.update(f"[dim]Getting issue {issue_id}…[/]")
    issue: Issue = client.issue(issue_id=issue_id)

    status.stop()
    output.printer(output=issue, as_raw=args.raw, no_pager=args.no_pager)
    if args.export:
        output.writer(output=issue, file_formats=args.export)


def issues(client: Pyganizer, args: argparse.Namespace, status: Status):
    """
    Handle the 'issues' subcommand.

    :param client: Shared API client instance.
    :param args: Parsed arguments with ``.issue_ids``.
    :param status: Rich status spinner for progress updates.
    """

    issue_ids: list[int] = args.issue_ids
    status.update(f"[dim]Getting issues {issue_ids}…[/]")
    issues = client.issues(issue_ids=issue_ids)

    status.stop()
    output.printer(output=issues, as_raw=args.raw, no_pager=args.no_pager)
    if args.export:
        output.writer(output=issues, file_formats=args.export)


def comments(client: Pyganizer, args: argparse.Namespace, status: Status):
    """
    Handle the 'comments' subcommand.

    :param client: Shared API client instance.
    :param args: Parsed arguments with ``.issue_id``.
    :param status: Rich status spinner for progress updates.
    """

    issue_id: int = args.issue_id

    status.update(status=f"[dim]Getting comments for issue {issue_id}…[/]")
    result: CommentsResult = client.comments(issue_id=issue_id)

    status.stop()
    console.print(f"Issue #{issue_id} — {len(result.comments)} comments\n")
    output.printer(output=result.comments, as_raw=args.raw, no_pager=args.no_pager)
    if args.export:
        output.writer(output=result.comments, file_formats=args.export)


# noinspection PyUnusedLocal
def echo(client: Pyganizer, args: argparse.Namespace, status: Status):
    """
    Handle the 'echo' subcommand: ping the backend and print its response.

    Prints ``echo: yes`` when the backend is reachable and healthy
    , or ``echo: no`` when it is unreachable or returned
    an error.

    :param client: Shared API client instance.
    :param args: Parsed arguments (unused).
    :param status: Rich status spinner for progress updates.
    :return: Exit status 1 when the backend is unreachable or unhealthy.
    """

    status.update("[dim]Pinging buganizer…[/dim]")
    response: str = client.echo()
    if response == "yes":
        console.log(f"{OK} echo: {response}")
    else:
        console.log(f"{FAIL} echo: {response}")
        return 1


def create_client(args: argparse.Namespace, status: Status):
    """
    Create a client and dispatch to the chosen subcommand.

    :param args: Parsed arguments with ``.func`` set to the subcommand handler.
    :param status: Rich status spinner for progress updates.
    :return: The subcommand's exit status.
    """

    with Pyganizer(
        trackers=getattr(args, "tracker", None),
        timeout=args.timeout,
        proxy=args.proxy,
    ) as client:
        return args.func(client=client, args=args, status=status)


def run():
    """
    CLI entry point.

    :return: The command's exit status, or 1 after a connection failure.
    """

    args = parse_args()

    if args.command == "trackers":
        output.printer(output=TRACKERS, as_raw=args.raw, no_pager=args.no_pager)
        console.print(f"\n{len(TRACKERS)} trackers available")
        return

    console.print(f"""
[#FFD43B]    ▄▖    ▘[/]
[#306998]▛▌▌▌[/][#FFD43B]▌ ▀▌▛▌▌▀▌█▌▛▘[/]
[#306998]▙▌▙▌[/][#FFD43B]▙▌█▌▌▌▌▙▖▙▖▌[/]
[#306998]▌ ▄▌[/]{PACKAGE_METADATA['Version']}""")

    start_time = datetime.now().astimezone()
    try:
        console.log(
            f"{INFO} Started pyganizer "
            f"at {datetime.now().astimezone().strftime('%x, %X')}"
        )
        with console.status("[dim]Initialising…[/dim]") as status:
            update_checker.check(
                package_name=PACKAGE_METADATA["Name"],
                package_version=PACKAGE_METADATA["Version"],
                status=status,
            )
            return create_client(args=args, status=status)
    except KeyboardInterrupt:
        console.log(f"{WARN} User interrupted ([bold yellow]Ctrl+C[/bold yellow])")
        sys.exit(130)
    except httpx.ConnectError as err:
        console.log(f"{FAIL} {err}")
        return 1
    except httpx.ConnectTimeout:
        console.log(f"{WARN} Connection timed out")
        return 1
    finally:
        elapsed = (datetime.now().astimezone() - start_time).total_seconds()
        console.log(f"{INFO} Finished in {elapsed:.1f} seconds")
