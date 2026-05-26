# Data Strategy

Structured data is the primary source of truth for factual/dashboard answers.

Use Postgres for:

- counts
- filters
- dashboard records
- incident details
- factual aggregations
- rankings and comparisons
- map-result scopes
- specific attribute-based questions

Use Qdrant/vector search for:

- exploratory questions
- narrative/headline retrieval
- loosely phrased examples
- context expansion
- semantic fallback

Rule: semantic/vector results must not override structured facts from Postgres.

If a user asks for a count or factual aggregation, the runtime must prefer structured evidence. Semantic retrieval can enrich the answer only after the structured fact has been established.
