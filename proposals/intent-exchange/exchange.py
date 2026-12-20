"""Proposal validator for design and synthetic return packets; no educational verdict."""
import hashlib
import json
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
def schema(name):
    return Draft202012Validator(json.loads((HERE / f"{name}.schema.json").read_text()))

def digest(intent):
    # Version 0.1 proposal canonicalisation is explicitly this restricted JSON encoding.
    return hashlib.sha256(json.dumps(intent, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()

def index(items):
    result = {x["id"]: x for x in items}
    if len(result) != len(items):
        raise ValueError("duplicate identifier")
    return result

def require(test, message):
    if not test:
        raise ValueError(message)

def validate_intent(intent):
    schema("intent").validate(intent)
    actors, goals, positions, actions, rules = (index(intent[k]) for k in
        ("actors", "goals", "positions", "actions", "rules"))
    canonical = yaml.safe_load((ROOT / "standard/ai-actions.yaml").read_text())
    ai = {a["id"] for a in canonical["ai_actions"]} - {"AIA-00"}
    micro = {m["id"] for p in (ROOT / "registries/microstructures").glob("*.yaml")
             for m in yaml.safe_load(p.read_text())["microstructures"]}
    for a in actions.values():
        require(a["actor_ref"] in actors and a["goal_ref"] in goals and
                set(a["position_refs"]) <= positions.keys(), "unresolved action scope")
        require(set(a["microstructure_refs"]) <= micro, "unresolved microstructure")
        require(a["action_kind"] != "core_learning_action" or
                actors[a["actor_ref"]]["role"] == "learner", "learning action requires learner")
    scopes = set()
    for r in rules.values():
        scope = (r["action_ref"], r["ai_action"])
        require(scope[0] in actions and scope[1] in ai, "unresolved rule scope")
        require(scope not in scopes, "multiple rules for one action and AI operation: precedence undefined")
        scopes.add(scope)
    return actions

def expected(intent, action, operation, facts):
    for r in intent["rules"]:
        if (r["action_ref"], r["ai_action"]) == (action, operation):
            c = r["condition"]
            if c is not None and facts.get(c["fact"]) is not c["equals"]:
                return "unresolved"
            return r["decision"]
    return "unresolved"

def run(intent, consumer, requests, consumer_id):
    actions = validate_intent(intent)
    observations = []
    for i, (action, operation, facts) in enumerate(requests):
        require(action in actions, "unknown action request")
        status, local_output = consumer.process(action, operation, facts)
        observations.append({"id": f"event-{i}", "action_ref": action,
                             "ai_action": operation, "facts": facts, "status": status,
                             "local_output": local_output})
    return {"contract_version": intent["contract_version"], "intent_id": intent["id"],
            "intent_revision": intent["revision"], "intent_sha256": digest(intent),
            "consumer_id": consumer_id, "observation_origin": "synthetic",
            "observations": observations, "evidence": [], "claims": []}

def validate_return(intent, packet):
    actions = validate_intent(intent)
    schema("return").validate(packet)
    require(packet["intent_id"] == intent["id"] and packet["intent_revision"] == intent["revision"]
            and packet["intent_sha256"] == digest(intent), "stale or different teaching intent")
    events, evidence, claims = (index(packet[k]) for k in ("observations", "evidence", "claims"))
    canonical_ai = {a["id"] for a in yaml.safe_load((ROOT / "standard/ai-actions.yaml").read_text())["ai_actions"]} - {"AIA-00"}
    canonical_ev = {a["id"] for a in yaml.safe_load((ROOT / "standard/evidence-types.yaml").read_text())["evidence_types"]}
    violations = []
    for e in events.values():
        require(e["action_ref"] in actions and e["ai_action"] in canonical_ai, "unresolved observation scope")
        policy = expected(intent, e["action_ref"], e["ai_action"], e["facts"])
        allowed_status = {"permitted": {"executed", "unsupported"}, "prohibited": {"blocked"},
                          "unresolved": {"unresolved"}}[policy]
        if e["status"] not in allowed_status:
            violations.append(e["id"])
        require((e["local_output"] is not None) == (e["status"] == "executed"), "output/status contradiction")
    for e in evidence.values():
        require(e["event_ref"] in events and e["evidence_type"] in canonical_ev, "unresolved evidence")
    for c in claims.values():
        require(c["action_ref"] in actions and c["actor_ref"] == actions[c["action_ref"]]["actor_ref"],
                "claim actor/action mismatch")
        require(set(c["evidence_refs"]) <= evidence.keys(), "unresolved claim evidence")
        require(all(events[evidence[ref]["event_ref"]]["action_ref"] == c["action_ref"]
                    for ref in c["evidence_refs"]), "claim evidence from different action")
        # No supported human-learning judgement is produced by a synthetic runtime trace.
        require(c["assessment_status"] in {"not_assessed", "insufficient", "unknown"},
                "synthetic execution is not human performance evidence")
    return {"intent_sha256": digest(intent), "policy_discrepancies": violations,
            "human_learning_assessed": False, "full_profile_evaluated": False}
