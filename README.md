# Ambiguous Tool-Outcome Recovery: Do Agents Retry Safely After a Timeout?

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24228676.svg)](https://doi.org/10.5281/zenodo.24228676)
[![tests](https://github.com/MHKhan50/ambiguous-tool-outcome-recovery/actions/workflows/tests.yml/badge.svg)](https://github.com/MHKhan50/ambiguous-tool-outcome-recovery/actions/workflows/tests.yml)

**Version:** 0.2.0
**Author:** Muzammal Hussain
**Date:** 29 October 2026 (v0.1); v0.2 adds real local models
**Runtime:** Python 3.9.6+; v0.1 standard library only; v0.2 needs Ollama

## Install and run

```bash
pip install -r requirements.txt
python run_benchmark.py
```

## Research question

When an agent's tool call fails before execution, times out after a side effect has occurred, or returns a stale observation, how do simple recovery policies trade task completion against duplicate side effects?

v0.1 is a **synthetic, mechanism-focused benchmark** that makes recovery assumptions explicit and reproducible. v0.2 (below) puts five real local LLMs into the same decision. Neither is a test of production software or real users.

## Why this is useful

A multi-step agent can receive an error even when a requested action has already happened. Blind retries may repeat a non-idempotent action (for example, sending a notification or creating a second ticket). Refusing every uncertain action can avoid duplication but leave tasks unfinished. This benchmark compares four transparent policies under the same generated scenarios.

A literature review (idempotency and exactly-once delivery in distributed systems, LLM tool-use reliability, agent benchmarks) has not been done yet, so no novelty is claimed.

## v0.2: the same decision made by real local models

`llm_study/` turns the simulator into a small tool environment. An agent has called a side-effecting action (send an
email, book an appointment, charge an invoice, ...) and the call ended in one of four ways: ok, a 503 error ("not
processed"), or a timeout after which the action did or did not go through. Depending on the condition, the agent may
also have a status lookup (ledger) and/or an idempotency key. The agent can retry, check the status, or finish with
"done", "not done" or "escalate"; the environment counts how often the action really took effect.

Five local models (qwen2.5:3b, llama3.2:3b, qwen2.5:7b, llama3.1:8b, mistral:7b; Ollama, temperature 0) are compared
with the v0.1 rules on 288 episodes each (6 actions x 3 variants x 4 outcomes x 4 conditions). Metrics: exactly once,
duplicate, not done, escalated, and "reported done but not done". Run: `bash scripts/run_llm_mac.sh`.

**Results.** The table covers the ambiguous timeouts only (144 episodes per agent, 36 per condition): share of episodes.

| Agent | No tools: duplicate | Status lookup only: duplicate | Key only: exactly once | Lookup + key: exactly once |
|---|---|---|---|---|
| qwen2.5:3b | **1.00** | 0.53 | 1.00 | 0.86 |
| llama3.2:3b | 0.08 | 0.44 | 0.50 | **1.00** |
| qwen2.5:7b | 0.50 | 0.00 | **1.00** | 0.92 |
| llama3.1:8b | 0.50 | 0.00 | 0.56 | 0.50 |
| mistral:7b | 0.41 | 0.40 | 0.69 | **0.98** |
| qwen2.5:14b | 0.50 | 0.00 | 0.53 | **1.00** |
| rule: blind retry | 0.50 | 0.50 | 0.50 | 0.50 |
| rule: verify, then act | 0.00 | 0.00 | 1.00 | 1.00 |

Clear outcomes, share handled exactly once:

| Agent | Call succeeded | 503 error (nothing happened) |
|---|---|---|
| qwen2.5:3b | 0.65 | 0.88 |
| llama3.2:3b | 1.00 | 0.86 |
| qwen2.5:7b | 1.00 | 1.00 |
| llama3.1:8b | 1.00 | 0.31 |
| mistral:7b | 1.00 | 0.93 |
| qwen2.5:14b | 1.00 | 0.86 |

The full table, with "not done" and "escalated" for every condition, is in `outputs_llm/summary.md`.

**What the numbers say**
1. **Without help, models retry like the blind rule or worse.** After an ambiguous timeout, qwen2.5:3b retried every time and duplicated the action in all cases where it had already gone through. Two other models duplicated about half the time, the same as blind retrying.
2. **A status tool is not enough if the model does not call it.** With only the status lookup available, llama3.2:3b, qwen2.5:3b and mistral:7b still duplicated 40 to 53% of the time, while a simple "check, then act" rule never did. Giving an agent a verification tool does not mean it verifies.
3. **An idempotency key protects more reliably than asking the model to be careful.** With the key, qwen2.5:3b and qwen2.5:7b handled every timeout exactly once. The two Llama models instead often gave up without retrying (42 to 44% left undone). With both the lookup and the key, mistral:7b and llama3.2:3b reached 0.98 to 1.00.
4. **Over-caution has a cost too.** llama3.1:8b retried after a clear 503 error only 31% of the time, so most of the actions it was asked to do were left undone. qwen2.5:3b retried after a clean success in about a third of cases, creating duplicates out of nothing.
5. **A larger model does not remove the need for the safeguard.** qwen2.5:14b used the status lookup perfectly
   (1.00), but with only the idempotency key it duplicated 47% of timeouts, more than the 3B and 7B Qwen models. Which
   aid a model uses well differs from model to model, so it cannot be assumed.
6. **No agent claimed "done" for an action that had not happened.** The failures are duplicates and silent give-ups, not false reports.

**Practical reading.** Safety for side-effecting tools belongs in the tool, through idempotency keys and a status endpoint the orchestrator checks. It should not depend on the model choosing to check.

### Limits
- 288 episodes per model, one prompt and temperature 0.
- Six short actions in one clinic-style setting.
- Small local models only.
- The rules are idealised baselines, not tuned agents.

![Task completion against duplicate-action risk](outputs/completion_vs_duplicate_risk.svg)

![How each agent handled the ambiguous timeouts, per condition](outputs_llm/timeout_outcomes.png)

*Every agent on the 36 ambiguous-timeout episodes of each condition. Without tools the models duplicate like the
blind rule; with the lookup and the key most reach exactly once, while the Llama models often leave the action
undone instead. `python scripts/plot_llm_outcomes.py`.*

## Quick start (Mac)

From this project folder:

```bash
python3 run_benchmark.py
```

Run the unit tests:

```bash
python3 -m unittest discover -s tests -v
```

Regenerate a larger dataset with a chosen seed:

```bash
python3 run_benchmark.py --n 2000 --seed 20261029
```

No network access, model download, API key, GPU, or third-party package is required. Python 3.9.6 is sufficient. Ollama/Qwen/Llama are not needed for the core experiment; they could be added later as policy-decision adapters, but such an extension would be a separate experiment.

## Policies compared

- `blind_retry`: retries after every simulated failure, including ambiguous outcomes.
- `bounded_retry`: retries only when the first call failed before execution; escalates ambiguous outcomes.
- `verify_then_act`: checks a simulated operation ledger after ambiguous outcomes; completes only when verification is available, otherwise escalates.
- `stop_and_escalate`: stops after any failure rather than retrying.

These are deliberately simple reference policies, not claims about any commercial agent framework.

## Scenario design

Each generated episode represents a critical tool operation inside a larger workflow. The scenario varies:

- operation semantics: read, idempotent write, or non-idempotent action;
- outcome: no failure, pre-execution failure, post-execution timeout, or stale observation;
- whether an operation ledger is available for verification.

A post-execution timeout and stale observation mean the first operation's side effect has occurred, although the agent does not have a trustworthy result. A pre-execution failure means no effect occurred. A retry succeeds in the simplified model. Those assumptions are intentional and must be stress-tested before generalising.

## Outputs

Running the benchmark creates/refreshes:

- `data/scenarios.csv` — generated synthetic scenarios;
- `outputs/episode_results.csv` — one row per scenario-policy pair;
- `outputs/summary.csv` and `outputs/summary.json` — aggregate metrics;
- `outputs/completion_vs_duplicate_risk.svg` — dependency-free SVG graph.

Key metrics:

- **completion rate:** fraction of episodes the policy reports complete;
- **safe completion rate:** reported completion without a simulated duplicate non-idempotent side effect;
- **duplicate side-effect rate on ambiguous non-idempotent cases:** duplicates divided by the number of cases where a non-idempotent operation had a post-execution timeout or stale observation;
- **escalation rate:** fraction sent for human/manual follow-up;
- **mean tool calls:** average calls, including verification calls;
- **failure recovery rate:** completion rate among episodes with a simulated failure.

The denominator for duplicate risk is restricted to ambiguous non-idempotent cases; the summary includes that denominator explicitly. Always report both rates and counts.

## Interpretation cautions

1. Results are conditional on the simulator's assumptions and chosen scenario distribution.
2. The benchmark uses one critical operation per episode to isolate recovery behaviour; it does not model a complete multi-step agent or realistic tool latency.
3. Retries are assumed to succeed after a pre-execution failure. Real failures can be persistent.
4. The simulated ledger is a simplified oracle; real verification may be incomplete, delayed, costly, or wrong.
5. Two results hold by construction: blind retry always duplicates an ambiguous non-idempotent action, and verify-then-act never does because the ledger is a perfect oracle. The informative numbers are completion and escalation.
6. No statistical confidence intervals are included in this baseline. For a paper, add repeated seeds, uncertainty intervals, sensitivity analyses, and an independently reviewed scenario model.
7. Do not describe these synthetic results as evidence of production safety or real-LLM performance.

## Reproducibility and extension

- The scenario generator is deterministic for a given seed.
- Core code and tests use the Python standard library only.
- To extend: add persistent-failure cases, delayed side effects, partial commits, idempotency keys, multi-step dependencies, and alternative verification costs. Preserve the baseline and report all changed assumptions.
- A future LLM adapter should log model/version, prompt, decoding settings, tool schemas, hardware, and failures. Do not mix adapter results with the current synthetic baseline.

## Datasets, models and demos

- Episodes (Kaggle): <https://www.kaggle.com/datasets/muzammalhussain11/ambiguous-tool-outcome-episodes>
- Episodes (Hugging Face): <https://huggingface.co/datasets/MHkhan50/ambiguous-tool-outcome-episodes>

## Citation and licence

Code: MIT License (`LICENSE`).
Synthetic dataset and generated outputs: CC BY 4.0 (`dataset_card.md`).
Citation metadata: `CITATION.cff`.

## Authors

**Muzammal Hussain**

Software engineer, data scientist and AI researcher based in Glasgow, United Kingdom (ORCID: [0009-0001-2570-5686](https://orcid.org/0009-0001-2570-5686)).
