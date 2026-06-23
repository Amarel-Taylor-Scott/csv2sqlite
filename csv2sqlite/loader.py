"""Load CSV files into SQLite with inferred column types. Pure stdlib.

Column SQL types are inferred by sampling values: all-integer → INTEGER, all
numeric → REAL, otherwise TEXT. Empty cells become NULL. Identifiers are
sanitized so arbitrary CSV headers/filenames are safe to use as table/column
names.
"""

from __future__ import annotations

import csv
import re
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path

_IDENT = re.compile(r"\W")


@dataclass
class LoadResult:
    table: str
    rows: int
    columns: list[tuple[str, str]] = field(default_factory=list)  # (name, sql_type)


def ident(name: str) -> str:
    n = _IDENT.sub("_", (name or "").strip())
    if not n:
        n = "col"
    if n[0].isdigit():
        n = "_" + n
    return n


def read_csv(path: str | Path) -> tuple[list[str], list[list[str]]]:
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    if not rows:
        return [], []
    return rows[0], rows[1:]


def _is_int(s: str) -> bool:
    try:
        int(s)
        return True
    except ValueError:
        return False


def _is_num(s: str) -> bool:
    try:
        float(s)
        return True
    except ValueError:
        return False


def infer_type(values: list[str]) -> str:
    nonempty = [v for v in values if v.strip() != ""]
    if not nonempty:
        return "TEXT"
    if all(_is_int(v) for v in nonempty):
        return "INTEGER"
    if all(_is_num(v) for v in nonempty):
        return "REAL"
    return "TEXT"


def _convert(value: str, sql_type: str):
    if value.strip() == "":
        return None
    if sql_type == "INTEGER":
        try:
            return int(value)
        except ValueError:
            return value
    if sql_type == "REAL":
        try:
            return float(value)
        except ValueError:
            return value
    return value


def _dedupe(names: list[str]) -> list[str]:
    seen: dict[str, int] = {}
    out: list[str] = []
    for n in names:
        if n in seen:
            seen[n] += 1
            out.append(f"{n}_{seen[n]}")
        else:
            seen[n] = 0
            out.append(n)
    return out


def create_and_load(conn: sqlite3.Connection, header: list[str], body: list[list[str]],
                    *, table: str, index_cols: list[str] | None = None,
                    if_exists: str = "fail") -> LoadResult:
    if not header:
        raise ValueError("empty header")
    tname = ident(table)
    cols = _dedupe([ident(h) for h in header])
    types = [infer_type([row[i] if i < len(row) else "" for row in body]) for i in range(len(header))]

    cur = conn.cursor()
    exists = cur.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (tname,)
    ).fetchone() is not None
    if exists:
        if if_exists == "fail":
            raise ValueError(f"table {tname!r} already exists (use --if-exists replace|append)")
        if if_exists == "replace":
            cur.execute(f'DROP TABLE "{tname}"')
            exists = False
    if not exists:
        coldefs = ", ".join(f'"{c}" {t}' for c, t in zip(cols, types))
        cur.execute(f'CREATE TABLE "{tname}" ({coldefs})')

    placeholders = ", ".join("?" for _ in cols)
    quoted = ", ".join(f'"{c}"' for c in cols)
    insert = f'INSERT INTO "{tname}" ({quoted}) VALUES ({placeholders})'
    data = []
    for row in body:
        row = list(row) + [""] * (len(cols) - len(row))
        data.append([_convert(row[i], types[i]) for i in range(len(cols))])
    cur.executemany(insert, data)

    for ic in (index_cols or []):
        icn = ident(ic)
        if icn in cols:
            cur.execute(
                f'CREATE INDEX IF NOT EXISTS "idx_{tname}_{icn}" ON "{tname}" ("{icn}")')
    conn.commit()
    return LoadResult(table=tname, rows=len(body), columns=list(zip(cols, types)))


def load_csv_to_db(conn: sqlite3.Connection, csv_path: str | Path, *,
                   table: str | None = None, index_cols: list[str] | None = None,
                   if_exists: str = "fail") -> LoadResult:
    header, body = read_csv(csv_path)
    name = table or Path(csv_path).stem
    return create_and_load(conn, header, body, table=name,
                           index_cols=index_cols, if_exists=if_exists)


def run_query(conn: sqlite3.Connection, sql: str) -> tuple[list[str], list[tuple]]:
    cur = conn.execute(sql)
    cols = [d[0] for d in cur.description] if cur.description else []
    return cols, cur.fetchall()
