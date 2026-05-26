# Failure Handling

The chatbot should fail safely:

- LLM unavailable: use deterministic responses where possible; otherwise return a limitation message.
- Postgres unavailable: do not answer factual counts; explain that structured data is temporarily unavailable.
- Qdrant unavailable: structured questions continue; semantic questions return a safe no-evidence message.
- Redis unavailable: use process-memory session state with degraded durability.
- ArcGIS unavailable: runtime service should not fail; data-sync job should record failed sync.
- Tool timeout: return partial evidence only if it is clearly labeled and safe.
- Unauthorized scope: refuse before executing tools.
- Unsupported question: explain supported question types.
- No evidence found: say no matching evidence was found; do not invent.
