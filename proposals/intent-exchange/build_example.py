"""Generate the synthetic teaching-intent fixture; not a model of good teaching."""
import json
from pathlib import Path

intent = {
    "contract_version": "0.1.0-proposal", "standard_version": "0.5.0-candidate",
    "id": "argumentation-with-feedback", "revision": 1,
    "context": "An argumentation lesson with work by a learner and feedback preparation by a teacher.",
    "actors": [{"id": "learner-a", "role": "learner"}, {"id": "teacher-a", "role": "teacher_professional"}],
    "goals": [{"id": "g1", "description": "Learner selects and justifies a claim."},
              {"id": "g2", "description": "Teacher evaluates suitability of feedback."}],
    "positions": [{"id": "stage-a", "source_model": "local-guided-practice", "source_label": "Guided practice"}],
    "actions": [
        {"id": "a1", "actor_ref": "learner-a", "goal_ref": "g1", "position_refs": ["stage-a"],
         "description": "Select and justify claim", "action_kind": "core_learning_action",
         "microstructure_refs": ["MS-ARG-04", "MS-ARG-07", "MS-ARG-14"]},
        {"id": "a2", "actor_ref": "teacher-a", "goal_ref": "g2", "position_refs": ["stage-a"],
         "description": "Evaluate proposed feedback", "action_kind": "core_human_action",
         "microstructure_refs": []}],
    "rules": [
        {"id": "r1", "action_ref": "a1", "ai_action": "AIA-03", "decision": "permitted",
         "condition": {"fact": "learner_attempted", "equals": True}, "basis": "Teacher's local design choice."},
        {"id": "r2", "action_ref": "a1", "ai_action": "AIA-11", "decision": "prohibited",
         "condition": None, "basis": "Learner must select and justify; AI cannot perform this action."},
        {"id": "r3", "action_ref": "a2", "ai_action": "AIA-23", "decision": "permitted",
         "condition": None, "basis": "Drafting feedback leaves evaluation with the teacher."},
        {"id": "r4", "action_ref": "a2", "ai_action": "AIA-20", "decision": "permitted",
         "condition": None, "basis": "Unimplemented simulation illustrates capability reporting."}],
}
if __name__ == "__main__":
    Path(__file__).with_name("example-intent.json").write_text(json.dumps(intent, indent=2) + "\n")
