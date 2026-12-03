# Knowledge Data Model

## Entities
| Entity | Purpose | Key |
|---|---|---|
| Domain | Broad discipline | domain_id |
| Topic | Specialist subject | topic_id |
| Knowledge item | Atomic content | item_id |
| Source | Provenance record | source_id |
| Skill | Reusable workflow | skill_id |
| Test | Retrieval/quality test | test_id |
| Relationship | Typed edge | from_id + relation + to_id |
| Change | Audit/version event | change_id |

## Relationship types
`parent_of`, `child_of`, `related_to`, `depends_on`, `mitigates`, `detects`, `evidenced_by`, `derived_from`, `supersedes`, `conflicts_with`.

## Item metadata
```yaml
id: "KB-AREA-SUBJECT-0001"
title: "Specific item"
item_type: "concept|procedure|defense|detection|evidence|reference|skill|test"
domain: "domain-id"
topic: "topic-id"
status: "proposed|draft|validated|needs-review|deprecated"
summary: "Compact retrieval summary."
tags: []
aliases: []
source_ids: []
related_ids: []
depends_on: []
confidence: "low|medium|high"
evidence_level: "unverified|documented|reproduced|independently-reviewed"
created: "YYYY-MM-DD"
updated: "YYYY-MM-DD"
review_due: "YYYY-MM-DD"
limitations: []
```

YAML is for routing and metadata. Markdown is for explanations. Source records live in SOURCES. Do not store credentials, customer secrets or raw sensitive client evidence in this shared repository.
