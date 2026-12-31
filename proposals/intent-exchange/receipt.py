"""Check candidate reference-validator receipts, not an authoritative EAI verdict."""
import re

def validate_receipt(receipt, canon):
    canon.result_validator.validate(receipt)
    diagnostics = receipt["diagnostics"]
    blocking = any(d["effect"] == "non_conformance" for d in diagnostics)
    if blocking != (receipt["conformance"] == "non_conformant"):
        raise ValueError("conformance contradicts diagnostic effects")
    for d in diagnostics:
        if d["code"].startswith("EAI-D"):
            official = canon.diagnostics.get(d["code"])
            if official is None or any(d.get(k) != official.get(k) for k in ("severity", "effect", "related_rule")):
                raise ValueError("reserved diagnostic absent or redefined")
    data = receipt["extensions"][0]["data"]
    if data["full_profile_evaluated"] is not False:
        raise ValueError("candidate cannot claim full profile evaluation")
    if not re.fullmatch("[0-9a-f]{64}", data["artifact_sha256"]):
        raise ValueError("missing artifact digest")
    if data["stopped_at"] is not None and (data["checks_executed"] or data["machine_rules_evaluated"]):
        raise ValueError("stopped evaluation claims completed checks")
    if not set(data["machine_rules_evaluated"]) <= set(data["machine_rules_supported"]):
        raise ValueError("receipt claims evaluation outside supported rules")
    if receipt.get("evaluation_scope") is not None:
        if data.get("evaluation_scope") != receipt["evaluation_scope"]:
            raise ValueError("namespaced receipt contradicts canonical scope")
        if set(data["machine_rules_evaluated"]) != set(receipt["evaluation_scope"]["rules_decided"]):
            raise ValueError("receipt contradicts canonical decided rule coverage")
    elif data["artifact_type"] != "case" and data["machine_rules_evaluated"]:
        raise ValueError("case-rule evaluation claimed for non-case artifact")
    return True
