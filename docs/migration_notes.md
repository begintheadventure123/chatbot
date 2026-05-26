# Migration Notes From SALW

## Copied/Adapted Concepts

- Structured-data-first chatbot runtime.
- Conversation state with pending map action.
- Guardrail separation for chitchat/out-of-scope/unsupported questions.
- SQL and semantic retrieval as separate tools.
- Evidence builder, verifier, and UI action response pattern.
- Dashboard sync and Qdrant rebuild as standalone jobs.
- Release-readiness/eval gate concept.

## Intentionally Not Copied

- Local virtualenv, logs, notebooks, caches, `.env` files.
- Legacy SQL prompt/tool code not aligned with the v2 runtime.
- Old Qdrant collection assumptions.
- Dashboard-specific ArcGIS map rendering code.
- Hardcoded production credentials or environment values.

## Fully Implemented vs Scaffolded

Fully implemented baseline:

- FastAPI runtime shape.
- Layered orchestration flow.
- Chitchat/out-of-scope guardrails.
- Structured-data-first routing.
- Tool allowlist.
- UI action contract.
- Operational endpoints.
- Docker/Kubernetes scaffolding.

Scaffolded:

- Full ArcGIS sync implementation.
- Production Qdrant embedding/search implementation.
- Durable Postgres conversation/feedback repository.
- Redis-backed state/rate-limit adapter.
- JWT/RBAC provider integration.
- Streaming response implementation.
