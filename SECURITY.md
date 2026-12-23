# Security Policy

`csv2sqlite` reads CSV files and writes a local SQLite database; it makes no network
calls. CSV values are inserted via parameterized queries and table/column identifiers
are sanitized, so file contents cannot inject SQL.

- Inputs and the resulting `.db` may contain sensitive data; handle them under your own
  data-governance rules.

## Reporting

Use [GitHub's private report form](https://github.com/Amarel-Taylor-Scott/csv2sqlite/security/advisories/new) for any security concern rather than opening a
public issue.
