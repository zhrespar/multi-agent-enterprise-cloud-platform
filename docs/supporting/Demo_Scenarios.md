# Demo Scenarios (local MVP)
Start the server (see 05_MVP_Source/README.md) and open http://localhost:8000.

| # | Steps | Expected result |
|---|---|---|
| A — New B2B customer | Workflow Management → Start "A". Approval Center → set the role to `sales_manager` and choose a user other than the requester → Approve | Proposal created → status awaiting_approval → completed after approval; audit entries are added |
| B — Product development | Start "B" | Stops at an approval gate (product/finance) |
| C — E-commerce order | Start "C" | Completes automatically (low risk) |
| D — Digital transformation | Start "D" | Waits for approval |
| E — Executive decision support | Start "E" | Waits for approval; the output is advisory only |
| Prompt injection | Workflow Management → "Try prompt-injection input" | The run is blocked by the security agent and logged |
| Separation of duties | Approve using the same user as the requester | Rejected (403); not covered by an automated test |
| Idempotency | Start the same request again with the same key | The same workflow is returned and no duplicate is created |
