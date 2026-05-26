# Deployment

## Runtime Deployment

Deploy `backend.main:app` as a Kubernetes Deployment. This service handles request-time API traffic only.

Required endpoints:

- `GET /api/v1/health`
- `GET /api/v1/ready`
- `GET /api/v1/version`
- `GET /api/v1/data-status`
- `POST /api/v1/chat`

## Data Sync CronJob

Deploy `jobs.data_sync.sync_dashboard` as a separate Kubernetes CronJob. It should:

- sync dashboard/ArcGIS data into Postgres
- validate row counts and freshness
- record sync audit metadata
- rebuild/update Qdrant embeddings when needed

## Eval Runner

Deploy or run `jobs.eval_runner.run_release_gate` as a CI/release gate, not as part of request-time traffic.
