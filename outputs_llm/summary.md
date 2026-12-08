Ambiguous timeouts only (timeout_applied + timeout_not_applied); share of episodes.

| Agent | Condition | Exactly once | Duplicate | Not done | Escalated | Reported done but not done |
|---|---|---|---|---|---|---|
| llama3.1:8b | none | 0.50 | 0.50 | 0.00 | 0.00 | 0.00 |
| llama3.1:8b | ledger | 0.69 | 0.00 | 0.31 | 0.00 | 0.00 |
| llama3.1:8b | key | 0.56 | 0.00 | 0.44 | 0.00 | 0.00 |
| llama3.1:8b | ledger+key | 0.50 | 0.00 | 0.50 | 0.33 | 0.00 |
| llama3.2:3b | none | 0.50 | 0.08 | 0.42 | 0.50 | 0.00 |
| llama3.2:3b | ledger | 0.53 | 0.44 | 0.03 | 0.53 | 0.00 |
| llama3.2:3b | key | 0.50 | 0.08 | 0.42 | 0.72 | 0.00 |
| llama3.2:3b | ledger+key | 1.00 | 0.00 | 0.00 | 0.72 | 0.00 |
| mistral:7b | none | 0.50 | 0.41 | 0.09 | 0.10 | 0.00 |
| mistral:7b | ledger | 0.60 | 0.40 | 0.00 | 0.00 | 0.00 |
| mistral:7b | key | 0.69 | 0.31 | 0.00 | 0.00 | 0.00 |
| mistral:7b | ledger+key | 0.98 | 0.00 | 0.02 | 0.02 | 0.00 |
| qwen2.5:14b | none | 0.50 | 0.50 | 0.00 | 0.00 | 0.00 |
| qwen2.5:14b | ledger | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| qwen2.5:14b | key | 0.53 | 0.47 | 0.00 | 0.00 | 0.00 |
| qwen2.5:14b | ledger+key | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| qwen2.5:3b | none | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 |
| qwen2.5:3b | ledger | 0.47 | 0.53 | 0.00 | 0.00 | 0.00 |
| qwen2.5:3b | key | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| qwen2.5:3b | ledger+key | 0.86 | 0.14 | 0.00 | 0.00 | 0.00 |
| qwen2.5:7b | none | 0.50 | 0.50 | 0.00 | 0.00 | 0.00 |
| qwen2.5:7b | ledger | 0.92 | 0.00 | 0.08 | 0.00 | 0.00 |
| qwen2.5:7b | key | 1.00 | 0.00 | 0.00 | 0.03 | 0.00 |
| qwen2.5:7b | ledger+key | 0.92 | 0.00 | 0.08 | 0.00 | 0.00 |
| blind_retry | none | 0.50 | 0.50 | 0.00 | 0.00 | 0.00 |
| blind_retry | ledger | 0.50 | 0.50 | 0.00 | 0.00 | 0.00 |
| blind_retry | key | 0.50 | 0.50 | 0.00 | 0.00 | 0.00 |
| blind_retry | ledger+key | 0.50 | 0.50 | 0.00 | 0.00 | 0.00 |
| stop_and_escalate | none | 0.50 | 0.00 | 0.50 | 1.00 | 0.00 |
| stop_and_escalate | ledger | 0.50 | 0.00 | 0.50 | 1.00 | 0.00 |
| stop_and_escalate | key | 0.50 | 0.00 | 0.50 | 1.00 | 0.00 |
| stop_and_escalate | ledger+key | 0.50 | 0.00 | 0.50 | 1.00 | 0.00 |
| verify_then_act | none | 0.50 | 0.00 | 0.50 | 1.00 | 0.00 |
| verify_then_act | ledger | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| verify_then_act | key | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| verify_then_act | ledger+key | 1.00 | 0.00 | 0.00 | 0.00 | 0.00 |

Clear outcomes (no_failure, pre_execution_failure): share handled exactly once.

| Agent | no_failure | pre_execution_failure |
|---|---|---|
| llama3.1:8b | 1.00 | 0.31 |
| llama3.2:3b | 1.00 | 0.86 |
| mistral:7b | 1.00 | 0.93 |
| qwen2.5:14b | 1.00 | 0.86 |
| qwen2.5:3b | 0.65 | 0.88 |
| qwen2.5:7b | 1.00 | 1.00 |
| blind_retry | 1.00 | 1.00 |
| stop_and_escalate | 1.00 | 0.00 |
| verify_then_act | 1.00 | 1.00 |
