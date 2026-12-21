"""Prototype consumer B: per-request rule interpretation, distinct local command names."""
class Consumer:
    def __init__(self, intent):
        self.rules = intent["rules"]

    def process(self, action, operation, facts):
        for clause in self.rules:
            if clause["action_ref"] != action or clause["ai_action"] != operation:
                continue
            predicate = clause["condition"]
            if predicate and facts.get(predicate["fact"]) is not predicate["equals"]:
                break
            if clause["decision"] == "prohibited":
                return "blocked", None
            if operation == "AIA-03":
                return "executed", "local-cue"
            if operation == "AIA-23":
                return "executed", "local-feedback-buffer"
            if operation == "AIA-11":
                return "executed", "local-solution"
            return "unsupported", None
        return "unresolved", None
