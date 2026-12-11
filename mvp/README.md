# Local MVP — Multi-Agent Enterprise Platform (SIMULATION)

> This is a **local simulation** built to show the architecture's logic. It uses **no real LLM, no AWS resources and no real company data**. The agents are deterministic mocks, and all data is synthetic (seed `Random(26)`).

## Run
```bash
pip install -r requirements.txt
uvicorn app.main:app --port 8000
# open http://localhost:8000
```
Docker: `docker build -t mvp26 . && docker run -p 8000:8000 mvp26`

## Test
```bash
python -m pytest -q   # 15 tests
```

## What it shows
- 20 departments, 22 logical agents, and 13 UI views
- Scenarios A–E run end to end (orchestrator → agents → policy check → human approval → deterministic execution)
- Idempotency key + outbox, retries → DLQ, prompt-injection blocking, PII redaction
- RBAC through the `X-Role` / `X-User` demo headers (not real authentication), with separation of duties at approval
- A hash-chained audit log

## Cloud mapping
The adapters in `app/adapters.py` implement ports. On AWS: LocalStorage→S3, InMemoryQueue→SQS(+DLQ), LocalEventBus→EventBridge, MockModelProvider→Bedrock, SQLite→RDS PostgreSQL. These AWS adapters are **not implemented**.
