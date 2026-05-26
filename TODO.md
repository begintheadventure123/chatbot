# TODO / Assumptions

- Add provider-specific LLM implementation behind `backend/integrations/llm`.
- Replace in-memory state/rate-limit with Redis and durable Postgres repositories.
- Port the full SALW SQL query support into `StructuredIncidentRepository`.
- Implement ArcGIS feature normalization in `jobs/data_sync`.
- Implement Qdrant embedding rebuild and semantic query filters.
- Add authenticated admin/eval endpoints.
- Add OpenTelemetry or LangSmith tracing adapter.
- Add CI workflow after target hosting platform is confirmed.
