# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2026-06-22

### Added
- `csv2sqlite load <csv...> --db out.db` — load one or more CSVs into a SQLite db with
  automatic column-type inference (`INTEGER` / `REAL` / `TEXT`).
- `--table`, `--index`, and `--if-exists {fail,replace,append}` flags.
- `csv2sqlite query <db> "SELECT ..." [--csv]` — run SQL and print an aligned table or
  CSV.
- Library API: `load_csv_to_db`, `create_and_load`, `run_query`, `read_csv`,
  `infer_type`, `ident`, and the `LoadResult` dataclass.
- Pure-standard-library implementation (csv + sqlite3 + argparse + pathlib), offline
  test suite, and CI on Python 3.10–3.12.

[0.1.0]: https://github.com/Amarel-Taylor-Scott/csv2sqlite/releases/tag/v0.1.0
