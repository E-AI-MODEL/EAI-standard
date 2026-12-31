#!/usr/bin/env python3
"""Check the draft applicability annotation against the canonical rules and profiles.

Fails when the draft does not list every canonical rule exactly once, uses an
unknown artifact type, names a profile requirement that does not exist, leaves
a profile requirement covered neither by a rule nor by
profile_requirements_without_rule, or names a declaration field that the
candidate implementation declaration does not have.
"""
from __future__ import annotations

import json
import sys
import subprocess
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DRAFT = Path(__file__).resolve().parent / "applicability-draft.yaml"
DECLARATION = ROOT / "proposals/intent-exchange/implementation-declaration.schema.json"
PROFILE_LISTS = ("requires", "prohibitions", "constraints")


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def main() -> int:
    draft = load(DRAFT)
    # This proposal remains historical. Compare its original envelope to the
    # source it was prepared against, rather than silently updating the draft.
    pinned = json.loads((ROOT / "schema-snapshots.json").read_text(encoding="utf-8")).get(draft["standard_version"])
    def source(path):
        if pinned:
            return yaml.safe_load(subprocess.check_output(["git", "show", f"{pinned}:{path}"], cwd=ROOT, text=True))
        return load(ROOT / path)
    rules = [r["id"] for r in source("standard/rules.yaml")["normative_rules"]]
    profiles = source("standard/conformance-profiles.yaml")["profiles"]
    profile_ids = {p["id"] for p in profiles}
    keys = {f"{p['id']}:{k}" for p in profiles for lst in PROFILE_LISTS for k in p.get(lst) or []}
    # Inclusion keys such as all_CP-01_requirements or CP-01 refer to other profiles, not to checks.
    structural = {k for k in keys
                  if k.split(":", 1)[1].startswith("all_CP-") or k.split(":", 1)[1] in profile_ids}
    types = set(draft["artifact_types"])
    errors = []

    counts = Counter(r["id"] for r in draft["rules"])
    for rule in rules:
        if counts[rule] != 1:
            errors.append(f"{rule} listed {counts[rule]} times (expected exactly once)")
    for rule in counts.keys() - set(rules):
        errors.append(f"{rule} is not a canonical rule")

    used = set()
    for entry in draft["rules"]:
        rid = entry["id"]
        if not entry.get("applies_to"):
            errors.append(f"{rid}: applies_to is empty")
        for t in entry.get("applies_to") or []:
            if t not in types:
                errors.append(f"{rid}: unknown artifact type {t}")
        for k in entry.get("profile_checks") or []:
            if k not in keys:
                errors.append(f"{rid}: unknown profile requirement {k}")
            used.add(k)
        if entry.get("confidence") not in ("clear", "uncertain"):
            errors.append(f"{rid}: confidence must be clear or uncertain")
        if entry.get("confidence") == "uncertain" and not entry.get("note"):
            errors.append(f"{rid}: an uncertain entry needs a note")

    declaration_fields = set(json.loads(DECLARATION.read_text(encoding="utf-8"))["properties"])
    without_rule = set()
    for item in draft.get("profile_requirements_without_rule") or []:
        key = item["key"]
        if key not in keys:
            errors.append(f"profile_requirements_without_rule: unknown profile requirement {key}")
        if key in used:
            errors.append(f"{key} is listed as without rule but a rule also checks it")
        if key in without_rule:
            errors.append(f"{key} listed twice under profile_requirements_without_rule")
        without_rule.add(key)
        for t in item.get("applies_to") or []:
            if t not in types:
                errors.append(f"{key}: unknown artifact type {t}")
        field = item.get("contract_field")
        if field and field not in declaration_fields:
            errors.append(f"{key}: {field} is not a field of the candidate implementation declaration")
    for key in sorted(keys - used - structural - without_rule):
        errors.append(f"{key} is checked by no rule and not listed under profile_requirements_without_rule")

    if errors:
        print("Applicability draft is inconsistent:")
        for e in errors:
            print("  - " + e)
        return 1

    independent = [r["id"] for r in draft["rules"] if not r.get("profile_checks")]
    uncertain = [r["id"] for r in draft["rules"] if r["confidence"] == "uncertain"]
    print(f"[applicability draft] {len(rules)} rules listed exactly once; "
          f"{len(rules) - len(uncertain)} clear, {len(uncertain)} uncertain ({', '.join(uncertain) or 'none'})")
    print(f"  profile-independent rules ({len(independent)}): {', '.join(independent)}")
    print(f"  profile requirements without a rule, reported separately ({len(without_rule)}): "
          f"{', '.join(sorted(without_rule))}")
    # Independently validate the accepted mapping against current canonical data.
    current = load(ROOT / "standard/rule-executability.yaml")
    if "applicability" in current:
        live_profiles = load(ROOT / "standard/conformance-profiles.yaml")
        live_rules = {r["id"] for r in load(ROOT / "standard/rules.yaml")["normative_rules"]}
        live_keys = {f"{p['id']}:{k}" for p in live_profiles["profiles"] for lst in PROFILE_LISTS for k in p.get(lst) or []}
        live_ids = {p["id"] for p in live_profiles["profiles"]}
        live_structural = {k for k in live_keys if k.split(":", 1)[1].startswith("all_CP-") or k.split(":", 1)[1] in live_ids}
        annotations = current["applicability"]
        assert set(annotations) == live_rules == set(current["rules"])
        live_used = {k for r in annotations.values() for k in r["profile_checks"]}
        assert all(set(r["applies_to"]) <= set(current["artifact_types"]) and r["applies_to"] for r in annotations.values())
        assert all(r.get("condition") in current["conditions"] for r in annotations.values() if r.get("condition"))
        requirements = live_profiles["profile_requirements_without_rule"]
        standalone = {i["key"] for i in requirements}
        assert len(standalone) == len(requirements)
        assert not standalone & live_used
        assert live_used | standalone == live_keys - live_structural
        fields = json.loads((ROOT / "schemas/implementation-declaration.schema.json").read_text(encoding="utf-8"))["properties"]
        assert all(i.get("contract_field") in fields for i in requirements if i.get("contract_field"))
        scope = json.loads((ROOT / "schemas/evaluation-scope.schema.json").read_text(encoding="utf-8"))
        assert set(scope["properties"]["rules_decided"]["items"]["enum"]) == live_rules
        assert set(scope["properties"]["requirements_decided"]["items"]["enum"]) == standalone
        print(f"[canonical scope] {len(live_rules)} rules and {len(standalone)} separate requirements covered")
    return 0


if __name__ == "__main__":
    sys.exit(main())
