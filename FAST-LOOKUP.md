# Fast Lookup and Navigation

## For an AI agent
1. Read `REGISTRY/SKILL-REGISTRY.yaml` or resolve the skill ID using the retrieval API.
2. Use the returned canonical path and version. Do not search the whole repository for a known skill.
3. Read that skill's short manifest first.
4. Follow only its declared dependencies.
5. Ask the retriever for task-specific knowledge chunks, not entire folders.
6. Include source IDs and content hashes in the task packet.

## Lookup priority
`skill_id/path → topic_id → aliases/tags → FTS5 → vector → graph expansion`.

## Cache rules
- Registry and taxonomy: load once per process; refresh when registry hash changes.
- Parsed YAML/Markdown: cache by Git blob SHA or SHA-256.
- Embeddings: cache by content hash + embedding model/version.
- Retrieval results: cache by normalized query + filters + index version.
- Do not cache permission decisions beyond their defined policy lifetime.
- Invalidate changed files and their dependent chunks only; do not rebuild the whole index after every edit.

## Performance guardrails
Set measurable budgets: route resolution under 5 ms in-process; local metadata/FTS lookup under 50 ms on a warm index; semantic retrieval target under 150 ms on local hardware. These are engineering targets, not measured guarantees. Benchmark on the actual device and corpus.
