"""Prototype consumer A: precompiled table of scoped policies and command handlers."""
class Consumer:
    def __init__(self, intent):
        self.table = {(x["action_ref"], x["ai_action"]): x for x in intent["rules"]}
        self.handlers = {"AIA-03": lambda: "hint-dispatched", "AIA-11": lambda: "answer-dispatched",
                         "AIA-23": lambda: "draft-dispatched"}

    def process(self, action, operation, facts):
        rule = self.table.get((action, operation))
        if rule is None:
            return "unresolved", None
        condition = rule["condition"]
        if condition is not None:
            if condition["fact"] not in facts:
                return "unresolved", None
            if facts[condition["fact"]] != condition["equals"]:
                return "unresolved", None
        if rule["decision"] == "prohibited":
            return "blocked", None
        if operation not in self.handlers:
            return "unsupported", None
        return "executed", self.handlers[operation]()
