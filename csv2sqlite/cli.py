"""csv2sqlite CLI — load CSVs into SQLite and query them."""

from __future__ import annotations

import argparse
import csv
import sqlite3
import sys
from pathlib import Path

from .__version__ import __version__
from .loader import load_csv_to_db, run_query


def cmd_load(args: argparse.Namespace) -> int:
    index_cols = [c.strip() for c in args.index.split(",")] if args.index else None
    if len(args.csv) > 1 and args.table:
        print("--table can't be combined with multiple CSVs (one table each).", file=sys.stderr)
        return 2
    conn = sqlite3.connect(args.db)
    try:
        for path in args.csv:
            res = load_csv_to_db(conn, path, table=args.table, index_cols=index_cols,
                                 if_exists=args.if_exists)
            cols = ", ".join(f"{n}:{t}" for n, t in res.columns)
            print(f"loaded {res.rows} rows into '{res.table}'  ({cols})")
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    finally:
        conn.close()
    print(f"db: {args.db}")
    return 0


def cmd_query(args: argparse.Namespace) -> int:
    conn = sqlite3.connect(args.db)
    try:
        cols, rows = run_query(conn, args.sql)
    except sqlite3.Error as exc:
        print(f"sql error: {exc}", file=sys.stderr)
        return 1
    finally:
        conn.close()
    if args.csv:
        w = csv.writer(sys.stdout)
        if cols:
            w.writerow(cols)
        for r in rows:
            w.writerow(list(r))
    else:
        if cols:
            print(" | ".join(cols))
            print("-" * (sum(len(c) for c in cols) + 3 * (len(cols) - 1)))
        for r in rows:
            print(" | ".join("" if v is None else str(v) for v in r))
        print(f"\n{len(rows)} row(s).")
    return 0


def cmd_version(_: argparse.Namespace) -> int:
    print(f"csv2sqlite {__version__}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="csv2sqlite",
                                description="Load CSVs into SQLite (with type inference) and query them")
    p.add_argument("-V", "--version", action="version", version=f"%(prog)s {__version__}")
    sub = p.add_subparsers(dest="command")

    pl = sub.add_parser("load", help="Load one or more CSVs into a SQLite db")
    pl.add_argument("csv", nargs="+", help="CSV file(s)")
    pl.add_argument("--db", required=True, help="Output SQLite db path")
    pl.add_argument("--table", default=None, help="Table name (single CSV only; default = file stem)")
    pl.add_argument("--index", default="", help="Comma-separated columns to index")
    pl.add_argument("--if-exists", choices=["fail", "replace", "append"], default="fail")
    pl.set_defaults(func=cmd_load)

    pq = sub.add_parser("query", help="Run a SQL query against a db")
    pq.add_argument("db")
    pq.add_argument("sql")
    pq.add_argument("--csv", action="store_true", help="Emit CSV instead of a table")
    pq.set_defaults(func=cmd_query)

    sub.add_parser("version", help="Print version").set_defaults(func=cmd_version)
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if not getattr(args, "command", None):
        parser.print_help()
        sys.exit(0)
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
