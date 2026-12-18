import typing as t
from contextlib import nullcontext
from dataclasses import asdict

import polars as pl
from rich.console import Console, Group
from rich.pretty import Pretty

from ...api.models import Comment, Issue
from .writer import to_dataframe, to_serializable

__all__ = ["FAIL", "INFO", "OK", "WARN", "display"]

#: Display column names and corresponding issue fields.
ISSUE_COLUMNS = {
    "ID": "id",
    "Title": "title",
    "Type": "issue_type",
    "Priority": "priority",
    "Severity": "severity",
    "Status": "status",
    "24h Views": "views_24h",
    "7d Views": "views_7d",
    "30d Views": "views_30d",
    "Created At": "created_at",
    "Modified At": "modified_at",
}

#: Success marker (green ✔).
OK = "[bold green]✔[/bold green]"

#: Failure/error marker (red ✘).
FAIL = "[bold red]✘[/bold red]"

#: Warning/interrupted marker (yellow ✘).
WARN = "[bold yellow]✘[/bold yellow]"

#: Informational marker (blue *).
INFO = "[bold blue]*[/bold blue]"

console = Console(log_time=False, log_path=False)


def prettify(*, output: t.Any) -> Group | None:
    """
    Build a pretty-printed view of a result, one item per block.

    :param output: A single item, or a list of them.
    :return: The renderable, or None when there is nothing to show.
    """

    if not output:
        return None
    items = output if isinstance(output, list) else [output]
    blocks = [block for item in items for block in (Pretty(item), "")]
    return Group(*blocks[:-1], fit=False)


def display_rows(
    *, rows: t.Sequence[dict | Issue | Comment] | Issue | Comment
) -> list[dict]:
    """
    Select the fields shown in the terminal.

    A sequence gets one row per item; a single item gets one
    row per dataclass field, as field name and value.

    :param rows: The items to show, or one item.
    :return: The rows to display.
    """

    if isinstance(rows, (Issue, Comment)):
        data = to_serializable(value=asdict(obj=rows))
        return [
            {"field": name, "value": str(value) if value is not None else None}
            for name, value in data.items()
        ]

    dicts = []
    for row in rows:
        if isinstance(row, Issue):
            dicts.append(
                {header: getattr(row, name) for header, name in ISSUE_COLUMNS.items()}
            )
        elif isinstance(row, Comment):
            dicts.append(asdict(obj=row))
        else:
            dicts.append(row)
    return dicts


def display(
    *,
    output: list[dict] | list[Issue] | list[Comment] | Issue | Comment,
    no_pager: bool = False,
    prettified: bool = False,
) -> None:
    """
    Show a result, paging it in a terminal.

    :param output: A single issue or comment, a list of issues or comments,
        or a list of dicts.
    :param no_pager: Print straight to the terminal instead of paging.
    :param prettified: Print results as prettified dataclasses.
    """

    if not (
        isinstance(output, (Issue, Comment))
        or isinstance(output, list)
        and (
            all(isinstance(item, (Issue, Comment)) for item in output)
            or all(isinstance(item, dict) for item in output)
        )
    ):
        raise ValueError(f"Unexpected value type for param `output`: {type(output)}")

    if not output:
        console.log(f"{WARN} Nothing to print.")
        return

    render: Group | str | None
    if prettified:
        render = prettify(output=output)
    else:
        frame = to_dataframe(rows=display_rows(rows=output))
        max_string_length = frame.select(
            pl.max_horizontal(pl.lit(1), pl.col(pl.String).str.len_chars().max())
        ).item()
        with pl.Config(
            tbl_rows=-1,
            tbl_cols=-1,
            tbl_width_chars=console.width,
            fmt_str_lengths=max_string_length,
        ):
            render = str(frame)

    if not no_pager and not console.is_terminal:
        console.print(f"{WARN} Not a TTY — output won't be paged.")
    with (
        console.pager(styles=True)
        if not no_pager and console.is_terminal
        else nullcontext()
    ):
        console.print(render)
