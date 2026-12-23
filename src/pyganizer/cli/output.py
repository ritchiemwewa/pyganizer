"""Render CLI results and write exports."""

from __future__ import annotations

import enum
import json
import time
import typing as t
from contextlib import nullcontext
from dataclasses import asdict, fields
from datetime import datetime
from pathlib import Path

import polars as pl
from rich import filesize
from rich.console import Console, Group
from rich.pretty import Pretty

from ..api.models import Comment, Issue

__all__ = [
    "EXPORT_FORMATS",
    "FAIL",
    "INFO",
    "OK",
    "WARN",
    "console",
]

FILE_WRITERS = {
    "json": pl.DataFrame.write_json,
    "ndjson": pl.DataFrame.write_ndjson,
    "parquet": pl.DataFrame.write_parquet,
    "avro": pl.DataFrame.write_avro,
    "feather": pl.DataFrame.write_ipc,
}
EXPORT_FORMATS = tuple(FILE_WRITERS)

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


def printer(
    *,
    output: list[dict] | list[Issue] | list[Comment] | Issue | Comment,
    no_pager: bool = False,
    as_raw: bool = False,
) -> None:
    """
    Print and page the output in the terminal.

    :param output: A single issue or comment, a list of issues or comments,
        or a list of dicts.
    :param no_pager: Print straight to the terminal instead of paging.
    :param as_raw: Print results as raw/prettified dataclasses.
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
    if as_raw:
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
        console.print(render, markup=False)


def writer(
    *, output: Issue | Comment | list[Issue] | list[Comment], file_formats: list[str]
) -> None:
    """
    Write results to timestamped files in ``~/pyganizer``.

    :param output: A single result or a list of results.
    :param file_formats: Output formats chosen from :data:`EXPORT_FORMATS`.
    """

    if not output:
        return

    records = output if isinstance(output, list) else [output]
    dataframe = to_dataframe(
        rows=[asdict(obj=record) for record in records], record=records[0]
    )
    timestamp = int(time.time())
    parent_dir = Path().home() / "pyganizer"
    parent_dir.mkdir(parents=True, exist_ok=True)

    for file_format in file_formats:
        file_writer = FILE_WRITERS.get(file_format)
        if file_writer is None:
            raise ValueError(f"Unsupported file format: {file_format}")
        path = parent_dir / f"pyganizer-{timestamp}.{file_format}"
        file_writer(dataframe, file=path)
        size = filesize.decimal(size=path.stat().st_size)
        console.print(
            f"{OK} Wrote {size} of {file_format.upper()} results to [link={path.resolve().as_uri()}]{path}[/link]"
        )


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

    dicts: list = []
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


def to_serializable(*, value: t.Any) -> t.Any:
    """
    Convert enums to names and timestamps to ISO strings.

    :param value: A field value.
    :return: A value ready for display or export.
    """

    if isinstance(value, enum.Enum):
        return value.name
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, dict):
        return {key: to_serializable(value=item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [to_serializable(value=item) for item in value]
    return value


def to_dataframe(
    *, rows: list[dict[str, t.Any]], record: Issue | Comment | None = None
) -> pl.DataFrame:
    """
    Convert result rows into a Polars DataFrame.

    :param rows: Fields for each row.
    :param record: A model that supplies column types for a full export.
    :return: The result DataFrame.
    """

    data = [
        {
            key: (
                json.dumps(value, ensure_ascii=False)
                if isinstance(value, dict)
                else value
            )
            for key, value in to_serializable(value=row).items()
        }
        for row in rows
    ]
    schema = None
    if record is not None:
        types = {
            int: pl.Int64,
            int | None: pl.Int64,
            float | None: pl.Float64,
            bool | None: pl.Boolean,
            list[int]: pl.List(pl.Int64),
            list[str]: pl.List(pl.String),
        }
        schema = {
            field.name: types.get(field.type, pl.String) for field in fields(record)
        }
    return pl.from_dicts(data=data, schema=schema, infer_schema_length=None)
