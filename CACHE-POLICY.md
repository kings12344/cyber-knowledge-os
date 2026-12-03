# Cache and Index Policy

## Cache layers
L0: process memory for hot route tables, skill registry and parsed manifests.
L1: local disk cache for parsed documents, normalized chunks and embeddings.
L2: SQLite FTS5 and metadata/relationship indexes.
L3: optional vector store for semantic retrieval.
Canonical truth always remains in version-controlled files.

## Invalidation
Key content by Git blob SHA or SHA-256. A changed blob invalidates its parsed form, chunks and embeddings. Update affected FTS rows and graph edges only. Registry/taxonomy changes invalidate route caches. Index version changes invalidate query-result caches. Never use TTL alone to decide whether canonical knowledge changed.

## Concurrency and reliability
Use SQLite WAL for concurrent readers. Build index updates transactionally and atomically swap a completed index. Keep backups and a rebuild command. If vector search is unavailable, fall back to FTS5 and exact routes. If cache is unavailable, read canonical files.

## Cost control
Do local exact search and FTS before cloud models. Use local embeddings when practical. Send only top relevant chunks to cloud inference. Deduplicate context by item ID/hash. Avoid repeated summaries when the source hash is unchanged.
