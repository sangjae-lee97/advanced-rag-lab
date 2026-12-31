# Chapter 07-10 - Agent Engineering Quick Session

## Date

2026-12-31

## Environment

- Python: 3.12.10
- Execution mode: FIXTURE
- Model API calls in representative labs: 0
- Dependency check: PASS

## Chapter 07 - Agentic RAG

- Tool Schema: PASS
- Single query retrieval: PASS
- Composite query and adaptive retrieval: PASS
- Citation validation: PASS
- Fixed workflow comparison: PASS

### Findings

- Keyword Search and Hybrid Search tool contracts verified.
- Search results and final cited sources are managed separately.
- Insufficient evidence triggers additional retrieval.
- Invalid citations result in EVIDENCE_MISMATCH.
- Fixed workflow and Agentic RAG produced equivalent answers.
- Retrieval strategy and top-k changed together, so their individual effects were not isolated.

## Chapter 08 - Harness Engineering

- Retry and error classification: PASS
- Deadline enforcement: PASS
- Idempotency and Ledger: PASS
- Input Guardrail: PASS
- Human-in-the-loop: PASS

### Findings

- Transient errors recovered after one retry.
- Permanent errors terminated without retry.
- Expired deadline prevented tool execution.
- Duplicate requests did not increase publication count.
- Rejected approvals prevented publication.

## Chapter 09 - Multi-Agent and MCP

- Role and tool permissions: PASS
- Supervisor task delegation: PASS
- Sequential execution: PASS
- Parallel execution: PASS
- Partial failure handling: PASS

### CLI Performance

| Strategy | Calls | Latency (ms) |
|---|---:|---:|
| Sequential | 2 | 8.7255 |
| Parallel | 2 | 7.1973 |

- Parallel latency reduction in this trial: 17.5%
- Final answers and evidence IDs were identical.
- Partial failures blocked incomplete final answers.
- Individual execution results remained available.

## Chapter 10 - Integrated Service and AgentOps

- FastAPI local server: PASS
- Health check: PASS
- Web UI strategy comparison: PASS
- API access control: PASS
- Integrated evaluation: PASS

### Web Performance

| Strategy | Calls | Latency (ms) |
|---|---:|---:|
| Single Harness | 2 | 3.1097 |
| Multi Sequential | 2 | 2.0838 |
| Multi Parallel | 2 | 3.1246 |

### Evaluation

| Metric | Single | Sequential | Parallel |
|---|---|---|---|
| Answer correctness | 5/5 | 5/5 | 5/5 |
| Evidence correctness | 5/5 | 5/5 | 5/5 |
| Abstention correctness | 5/5 | 5/5 | 5/5 |
| Tool calls | 4 | 4 | 4 |

- Dataset: fixture-v1
- Evaluation combinations: 15/15 PASS
- Model API calls: 0
- API unit tests: 11/11 PASS

### Average Evaluation Latency

- Single: 3.200 ms
- Sequential: 1.168 ms
- Parallel: 1.305 ms

## Regression

- pip check: PASS
- Regression tests: 479/479 PASS
- Regression duration: 22.15 seconds

## Key Engineering Findings

- Adaptive execution does not automatically outperform fixed workflows.
- Retry and strategic replanning solve different problems.
- Checkpoints preserve execution state, while ledgers prevent duplicate effects.
- Multi-Agent execution requires explicit failure handling.
- Parallel execution does not guarantee lower latency.
- Harness improvements should be evaluated against measured failures and regression tests.

## Limitations

- Representative Quick Session labs only.
- Synthetic fixtures do not measure real-world LLM accuracy.
- No real LLM agents or remote MCP servers were used.
- Access control uses educational users and sessions.
- Web trace IDs were verified, but detailed evidence traces were not inspected in the UI.
- Performance measurements were not repeated sufficiently to establish statistical superiority.
- External connection attempts were not independently counted during the final regression.

## Final Status

- Chapter 07: PASS
- Chapter 08: PASS
- Chapter 09: PASS
- Chapter 10: PASS
- Regression: PASS
