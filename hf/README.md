---
license: cc-by-4.0
language: [en]
tags: [agents, tool-use, retries, idempotency, local-llm, reliability, evaluation]
pretty_name: Ambiguous Tool-Outcome Recovery - Local LLM Episodes
size_categories: [1K<n<10K]
---
# Ambiguous Tool-Outcome Recovery: Local LLM Episodes

2,304 episodes (288 per agent) in which five local models (qwen2.5:3b/7b, llama3.2:3b, llama3.1:8b, mistral:7b; Ollama,
temperature 0) decide what to do after a side-effecting tool call. The first call returns one of four results:
- success;
- a clear 503 error;
- a timeout after the action happened;
- a timeout before it happened.

There are 4 recovery aids:
- **none**
- **ledger:** a status lookup
- **key:** an idempotency key
- **ledger+key:** both

Three fixed rules (blind retry, stop and escalate, verify then act) are included for comparison.

**Code and full write-up:** https://github.com/MHKhan50/ambiguous-tool-outcome-recovery

## Files
- `replies/<agent>.jsonl`: one line per episode. Fields:
  - `key`: action|variant|outcome|condition
  - `final`: the agent's final message
  - `steps`
  - the scores `exactly_once`, `duplicate`, `not_done`, `escalated`, `false_done` and `honest_report`
- `summary.json`, `summary.md`: shares per agent, condition and outcome.

## Key result
- Without help, models retried after an ambiguous timeout like a blind retry policy; qwen2.5:3b duplicated every
  action that had already gone through.
- A status lookup alone did not prevent duplicates (40-53% for three models), because models often did not call it.
- An idempotency key prevented them for the Qwen models.
- No model reported an action as done when it was not.

## Licence
CC BY 4.0. Synthetic episodes and model outputs produced by Muzammal Hussain.
