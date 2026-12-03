# MONEY PRINT local knowledge runtime

A local-first registry, incremental SQLite/FTS5 index, content-hash cache, search/retrieval interface and localhost HTTP API. It makes no cloud AI calls and does not run security tests.

## Install
Python 3.11+. From this folder: `python -m venv .venv`, activate it, then `pip install -e ".[dev]"`. PyYAML is the only runtime dependency. SQLite must include FTS5.

## Use from the knowledge repository root
```bash
mpkb index
mpkb resolve skill.knowledge.retrieve
mpkb search "JWT authentication"
mpkb retrieve "API authentication weaknesses"
mpkb serve --host 127.0.0.1 --port 8765
mpkb benchmark
pytest runtime/tests
```
If the CLI is not installed: `PYTHONPATH=runtime/src python -m moneyprint_kb.cli index` (same for other commands). Database defaults to `.mpkb/index.sqlite3`; override with MPKB_DB. Do not commit this rebuildable local database.

HTTP: GET /health, /resolve?id=..., /search?q=...&limit=8, /retrieve?q=...&limit=5. Server binds to localhost by default. Do not expose publicly without authentication, authorization, rate limits and TLS.

The runtime indexes existing Markdown/YAML files. It does not magically populate the 600 scaffold indexes. Resource registration remains explicit and registry paths are validated. Client evidence and secrets must stay outside the shared corpus.
