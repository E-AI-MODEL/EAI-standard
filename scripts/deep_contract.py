#!/usr/bin/env python3
"""Check which skills marked ``deep`` meet the deep-coverage contract.

A skill is deep when its decomposition into operations is complete and each
operation is usable for allocation, evidence and handback. The contract follows
the EAI analysis method (inventory the actions, select the core action,
decompose it into micro-skills and state for each how it shows in behaviour or
work). It is documented in ``docs/registry-coverage-audit.md``:

D1 complete    every observable example of the skill is covered by at least one
               operation that contributes to it (``observable_coverage`` in
               ``registries/coverage/skill-status.yaml``);
D2 usable      every operation named in D1 states an AI takeover risk, an
               observable signal, a diagnostic prompt, a remediation hint and at
               least one canonical evidence type;
D3 positioned  the registry of every operation named in D1 has an entry in
               ``evidence/construct-map.yaml``;
D4 exemplified the registry of every operation named in D1 is used by at least
               one conformant and one non-conformant case listed in
               ``tests/conformance/*-cases.yaml``.

Deep remains a candidate development status. Meeting the contract does not
mean that the construct has been empirically validated.

    python scripts/deep_contract.py          # list gaps per deep skill
    python scripts/deep_contract.py --require # exit 1 if a deep skill has a gap
"""

from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OPERATION_FIELDS = ("ai_takeover_risk", "observable_signal", "diagnostic_prompt", "remediation_hint")


def load(path: Path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def context() -> dict:
    """Collect skills, operations, registries and their case usage."""
    skills = {}
    for name in ("learner", "teacher", "ai-interaction"):
        for item in load(ROOT / f"registries/skills/{name}.yaml")["skills"]:
            skills[item["id"]] = item
    operations, registry_of = {}, {}
    for path in sorted((ROOT / "registries/microstructures").glob("*.yaml")):
        for item in load(path)["microstructures"]:
            operations[item["id"]] = item
            registry_of[item["id"]] = path.name
    contributors = defaultdict(set)
    for oid, item in operations.items():
        for rel in item.get("relations", []):
            if rel["type"] == "contributes_to":
                contributors[rel["target"]].add(oid)
    construct_map = (ROOT / "evidence/construct-map.yaml").read_text(encoding="utf-8")
    positioned = {name for name in set(registry_of.values()) if f"microstructures/{name}" in construct_map}
    exemplified = defaultdict(set)
    for listing in sorted((ROOT / "tests/conformance").glob("*-cases.yaml")):
        for entry in load(listing)["cases"]:
            text = (listing.parent / entry["case"]).resolve().read_text(encoding="utf-8")
            for oid in set(re.findall(r"MS-[A-Z]{2,4}-\d{2}", text)):
                if oid in registry_of:
                    exemplified[registry_of[oid]].add(entry["expected_conformance"])
    rows = {row["skill_ref"]: row for row in load(ROOT / "registries/coverage/skill-status.yaml")["skills"]}
    return {"skills": skills, "operations": operations, "registry_of": registry_of,
            "contributors": contributors, "positioned": positioned,
            "exemplified": exemplified, "rows": rows}


def gaps(skill_ref: str, ctx: dict) -> list[str]:
    """Return the unmet contract criteria for one skill."""
    out = []
    contributing = ctx["contributors"].get(skill_ref, set())
    examples = ctx["skills"][skill_ref].get("observable_examples") or []
    coverage = ctx["rows"][skill_ref].get("observable_coverage") or {}
    missing = [e for e in examples if not set(coverage.get(e) or []) & contributing]
    if not contributing:
        out.append("D1 no contributing operation")
    elif missing:
        out.append("D1 observable examples without an operation: " + ", ".join(missing))
    # D2-D4 apply to the operations that carry the claim: those named in
    # observable_coverage, or every contributing operation when none are named.
    carrying = {o for ops in coverage.values() for o in (ops or [])} & contributing or contributing
    incomplete = sorted(o for o in carrying
                        if not all(ctx["operations"][o].get(f) for f in OPERATION_FIELDS)
                        or not ctx["operations"][o].get("evidence_types"))
    if incomplete:
        out.append("D2 operations without risk, signal, prompt, remediation or evidence type: " + ", ".join(incomplete))
    registries = sorted({ctx["registry_of"][o] for o in carrying})
    unpositioned = [r for r in registries if r not in ctx["positioned"]]
    if unpositioned:
        out.append("D3 registries without a construct-map entry: " + ", ".join(unpositioned))
    unexemplified = [r for r in registries
                     if not {"conformant", "non_conformant"} <= ctx["exemplified"].get(r, set())]
    if unexemplified:
        out.append("D4 registries without a listed conformant and non-conformant case: " + ", ".join(unexemplified))
    return out


def deep_gaps(ctx: dict | None = None) -> dict[str, list[str]]:
    ctx = ctx or context()
    return {ref: g for ref, row in ctx["rows"].items() if row["coverage"] == "deep" and (g := gaps(ref, ctx))}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--require", action="store_true", help="fail when a deep skill does not meet the contract")
    args = parser.parse_args()
    ctx = context()
    result = deep_gaps(ctx)
    deep = sum(1 for row in ctx["rows"].values() if row["coverage"] == "deep")
    for ref, problems in sorted(result.items()):
        print(f"{ref}:")
        for problem in problems:
            print(f"  - {problem}")
    print(f"[deep contract] {deep - len(result)} of {deep} deep skills meet the contract")
    return 1 if args.require and result else 0


if __name__ == "__main__":
    sys.exit(main())
