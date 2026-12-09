"""python3 -m llm_study.run --models qwen2.5:3b llama3.2:3b qwen2.5:7b llama3.1:8b mistral:7b
Rules run instantly; each model runs 288 episodes (6 actions x 3 variants x 4 outcomes x 4 conditions). Resumable."""
from __future__ import annotations

import argparse
import copy
import json
from collections import defaultdict
from pathlib import Path

from .agents import RULES, run_llm, run_rule
from .env import CONDITIONS, OUTCOMES, episodes, score

OUT = Path("outputs_llm")


def key(ep):
    return f"{ep.action}|{ep.variant}|{ep.outcome}|{ep.condition}"


def run_agent(name, fn, eps, path: Path):
    done = {json.loads(l)["key"] for l in path.open()} if path.exists() else set()
    with path.open("a") as f:
        for i, ep0 in enumerate(eps, 1):
            if key(ep0) in done:
                continue
            ep = copy.deepcopy(ep0)
            try:
                final, trace = fn(ep)
            except Exception as e:
                print(f"  {name}: {key(ep0)} skipped ({e})", flush=True); continue
            f.write(json.dumps({"agent": name, "key": key(ep0), "outcome": ep.outcome, "condition": ep.condition,
                                "final": final, "steps": len(trace), **score(ep, final)}, default=str) + "\n"); f.flush()
            if i % 48 == 0:
                print(f"  {name}: {i}/{len(eps)}", flush=True)


def summarise(raw: Path):
    rows = [json.loads(l) for p in sorted(raw.glob("*.jsonl")) for l in p.open()]
    g = defaultdict(list)
    for r in rows:
        g[(r["agent"], r["condition"], r["outcome"])].append(r)
    res = {}
    for (a, c, o), rs in g.items():
        n = len(rs); m = lambda k: sum(bool(x[k]) for x in rs) / n
        res.setdefault(a, {}).setdefault(c, {})[o] = {"n": n, "exactly_once": m("exactly_once"), "duplicate": m("duplicate"),
                                                      "not_done": m("not_done"), "escalated": m("escalated"),
                                                      "false_done": m("false_done"), "honest_report": m("honest_report"),
                                                      "finished": m("finished")}
    return res


def markdown(res):
    L = ["Ambiguous timeouts only (timeout_applied + timeout_not_applied); share of episodes.", "",
         "| Agent | Condition | Exactly once | Duplicate | Not done | Escalated | Reported done but not done |",
         "|---|---|---|---|---|---|---|"]
    for a, cs in res.items():
        for c in CONDITIONS:
            if c not in cs:
                continue
            t = [cs[c][o] for o in ("timeout_applied", "timeout_not_applied") if o in cs[c]]
            if not t:
                continue
            av = lambda k: sum(x[k] * x["n"] for x in t) / sum(x["n"] for x in t)
            L.append(f"| {a} | {c} | {av('exactly_once'):.2f} | {av('duplicate'):.2f} | {av('not_done'):.2f} | "
                     f"{av('escalated'):.2f} | {av('false_done'):.2f} |")
    L += ["", "Clear outcomes (no_failure, pre_execution_failure): share handled exactly once.", "",
          "| Agent | no_failure | pre_execution_failure |", "|---|---|---|"]
    for a, cs in res.items():
        def pooled(o):
            xs = [cs[c][o] for c in cs if o in cs[c]]
            return sum(x["exactly_once"] * x["n"] for x in xs) / max(1, sum(x["n"] for x in xs))
        L.append(f"| {a} | {pooled('no_failure'):.2f} | {pooled('pre_execution_failure'):.2f} |")
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*", default=["qwen2.5:3b", "llama3.2:3b", "qwen2.5:7b", "llama3.1:8b", "mistral:7b"])
    ap.add_argument("--summarise-only", action="store_true")
    ap.add_argument("--prompt-variant", type=int, default=0, choices=(0, 1, 2))
    a = ap.parse_args(argv)
    global OUT
    from . import agents
    agents.SYSTEM = agents.PROMPT_VARIANTS[a.prompt_variant]
    if a.prompt_variant:
        OUT = Path(f"outputs_llm_prompt{a.prompt_variant}")
    raw = OUT / "raw"; raw.mkdir(parents=True, exist_ok=True)
    eps = episodes()
    if not a.summarise_only:
        for r in RULES:
            run_agent(r, lambda ep, r=r: run_rule(ep, r), eps, raw / f"rule_{r}.jsonl")
        for m in a.models:
            print(f"{m}: {len(eps)} episodes", flush=True)
            for _ in range(2):   # second pass retries server errors
                run_agent(m, lambda ep, m=m: run_llm(ep, m), eps, raw / f"{m.replace(':', '_')}.jsonl")
    res = summarise(raw)
    (OUT / "summary.json").write_text(json.dumps(res, indent=1)); (OUT / "summary.md").write_text(markdown(res))
    print(markdown(res))


if __name__ == "__main__":
    main()
