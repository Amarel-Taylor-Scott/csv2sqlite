# csv2sqlite

Load one or more CSV files into a [SQLite](https://www.sqlite.org/) database with
**automatic column-type inference**, then run SQL against them — all from a small,
dependency-free CLI.

- **Pure standard library.** `csv`, `sqlite3`, `argparse`, `pathlib`. No third-party
  packages, no build step, nothing to vendor.
- **Type inference.** Each column is sampled: all-integer → `INTEGER`, all-numeric →
  `REAL`, otherwise `TEXT`. Empty cells become `NULL`.
- **Safe identifiers.** Arbitrary CSV headers and filenames are sanitized into valid
  SQLite table/column names (and duplicate column names are de-duplicated).
- **Query mode.** Point it at the resulting `.db` and run any `SELECT`; print as an
  aligned table or as CSV.

## Install

```bash
pip install -e .
```

(Or just copy the `csv2sqlite/` package — it has no dependencies.)

## CLI

### Load

```bash
# one CSV → table named after the file stem ("people")
csv2sqlite load examples/people.csv --db data.db

# pick the table name and index a column
csv2sqlite load examples/people.csv --db data.db --table folks --index city

# load several CSVs into one db (each becomes its own table)
csv2sqlite load a.csv b.csv c.csv --db data.db

# overwrite or append to an existing table
csv2sqlite load examples/people.csv --db data.db --if-exists replace
csv2sqlite load more.csv --db data.db --table people --if-exists append
```

Output:

```
loaded 4 rows into 'people'  (id:INTEGER, name:TEXT, score:REAL, city:TEXT)
db: data.db
```

### Query

```bash
csv2sqlite query data.db "SELECT name, score FROM people WHERE city = 'NYC' ORDER BY score DESC"
```

```
name | score
------------------
Alice | 9.5
Dave | 7.2

2 row(s).
```

Add `--csv` to emit machine-readable CSV instead of an aligned table:

```bash
csv2sqlite query data.db "SELECT * FROM people" --csv
```

## Library

```python
import sqlite3
from csv2sqlite import load_csv_to_db, run_query

conn = sqlite3.connect("data.db")
result = load_csv_to_db(conn, "examples/people.csv", index_cols=["city"])
print(result.table, result.rows, result.columns)
# people 4 [('id', 'INTEGER'), ('name', 'TEXT'), ('score', 'REAL'), ('city', 'TEXT')]

cols, rows = run_query(conn, "SELECT COUNT(*) FROM people")
print(cols, rows)  # ['COUNT(*)'] [(4,)]
```

Public helpers: `load_csv_to_db`, `create_and_load`, `run_query`, `read_csv`,
`infer_type`, `ident`, and the `LoadResult` dataclass.

## How type inference works

For each column, the non-empty cells are examined:

| All values parse as… | SQLite type |
|----------------------|-------------|
| `int`                | `INTEGER`   |
| `float` (but not all `int`) | `REAL` |
| anything else, or all empty | `TEXT` |

Empty strings are stored as `NULL` regardless of the column type. Inference is
intentionally conservative — a single non-numeric value keeps the whole column `TEXT`,
so you never silently lose data to a failed cast.

## Notes & limits

- Values are inserted with parameterized queries (`executemany`), so CSV content can't
  inject SQL. Identifiers are sanitized separately.
- The whole file is read into memory before loading — fine for the gigabyte-and-under
  CSVs this is built for; not a streaming bulk-loader for terabyte feeds.
- One header row is assumed. Rows shorter than the header are padded with `NULL`.

## License

[MIT](LICENSE) © 2026 Amarel Taylor Scott
