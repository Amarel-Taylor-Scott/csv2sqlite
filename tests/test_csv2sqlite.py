"""Offline tests — load CSV into in-memory/temp SQLite, infer types, query."""

from __future__ import annotations

import sqlite3
import tempfile
from pathlib import Path

from csv2sqlite import (create_and_load, ident, infer_type, load_csv_to_db,
                        read_csv, run_query)

HEADER = ["id", "name", "score", "city"]
BODY = [
    ["1", "Alice", "9.5", "NYC"],
    ["2", "Bob", "8", "LA"],
    ["3", "Carol", "", "SF"],
    ["4", "Dave", "7.2", "NYC"],
]


def test_ident_sanitizes():
    assert ident("first name") == "first_name"
    assert ident("3way") == "_3way"
    assert ident("") == "col"


def test_infer_type():
    assert infer_type(["1", "2", "3"]) == "INTEGER"
    assert infer_type(["1", "2.5", ""]) == "REAL"
    assert infer_type(["a", "b"]) == "TEXT"
    assert infer_type(["", ""]) == "TEXT"


def test_create_and_load_types_and_count():
    conn = sqlite3.connect(":memory:")
    res = create_and_load(conn, HEADER, BODY, table="people")
    assert res.table == "people"
    assert res.rows == 4
    info = {r[1]: r[2] for r in conn.execute("PRAGMA table_info(people)")}
    assert info == {"id": "INTEGER", "name": "TEXT", "score": "REAL", "city": "TEXT"}
    (n,) = conn.execute("SELECT COUNT(*) FROM people").fetchone()
    assert n == 4
    # empty score became NULL
    (carol_score,) = conn.execute("SELECT score FROM people WHERE name='Carol'").fetchone()
    assert carol_score is None


def test_index_created():
    conn = sqlite3.connect(":memory:")
    create_and_load(conn, HEADER, BODY, table="people", index_cols=["city"])
    idx = [r[1] for r in conn.execute("PRAGMA index_list(people)")]
    assert any("city" in name for name in idx)


def test_if_exists_replace_and_fail():
    conn = sqlite3.connect(":memory:")
    create_and_load(conn, HEADER, BODY, table="t")
    try:
        create_and_load(conn, HEADER, BODY, table="t", if_exists="fail")
        assert False, "expected error on existing table"
    except ValueError:
        pass
    res = create_and_load(conn, HEADER, BODY, table="t", if_exists="replace")
    assert res.rows == 4


def test_query():
    conn = sqlite3.connect(":memory:")
    create_and_load(conn, HEADER, BODY, table="people")
    cols, rows = run_query(conn, "SELECT name, score FROM people WHERE city='NYC' ORDER BY id")
    assert cols == ["name", "score"]
    assert [r[0] for r in rows] == ["Alice", "Dave"]


def test_load_from_csv_file():
    src = Path(__file__).resolve().parent.parent / "examples" / "people.csv"
    # copy to a temp dir so the table name (stem) is deterministic
    with tempfile.TemporaryDirectory() as d:
        csv_path = Path(d) / "people.csv"
        csv_path.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
        conn = sqlite3.connect(":memory:")
        res = load_csv_to_db(conn, csv_path)
        assert res.table == "people"
        assert res.rows == 4
        header, body = read_csv(csv_path)
        assert header == HEADER and len(body) == 4
