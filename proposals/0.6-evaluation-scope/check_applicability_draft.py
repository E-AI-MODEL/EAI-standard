#!/usr/bin/env python3
"""Check the draft applicability annotation against the canonical rules and profiles.

Fails when the draft does not list every canonical rule exactly once, uses an
unknown artifact type, or names a profile requirement that does not exist.
Reports, without failing, the gaps the draft makes visible: rules that no
profile requirement checks, and profile requirements that check no rule.
"""
from __future__ import annotations

import sys
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DRAFT = Path(__file__).resolve().parent / "applicability-draft.yaml"
PROFILE_LISTS = ("requires", "prohibitions", "constraints")


def load(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def main() -> int:
    draft = load(DRAFT)
    rules = [r["id"] for r in load(ROOT / "standard/rules.yaml")["normative_rules"]]
    profiles = load(ROOT / "standard/conformance-profiles.yaml")["profiles"]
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

    if errors:
        print("Applicability draft is inconsistent:")
        for e in errors:
            print("  - " + e)
        return 1

    unchecked = [r["id"] for r in draft["rules"] if not r.get("profile_checks")]
    orphan = sorted(keys - used - structural)
    uncertain = [r["id"] for r in draft["rules"] if r["confidence"] == "uncertain"]
    print(f"[applicability draft] {len(rules)} rules listed exactly once; "
          f"{len(rules) - len(uncertain)} clear, {len(uncertain)} uncertain")
    print(f"  rules that no profile requirement checks ({len(unchecked)}): {', '.join(unchecked)}")
    print(f"  profile requirements that check no rule ({len(orphan)}): {', '.join(orphan)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
