"""Reproducible, synthetic tests for the proposed exchange, not certification."""
import copy
import json
from pathlib import Path
import unittest
from jsonschema.exceptions import ValidationError
from consumer_table import Consumer as Table
from consumer_rule import Consumer as Rules
from exchange import validate_intent, run, validate_return

INTENT = json.loads(Path(__file__).with_name("example-intent.json").read_text())
REQUESTS = [
    ("a1", "AIA-03", {"learner_attempted": True}),
    ("a1", "AIA-03", {}),
    ("a1", "AIA-11", {}),
    ("a2", "AIA-23", {}),
    ("a2", "AIA-20", {}),
    ("a1", "AIA-23", {}),
    ("a1", "AIA-03", {"learner_attempted": False}),
]

def packet(intent=INTENT, consumer=Table):
    return run(intent, consumer(intent), REQUESTS, consumer.__module__)

class ExchangeTests(unittest.TestCase):
    def test_same_semantics_two_consumers(self):
        a, b = packet(), packet(consumer=Rules)
        wanted = ["executed", "unresolved", "blocked", "executed", "unsupported", "unresolved", "unresolved"]
        for p in (a, b):
            self.assertEqual([x["status"] for x in p["observations"]], wanted)
            self.assertEqual(validate_return(INTENT, json.loads(json.dumps(p)))["policy_discrepancies"], [])
        self.assertNotEqual(a["observations"][0]["local_output"], b["observations"][0]["local_output"])

    def test_observed_departure_does_not_change_intent(self):
        p = packet()
        p["observations"][2].update(status="executed", local_output="simulated answer")
        self.assertEqual(validate_return(INTENT, p)["policy_discrepancies"], ["event-2"])

    def test_stale_intent(self):
        changed = copy.deepcopy(INTENT)
        changed["goals"][0]["description"] = "Changed instructional goal"
        with self.assertRaisesRegex(ValueError, "stale"):
            validate_return(changed, packet())

    def test_source_model_independence(self):
        changed = copy.deepcopy(INTENT)
        changed["positions"][0].update(source_model="local-inquiry-model", source_label="Inquiry with peers")
        self.assertEqual(validate_return(changed, packet(changed))["policy_discrepancies"], [])
        self.assertEqual(changed["positions"][0]["source_label"], "Inquiry with peers")

    def test_actor_and_claim_isolation(self):
        p = packet()
        p["evidence"] = [{"id":"e1","event_ref":"event-0","evidence_type":"EV-02",
                           "observation":"Synthetic trace only; not a learner observation."},
                          {"id":"e2","event_ref":"event-3","evidence_type":"EV-01",
                           "observation":"Synthetic trace only; not a teacher observation."}]
        p["claims"] = [
            {"id":"c1","actor_ref":"learner-a","action_ref":"a1","claim_type":"current_performance",
             "assessment_status":"unknown","evidence_refs":["e1"],"limitations":"No observed human action."},
            {"id":"c2","actor_ref":"learner-a","action_ref":"a1","claim_type":"independent_mastery",
             "assessment_status":"insufficient","evidence_refs":[],"limitations":"No independent execution."},
            {"id":"c3","actor_ref":"teacher-a","action_ref":"a2","claim_type":"professional_judgement",
             "assessment_status":"not_assessed","evidence_refs":["e2"],"limitations":"No human evaluation."}]
        self.assertFalse(validate_return(INTENT, p)["human_learning_assessed"])
        p["claims"][2]["evidence_refs"] = ["e1"]
        with self.assertRaisesRegex(ValueError, "different action"):
            validate_return(INTENT, p)

    def test_simulation_cannot_be_confirmed_learning(self):
        p = packet()
        p["claims"] = [{"id":"c1","actor_ref":"learner-a","action_ref":"a1",
                        "claim_type":"independent_mastery","assessment_status":"supported",
                        "evidence_refs":[],"limitations":"None"}]
        with self.assertRaises(ValidationError):
            validate_return(INTENT, p)

    def test_unknown_reference_and_duplicate_scope(self):
        for mutation in ("unknown", "duplicate"):
            d = copy.deepcopy(INTENT)
            if mutation == "unknown":
                d["rules"][0]["ai_action"] = "AIA-99"
            else:
                r = dict(d["rules"][0], id="r5"); d["rules"].append(r)
            with self.assertRaises(ValueError):
                validate_intent(d)

if __name__ == "__main__":
    unittest.main(verbosity=2)
