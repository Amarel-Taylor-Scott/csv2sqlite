# Contributing

Thanks for helping improve **csv2sqlite**!

## Dev setup

```bash
pip install -e ".[dev]"
pytest -q                    # runs fully offline against an in-memory SQLite db
```

## Where things live

- **Loader (read CSV, infer types, CREATE TABLE, bulk INSERT, index, query)** -> `csv2sqlite/loader.py`
- **CLI (`load` / `query` / `version`)** -> `csv2sqlite/cli.py`

Keep it **dependency-free** (csv + sqlite3 + argparse + pathlib). New behavior comes
with tests that load a tiny CSV into an in-memory db and assert on `PRAGMA table_info`,
row counts, and query results.

## Quality bar

- `python -m compileall csv2sqlite` is clean.
- `pytest -q` passes on Python 3.10–3.12.
- Type inference stays **conservative**: a single non-numeric value keeps the column
  `TEXT`. Never silently lose data to a failed cast.
- Values are always inserted via parameterized queries; identifiers are sanitized via
  `ident()`. Don't interpolate untrusted strings into SQL.

## Reporting issues

Use the issue templates. For anything security-sensitive, see [SECURITY.md](SECURITY.md).
