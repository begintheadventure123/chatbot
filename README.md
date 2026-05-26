# Standard Chatbot Application

This repo is a production-oriented chatbot baseline extracted from the SALW dashboard chatbot work.

It is designed for dashboard/analytics chatbots where structured data is the source of truth and semantic/vector retrieval is an auxiliary evidence layer.

## Architecture Summary

Runtime flow:

```text
User message
-> API Gateway
-> Session & Conversation State
-> Context Resolver
-> Scope & Policy Gate
-> Intent Planner
-> Tool Executor
-> Evidence Builder
-> Answer Generator
-> Verifier
-> Response Composer
-> text + citations/evidence + UI actions + updated state
```

## Repository Layout

```text
backend/
  api/                         FastAPI routes, middleware, dependency wiring
  agent/
    orchestration/             request-time runtime coordinator
    context/                   follow-up/context resolution
    policy/                    scope/RBAC/guardrails
    planning/                  route and intent planning
    tools/                     allowlisted tool execution
    evidence/                  evidence bundle construction
    answering/                 deterministic-first answer generation
    verification/              answer quality checks
    response/                  response and UI-action composition
    state/                     conversation state abstraction
  data/
    postgres/                  structured source-of-truth access
    qdrant/                    semantic/vector access
    redis/                     cache/rate-limit/session adapters
  domain/salw/                 SALW-specific implementation
  integrations/                ArcGIS, LLM, observability adapters
jobs/
  data_sync/                   standalone data-sync CronJob boundary
  eval_runner/                 eval/benchmark release-gate boundary
frontend/                      reusable chat UI shell
db/migrations/                 schema and migration SQL
infra/                         Kubernetes/Helm scaffolding
docs/                          architecture and operating docs
tests/                         unit/integration test structure
evals/                         regression case structure
```

## Data Strategy

Postgres is authoritative for factual/dashboard answers:

- counts
- filtered records
- factual aggregations
- rankings
- comparisons
- latest records
- map-result scopes

Qdrant/vector search is auxiliary:

- exploratory questions
- narrative examples
- loosely phrased questions
- contextual retrieval
- semantic fallback

Semantic/vector results must not override structured facts from Postgres.

## Local Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
make run
```

API:

```bash
curl http://localhost:4000/api/v1/health
```

Chat:

```bash
curl -X POST http://localhost:4000/api/v1/chat \
  -H 'content-type: application/json' \
  -d '{"session_id":"demo","messages":[{"role":"user","content":"Hi"}],"metadata":{"language":"en"}}'
```

## Quality Gates

```bash
make lint
make typecheck
make test
make eval
```

## Deployment Boundaries

- Runtime API: Kubernetes Deployment running `backend.main:app`.
- Data sync: Kubernetes CronJob running `python -m jobs.data_sync.sync_dashboard`.
- Eval runner: CI/release job running `python -m jobs.eval_runner.run_release_gate`.

Do not mix data-sync or benchmark jobs into the request-time runtime service.

## Current Status

Implemented baseline:

- Layered runtime architecture.
- FastAPI chat and operational endpoints.
- Chitchat/out-of-scope guardrails.
- Structured-data-first route/planning.
- Tool allowlist and response UI-action contract.
- Docker/Kubernetes scaffolding.
- Reusable frontend chat shell.
- Initial tests and docs.

Scaffolded for production completion:

- Full ArcGIS sync.
- Full Qdrant embedding/search implementation.
- Durable Postgres conversation and feedback logs.
- Redis-backed state/rate-limit storage.
- JWT/OIDC provider integration.
- Streaming responses.
- LangSmith/OpenTelemetry tracing adapter.
