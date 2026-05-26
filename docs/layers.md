# Layers

- `backend/api`: FastAPI request handlers and middleware only.
- `backend/agent/orchestration`: runtime flow coordinator.
- `backend/agent/context`: follow-up and state context resolution.
- `backend/agent/policy`: RBAC, scope checks, and guardrails.
- `backend/agent/planning`: route and intent planning.
- `backend/agent/tools`: allowlisted tool execution.
- `backend/agent/evidence`: converts tool output into grounded evidence.
- `backend/agent/answering`: deterministic-first answer generation.
- `backend/agent/verification`: answer quality and safety checks.
- `backend/agent/response`: UI action and response composition.
- `backend/data`: Postgres, Qdrant, Redis adapters.
- `backend/integrations`: external services such as ArcGIS, LLM provider, observability.
- `jobs`: scheduled/internal job boundaries.
- `frontend`: reusable chatbot UI shell and integration hooks.
- `evals`: release-readiness and regression cases.
- `infra`: Kubernetes/Helm scaffolding.
