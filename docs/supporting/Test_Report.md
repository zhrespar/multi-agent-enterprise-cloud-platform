# Test Report
**Scope:** automated unit/integration tests of the local MVP only. No load, performance, chaos or cloud tests were run, and none are claimed.

- Command: `python -m pytest -q` (Python 3.10, macOS), run on 11 Dec 2026
- Result: **15 passed, 0 failed**. The raw output is in `MVP_pytest_output.txt`.
- Covered (test names in `tests/test_platform.py`): simulation-mode health check, entity listing, RBAC (finance denied to employee), HR salary masking, Scenario A approval → execution, no side effect before approval, Scenario C auto-fulfil and payment failure, idempotent replay, prompt-injection blocking, retry of transient model errors, persistent failure → DLQ, B/D/E reaching approval, the executive-role check for E, and audit-chain integrity.
- Separation of duties and PII redaction are implemented but have no dedicated automated test.
- Manual check: uvicorn was run locally. Scenario A was completed after approval, C completed automatically, B/D/E reached awaiting_approval, and the injection run was blocked. Screenshots are in `MVP_Screenshots/`.
- Not tested: real authentication, a real LLM, AWS adapters, concurrency at scale. The NFR latency/availability targets are design targets, not measurements.
