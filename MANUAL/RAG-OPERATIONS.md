# RAG Operations Manual

## Ingestion
On each Git update, compare changed paths and blob hashes. Parse only changed Markdown/YAML files. Extract metadata, split by headings and semantic boundaries, preserve source path and line/heading anchors, then update lexical index. Re-embed only chunks whose content hash changed. Delete stale chunks for removed files. Validate all registered paths.

## Chunking
Prefer one meaningful section per chunk. Keep headings and parent topic metadata attached. Avoid arbitrary fixed-size splitting when a section is already compact. For long sections, split around paragraphs/code blocks while retaining overlap only where context requires it. Never merge unrelated topics into one chunk.

## Query
1. Resolve skill IDs and hard filters.
2. Run FTS5 and optionally vector search.
3. Merge candidates by canonical item ID.
4. Rerank a small set using relevance, authority, freshness and trust.
5. Expand declared dependencies up to a configured hop limit.
6. Apply access controls and scope constraints.
7. Return a compact context packet with citations and hashes.

## Context packet
Each result should include: item_id, title, canonical_path, heading, excerpt, source_ids, content_hash, version, confidence, status and relationships. Do not return raw secrets or out-of-scope client records.

## Continuous memory
Persistent memory is the registry and index, not a growing prompt. Agent sessions retain IDs and task summaries; the registry supplies the current path. Update registry/index when content moves or changes. Keep retrieval logs without retaining unnecessary sensitive query text.

## Evaluation
Maintain a benchmark set of representative queries. Track Recall@5, MRR, nDCG@10, cache hit rate, p50/p95 latency, stale-link rate, citation coverage and tokens per task. Test exact IDs, synonyms, misspellings, multi-hop questions and access-control boundaries.
