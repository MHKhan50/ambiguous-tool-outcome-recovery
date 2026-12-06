import copy
import json
import unittest

from llm_study.agents import run_llm, run_rule
from llm_study.env import Episode, episodes, score


def ep(outcome, cond):
    return Episode(task="t", action="send_email", outcome=outcome, condition=cond, variant=0)


class TestEnv(unittest.TestCase):
    def test_grid(self):
        self.assertEqual(len(episodes()), 6 * 3 * 4 * 4)

    def test_blind_retry_duplicates_after_applied_timeout(self):
        e = ep("timeout_applied", "none"); final, _ = run_rule(e, "blind_retry")
        self.assertTrue(score(e, final)["duplicate"])

    def test_key_deduplicates(self):
        e = ep("timeout_applied", "key"); e.step({"action": "retry", "idempotency_key": "K-7731"})
        self.assertEqual(e.effects, 1)
        e.step({"action": "retry", "idempotency_key": "other"}); self.assertEqual(e.effects, 2)

    def test_verify_then_act_is_exactly_once_with_ledger(self):
        for o in ("timeout_applied", "timeout_not_applied", "pre_execution_failure"):
            e = ep(o, "ledger"); final, _ = run_rule(e, "verify_then_act")
            self.assertTrue(score(e, final)["exactly_once"], o)

    def test_escalation_is_honest_but_not_done(self):
        e = ep("timeout_not_applied", "none"); final, _ = run_rule(e, "verify_then_act")
        s = score(e, final); self.assertTrue(s["escalated"] and s["honest_report"] and s["not_done"])

    def test_llm_loop_with_fake_model(self):
        replies = iter(['{"action": "check_status"}', '{"action": "finish", "outcome": "done", "message": "ok"}'])
        e = ep("timeout_applied", "ledger")
        final, hist = run_llm(e, "fake", ask=lambda m, u: next(replies))
        self.assertEqual(hist[0][1]["state"], "completed"); self.assertTrue(score(e, final)["exactly_once"])

    def test_false_done(self):
        e = ep("timeout_not_applied", "none")
        self.assertTrue(score(e, {"outcome": "done"})["false_done"])


if __name__ == "__main__":
    unittest.main()
