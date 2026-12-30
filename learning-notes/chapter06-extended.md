# Chapter 06 - Extended Labs

## Date

2026-12-30

## B1 - PostgreSQL Persistent Checkpoint

- PostgreSQL: 18.4
- Database: ch06_checkpoint_lab
- LangGraph: 1.2.25
- langgraph-checkpoint: 4.3.2
- langgraph-checkpoint-postgres: 3.3.1
- psycopg: 3.3.9
- psycopg-pool: 3.3.4

### Validation

- PostgresSaver setup: PASS
- Process restart persistence: PASS
- Pending approval recovery: PASS
- Human approval resume: PASS
- Duplicate approval prevention: PASS

### PostgreSQL Checkpoint Records

- checkpoints: 5
- checkpoint_blobs: 1
- checkpoint_writes: 16

## B2 - LangSmith Tracing

- Project: advanced-rag-sangjae
- Region: APAC
- Run name: ch06-b2-synthetic
- Trace verification: PASS
- LLM API calls: 0
- Embedding API calls: 0
- Local UTF-8 validation: PASS
- Original trace contains Korean encoding corruption.

## C - Local Web End-to-End Integration

### Architecture

- Frontend: HTML, CSS, JavaScript
- Backend: FastAPI, Uvicorn
- Workflow: LangGraph
- Persistence: PostgreSQL PostgresSaver
- Human approval: interrupt and Command resume
- Server: 127.0.0.1:8016

### Validation

| Test | Result |
|---|---|
| Environment preflight | PASS |
| Backend setup | PASS |
| Frontend setup | PASS |
| Approval request creation | PASS |
| Server restart recovery | PASS |
| Human approval resume | PASS |
| Duplicate approval prevention | PASS |
| Human rejection | PASS |

### Approval Results

| Metric | Approved | Rejected |
|---|---|---|
| Status | ACTIVE | REJECTED |
| Simulated embedding calls | 1 | 0 |
| Simulated document writes | 1 | 0 |
| Checkpoints | 5 | 4 |

## Regression

- Dependency check: PASS
- Existing regression tests: 479/479 PASS
- External connection attempts during regression: 0

## Limitations

- Embedding and document storage are simulated.
- PostgreSQL checkpoint persistence is real.
- Web server is intended for local learning only.
- Authentication is not implemented.
- Teacher Reference T5 was skipped.
- keep_draft mutation survived.
- Corrected Korean trace was not resent.

## Final Status

B1: PASS
B2: PASS
C: PASS (8/8)
