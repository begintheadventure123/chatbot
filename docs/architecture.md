# Architecture

This repo separates request-time chatbot runtime from scheduled/internal jobs.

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
  -> text + evidence + citations + UI actions + updated state
```

## Runtime Service

`backend/` is the Kubernetes Deployment boundary. It should contain only request-time chatbot logic.

The runtime service should not own scheduled sync jobs, benchmark jobs, or long-running data processing workflows.

## Jobs

`jobs/data_sync/` is the CronJob boundary for ArcGIS/dashboard data sync and embedding rebuilds.

`jobs/eval_runner/` is the release/eval gate boundary.

## Domain Boundary

`backend/domain/salw/` contains SALW-specific vocabulary, query understanding, and domain tools. Reusable runtime layers should not hardcode SALW concepts.
