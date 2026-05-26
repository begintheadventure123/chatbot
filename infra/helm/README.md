# Helm Scaffold

This folder is reserved for a reusable chart. Keep runtime `Deployment` and scheduled `CronJob` as separate templates:

- `chatbot-api` Deployment: request-time runtime only.
- `dashboard-data-sync` CronJob: scheduled data ingestion and embedding rebuild.
- `eval-runner` Job: optional release/eval gate, not part of runtime traffic.

Do not add data-sync code to the runtime Deployment.
