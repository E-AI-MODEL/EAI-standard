#!/usr/bin/env python3
"""Check the review-rule fixtures against the standard and the reference validator.

For every fixture in tests/conformance/review-rule-fixtures.yaml this script
materialises the input (the shared machine-fixture base artifact plus
mutations) and checks:

1. the fixture names a hybrid or human_review rule (or, for a rule-less
   fixture, a diagnostic without related rule), and its expected review
   diagnostics belong to that rule;
2. the automatic result of the reference validator matches
   ``expected_automatic``: schema validity, conformance and diagnostic set;
3. when ``rule_not_decided`` is true, the validator reports the rule as not
   decided and does not emit the rule's review diagnostic on its own authority.

It also checks that every ``not_case_testable`` entry names a real rule or
diagnostic that no fixture already covers. The review expectations themselves
are semantic and are not executed; this script keeps them consistent with the
canon and keeps the automatic boundary honest.

Exit status 0 means every check passed.
"""
from __future__ import annotations

import argparse
import copy
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eai_validator import DEFAULT_ROOT, Canon, validate_case  # noqa: E402
from run_fixtures import FIXTURES as MACHINE_FIXTURES, apply  # noqa: E402

REVIEW_FIXTURES = "tests/conformance/review-rule-fixtures.yaml"


def scope(output: dict) -> dict:
    for extension in output.get("extensions") or []:
        data = extension.get("data") or {}
        if "evaluation_scope" in data:
            return data["evaluation_scope"]
    return {}


def run(root: Path) -> tuple[list[str], list[str]]:
    canon = Canon(root)
    base = yaml.safe_load((root / MACHINE_FIXTURES).read_text(encoding="utf-8"))["base_artifact"]
    suite = yaml.safe_load((root / REVIEW_FIXTURES).read_text(encoding="utf-8"))
    diagnostics = {d["code"]: d for d in yaml.safe_load(
        (root / "standard/diagnostics.yaml").read_text(encoding="utf-8"))["diagnostics"]}
    lines, failures = [], []
    seen: set[str] = set()

    for fixture in suite["fixtures"]:
        fid, rule = fixture["id"], fixture.get("rule")
        problems = []
        if fid in seen:
            problems.append("duplicate fixture id")
        seen.add(fid)

        review = fixture["expected_review"]["diagnostics"]
        if rule is None:
            code = fixture.get("diagnostic")
            if code not in diagnostics or diagnostics[code].get("related_rule"):
                problems.append("rule-less fixture must name a diagnostic without related_rule")
        else:
            if canon.executability.get(rule) not in ("hybrid", "human_review"):
                problems.append(f"{rule} is not hybrid or human_review")
            for code in review:
                if code not in diagnostics:
                    problems.append(f"unknown diagnostic {code}")
                elif diagnostics[code].get("related_rule") != rule:
                    problems.append(f"{code} does not belong to {rule}")

        case = copy.deepcopy(base)
        for mutation in fixture.get("mutations") or []:
            if set(mutation) - {"op", "path", "value"}:
                # Usually an unquoted comma in a YAML flow mapping that split a text value.
                problems.append(f"mutation {mutation['path']} has unexpected keys {sorted(set(mutation) - {'op', 'path', 'value'})}")
            apply(case, mutation)
        schema_valid = not any(True for _ in canon.case_validator.iter_errors(case))
        output = validate_case(case, fixture["profile"], canon)
        actual_codes = sorted({d["code"] for d in output["diagnostics"]})
        automatic = fixture["expected_automatic"]
        actual = {"schema_valid": schema_valid, "conformance": output["conformance"], "diagnostics": actual_codes}
        for key in actual:
            wanted = sorted(set(automatic[key])) if key == "diagnostics" else automatic[key]
            if wanted != actual[key]:
                problems.append(f"{key}: expected {wanted}, got {actual[key]}")

        if automatic.get("rule_not_decided"):
            evaluated = scope(output)
            undecided = {row["rule"] for row in evaluated.get("rules_not_decided") or []}
            if rule not in undecided or rule in set(evaluated.get("rules_decided") or []):
                problems.append(f"{rule} is not reported as not decided")
            if set(review) & set(actual_codes):
                problems.append("validator emitted a review diagnostic on its own authority")

        status = "pass" if not problems else "FAIL"
        lines.append(f"[{status}] {fid:<14} {rule or fixture.get('diagnostic')} {fixture['profile']} "
                     f"review={'/'.join(review) or 'rule'} automatic={output['conformance']}")
        failures += [f"{fid}: {p}" for p in problems]

    covered_rules = {f["rule"] for f in suite["fixtures"] if f.get("rule")}
    covered_codes = {c for f in suite["fixtures"] for c in f["expected_review"]["diagnostics"]}
    for target, entry in (suite.get("not_case_testable") or {}).items():
        if not (entry.get("reason") and entry.get("tested_or_reviewed_in")):
            failures.append(f"not_case_testable {target}: reason and tested_or_reviewed_in are required")
        if target.startswith("EAI-R"):
            if target not in canon.executability:
                failures.append(f"not_case_testable {target}: unknown rule")
            elif target in covered_rules:
                failures.append(f"not_case_testable {target}: a fixture already covers it")
            for code in entry.get("diagnostics") or []:
                if (diagnostics.get(code) or {}).get("related_rule") != target:
                    failures.append(f"not_case_testable {target}: {code} does not belong to it")
        elif target not in diagnostics:
            failures.append(f"not_case_testable {target}: unknown diagnostic")
        elif target in covered_codes:
            failures.append(f"not_case_testable {target}: a fixture already covers it")
    return lines, failures


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", default=str(DEFAULT_ROOT))
    args = parser.parse_args(argv)
    lines, failures = run(Path(args.root))
    print("\n".join(lines))
    if failures:
        print(f"\n{len(failures)} problem(s):")
        for failure in failures:
            print("  - " + failure)
        return 1
    print(f"\nReview-rule fixtures: {len(lines)} checked; automatic boundary respected.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
