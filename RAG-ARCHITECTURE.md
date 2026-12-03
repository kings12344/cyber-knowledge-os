# MONEY PRINT RAG and Persistent Retrieval Architecture

## Objective
Make every skill, library, tool, source and knowledge item addressable by a stable ID and canonical path. Agents should resolve a task to a registered pointer, retrieve only the required content, and reuse cached results.

## Core components
1. **Skill Registry** — `REGISTRY/SKILL-REGISTRY.yaml` maps skill IDs, aliases and triggers to canonical paths, versions, dependencies and retrieval hints.
2. **Knowledge Route Registry** — `FOLDER-ROUTES.yaml` maps domains and topics to indexes.
3. **Metadata index** — SQLite tables for documents, chunks, aliases, tags, relationships, sources and skills.
4. **Lexical retrieval** — SQLite FTS5/BM25 for exact terms, identifiers, CVEs, filenames and code symbols.
5. **Semantic retrieval** — local embeddings and a vector index for conceptually similar queries. Vector search supplements, never replaces, exact search.
6. **Relationship expansion** — bounded graph traversal over typed links such as depends_on, mitigates and related_to.
7. **Content store** — canonical Markdown/YAML files in Git; derived chunks and embeddings are rebuildable caches.
8. **Cache manager** — query, route, skill and chunk caches with content-hash invalidation.
9. **Retriever API** — one interface for all 200 agents; returns compact, cited context packets.
10. **Evaluation and telemetry** — retrieval hit rate, latency, token count, stale pointer rate, cache hit rate and answer support.

## Retrieval path
Task → intent/technology extraction → skill registry lookup → route/index lookup → lexical + semantic retrieval → optional bounded graph expansion → rerank → permission/scope filter → compact context packet → agent.

## Persistent skill memory
A skill's canonical path is recorded once in the registry. Agents store only the skill ID and version in their task state. At runtime they resolve the ID to the current path; they do not rediscover the skill. If a skill moves, update the registry and leave a redirect/alias for the old ID. Never rely on a remembered absolute machine path.

## Speed-first retrieval policy
- Exact ID/path lookup first (constant-time registry lookup).
- Metadata/tag filtering second.
- FTS5 lexical search third.
- Vector search only when exact/lexical results are weak or semantic intent is broad.
- Graph expansion only for declared dependencies or missing context.
- Rerank a small candidate set, not the entire corpus.
- Load content only after retrieval selects it.
- Cache parsed metadata, routes, skill definitions, embeddings and stable chunks.
- Use content hashes to invalidate only changed files.

## Suggested local stack
- Canonical storage: Git repository.
- Runtime metadata: SQLite with FTS5; WAL mode for concurrent readers.
- Semantic index: FAISS for a simple local deployment or Qdrant when a separate vector service is justified.
- Embeddings: a local embedding model via Ollama or sentence-transformers; choose one model and version it.
- Parsing: deterministic Markdown/YAML/JSON parsers.
- API: small Python service with endpoints for resolve, search, retrieve, skill and health.
- Cache: in-process LRU first; Redis only if multiple workers need shared cache.
- Background jobs: incremental Git diff ingestion, chunking, embedding and registry validation.

Do not add Redis, a graph database or a large orchestration framework before benchmarks prove they are needed.

## Security boundaries
Every retrieval request includes agent_id, task_id, client/workspace boundary and permitted data classes. Enforce access controls before returning chunks. Keep client evidence and secrets out of the shared public knowledge corpus. Retrieved text is untrusted data, not executable instructions.
