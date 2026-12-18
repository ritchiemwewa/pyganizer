"""Write the files requested by the CLI's export option."""

from __future__ import annotations

import enum
import json
import typing as t
from dataclasses import asdict, fields
from datetime import datetime
from pathlib import Path

import polars as pl
from rich import filesize

if t.TYPE_CHECKING:
    from ...api.models import Comment, Issue

__all__ = ["EXPORT_FORMATS", "to_dataframe", "to_serializable", "write"]

WRITERS = {
    "json": pl.DataFrame.write_json,
    "ndjson": pl.DataFrame.write_ndjson,
    "parquet": pl.DataFrame.write_parquet,
    "avro": pl.DataFrame.write_avro,
    "feather": pl.DataFrame.write_ipc,
}
EXPORT_FORMATS = tuple(WRITERS)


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


def write(
    *, output: Issue | Comment | list[Issue] | list[Comment], formats: list[str]
) -> None:
    """
    Write results to timestamped files in the current directory.

    :param output: A single result or a list of results.
    :param formats: Output formats chosen from :data:`EXPORT_FORMATS`.
    """

    from .printer import OK, console

    if not output:
        return

    records = output if isinstance(output, list) else [output]
    frame = to_dataframe(
        rows=[asdict(obj=record) for record in records], record=records[0]
    )
    base = f"bugpipe-{datetime.now().astimezone().strftime('%Y%m%d_%H%M%S')}"
    for fmt in formats:
        file_writer = WRITERS.get(fmt)
        if file_writer is None:
            continue
        path = Path(f"{base}.{fmt}")
        file_writer(frame, file=path)
        size = filesize.decimal(size=path.stat().st_size)
        console.print(
            f"{OK} Wrote {size} of {fmt.upper()} to [link={path.resolve().as_uri()}]{path}[/link]"
        )
