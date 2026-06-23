"""csv2sqlite — load CSVs into SQLite with type inference (pure stdlib)."""

from __future__ import annotations

from .__version__ import __version__
from .loader import (LoadResult, create_and_load, ident, infer_type,
                     load_csv_to_db, read_csv, run_query)

__all__ = [
    "__version__",
    "load_csv_to_db", "create_and_load", "run_query", "read_csv",
    "infer_type", "ident", "LoadResult",
]
