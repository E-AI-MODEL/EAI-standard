#!/usr/bin/env python3
"""Measure the open work tracked in docs/route-to-0.9.md.

The script only reads repository files. It reports counts; it does not decide
whether an item is done. Run it before ticking an item in the checklist and
quote the figures in the pull request.

    python scripts/route_status.py            # Markdown table
    python scripts/route_status.py --json     # machine-readable
"""

from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def load(path: str):
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def tested_targets() -> tuple[set[str], set[str]]:
    """Return the rules and diagnostic codes that test cases explicitly target.

    A diagnostic counts when a case or machine fixture expects it. A rule
    counts when a machine fixture names it as its rule, or when a case expects
    a diagnostic whose canonical ``related_rule`` is that rule. An identifier
    that merely appears elsewhere in a fixture (for example as a protection
    basis) does not count.
    """
    diagnostics: set[str] = set()
    rules: set[str] = set()
    for path in sorted((ROOT / "tests/conformance").glob("*-cases.yaml")):
        for case in load(str(path.relative_to(ROOT)))["cases"]:
            diagnostics.update(case.get("expected_diagnostics") or [])
    for fixture in load("tests/conformance/machine-rule-fixtures.yaml")["fixtures"]:
        rules.add(fixture["rule"])
        diagnostics.update(fixture["expected"].get("diagnostics") or [])
    related = {d["code"]: d.get("related_rule") for d in load("standard/diagnostics.yaml")["diagnostics"]}
    rules.update(related[d] for d in diagnostics if related.get(d))
    return rules, diagnostics


def ids(path: str, prefix: str, digits: int = 3) -> list[str]:
    text = (ROOT / path).read_text(encoding="utf-8")
    return sorted(set(re.findall(rf"{prefix}\d{{{digits}}}\b", text)))


def measure() -> dict:
    tested_rules, tested_diagnostics = tested_targets()
    rules = ids("standard/rules.yaml", "EAI-R")
    diagnostics = ids("standard/diagnostics.yaml", "EAI-D")
    executability = load("standard/rule-executability.yaml")["rules"]

    skill_items = load("registries/coverage/skill-status.yaml")["skills"]
    skill_depth = Counter(item["coverage"] for item in skill_items)

    dictionary = load("dictionary/terms.yaml")["entries"]
    eai_specific = [e for e in dictionary if e.get("label") != "common_term"]
    unlinked = sorted(e["id"] for e in eai_specific if not e.get("eai_refs"))

    actions = ids("standard/ai-actions.yaml", "AIA-", digits=2)
    criteria_text = (ROOT / "proposals/positive-decision-criteria/README.md").read_text(encoding="utf-8")
    covered: set[str] = set()
    for row in re.findall(r"^\| EAI-PC-\d+ \| ([^|]+)\|", criteria_text, flags=re.M):
        for start, end in re.findall(r"AIA-(\d{2})(?:/(\d{2}))?", row):
            covered.add(f"AIA-{start}")
            if end:
                covered.add(f"AIA-{end}")

    return {
        "rules_without_test_case": {
            "open": [r for r in rules if r not in tested_rules],
            "total": len(rules),
            "by_class": dict(Counter(executability[r] for r in rules if r not in tested_rules)),
        },
        "diagnostics_without_test_case": {
            "open": [d for d in diagnostics if d not in tested_diagnostics],
            "total": len(diagnostics),
        },
        "skills_by_microstructure_depth": {
            "deep": skill_depth.get("deep", 0),
            "partial": skill_depth.get("partial", 0),
            "none": skill_depth.get("none", 0),
            "total": len(skill_items),
        },
        "eai_terms_without_standard_link": {"open": unlinked, "total": len(eai_specific)},
        "ai_actions_without_positive_criterion": {
            "open": [a for a in actions if a not in covered],
            "total": len(actions),
        },
    }


def markdown(m: dict) -> str:
    r, d, s, t, a = (m[k] for k in m)
    rows = [
        ("Rules without a test case", f"{len(r['open'])} of {r['total']}"),
        ("Diagnostic codes without a test case", f"{len(d['open'])} of {d['total']}"),
        ("Skills without microstructures", f"{s['none']} of {s['total']} (partial {s['partial']}, deep {s['deep']})"),
        ("EAI-specific terms without a standard link", f"{len(t['open'])} of {t['total']}"),
        ("AI actions without a positive criterion", f"{len(a['open'])} of {a['total']}"),
    ]
    out = ["| Indicator | Open |", "|---|---|"] + [f"| {k} | {v} |" for k, v in rows]
    return "\n".join(out)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--json", action="store_true", help="print the full measurement as JSON")
    args = parser.parse_args()
    m = measure()
    print(json.dumps(m, indent=2) if args.json else markdown(m))


if __name__ == "__main__":
    main()
