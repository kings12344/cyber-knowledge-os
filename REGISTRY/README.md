# Persistent Skill and Library Registry

This registry is the canonical directory of reusable skills, tools, libraries, models, datasets and knowledge collections. Register each asset once. Agents resolve stable IDs to canonical repository-relative paths and versions.

Rules:
- Never make an agent rediscover a registered path.
- Use stable IDs; path is a location, not an identity.
- Record aliases, triggers, dependencies, compatibility and trust/licence information.
- A moved asset requires a registry update and compatibility alias.
- A registry entry does not grant permission to execute a tool or test a target.
