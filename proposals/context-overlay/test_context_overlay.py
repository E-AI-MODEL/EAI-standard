#!/usr/bin/env python3
"""Test the proposed context-overlay contract.

1. The schema is a valid JSON Schema and resolves against the canonical schemas.
2. The age-band example validates and its targets resolve to canonical or registry identifiers.
3. The existing context/eu-regulatory-protection.yaml fits the contract without dropping or changing
   content: it is converted in memory (fields mapped one-to-one, the AI Act scope note moved into a
   namespaced extension) and validated.
4. Overlays that try to redefine a concept, use an unknown refinement kind, call a legal basis
   applicable, or target an identifier that does not exist are rejected.
"""
from __future__ import annotations

import copy
import glob
import json
import sys
import subprocess
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCHEMA = json.loads((HERE / "context-overlay.schema.json").read_text(encoding="utf-8"))
EU_OVERLAY = ROOT / "context/eu-regulatory-protection.yaml"
SCOPE_NAMESPACE = "https://e-ai-model.github.io/EAI-standard/context/eu-regulatory-protection#ai-act-education-scope"


def load_yaml(path):
    return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def validator():
    Draft202012Validator.check_schema(SCHEMA)
    resources = []
    for path in glob.glob(str(ROOT / "schemas/*.schema.json")):
        schema = json.loads(Path(path).read_text(encoding="utf-8"))
        resources.append((schema["$id"], Resource.from_contents(schema)))
    registry = Registry().with_resources(resources)
    return Draft202012Validator(SCHEMA, registry=registry)


def collect_ids(paths):
    ids = set()

    def walk(node):
        if isinstance(node, dict):
            if isinstance(node.get("id"), str):
                ids.add(node["id"])
            for value in node.values():
                walk(value)
        elif isinstance(node, list):
            for value in node:
                walk(value)

    for path in paths:
        walk(load_yaml(path))
    return ids


def known_identifiers():
    """Identifiers per target class, each from the file that defines that class."""
    reg = ROOT / "registries"
    shapes = {"skill": ("TSK-", "LSK-", "AIS-"), "microstructure": ("MS-",), "remediation": ("REM-",),
              "protection_requirement": ("PRT-",), "evidence_type": ("EV-",), "ai_action": ("AIA-",)}
    sources = {
        "skill": glob.glob(str(reg / "skills/*.yaml")),
        "microstructure": glob.glob(str(reg / "microstructures/*.yaml")),
        "remediation": glob.glob(str(reg / "remediation/*.yaml")),
        "protection_requirement": [ROOT / "standard/protection.yaml"],
        "evidence_type": [ROOT / "standard/evidence-types.yaml"],
        "ai_action": [ROOT / "standard/ai-actions.yaml"],
    }
    return {cls: {i for i in collect_ids(paths) if i.startswith(shapes[cls])} for cls, paths in sources.items()}


def problems(overlay, check, ids):
    found = [e.message for e in check.iter_errors(overlay)]
    if found:
        return found
    sources = {s["id"] for s in overlay.get("sources") or []}
    for item in overlay.get("refinements") or []:
        cls, ref = item["target"]["class"], item["target"]["ref"]
        if ref not in ids[cls]:
            found.append(f"{item['id']}: target {ref} does not resolve as a {cls}")
        if item.get("source_ref") and item["source_ref"] not in sources:
            found.append(f"{item['id']}: source_ref {item['source_ref']} is not a listed source")
    return found


def convert_eu_overlay(original):
    """Map the existing overlay onto the contract without changing its content."""
    mapped = {
        "artifact_type": "context_overlay",
        "overlay_id": "OVL-EU-REGULATORY-PROTECTION",
        "dimensions": ["jurisdiction", "external_legal_or_policy_requirement"],
        "extensions": [{
            "namespace": SCOPE_NAMESPACE,
            "version": original["artifact_version"],
            "schema": None,
            "data": original["ai_act_education_high_risk_scope"],
        }],
    }
    carried = ("standard_version", "artifact_version", "status", "language", "jurisdiction", "purpose",
               "sources", "protection_mappings", "boundary_rules")
    for key in carried:
        mapped[key] = copy.deepcopy(original[key])
    accounted = set(carried) | {"ai_act_education_high_risk_scope"}
    missing = set(original) - accounted
    if missing:
        raise AssertionError(f"conversion would drop fields of the existing overlay: {sorted(missing)}")
    return mapped


def main() -> int:
    check = validator()
    ids = known_identifiers()
    failures = []

    example = load_yaml(HERE / "example-age-band.yaml")
    if found := problems(example, check, ids):
        failures.append(f"age-band example: {found}")

    # Keep the proposal schema and example tied to their historical source.
    historical_version = SCHEMA["properties"]["standard_version"]["const"]
    pin = json.loads((ROOT / "schema-snapshots.json").read_text(encoding="utf-8")).get(historical_version)
    original = yaml.safe_load(subprocess.check_output(["git", "show", f"{pin}:context/eu-regulatory-protection.yaml"], cwd=ROOT, text=True)) if pin else load_yaml(EU_OVERLAY)
    eu = convert_eu_overlay(original)
    if found := problems(eu, check, ids):
        failures.append(f"EU overlay: {found}")

    negatives = {}
    redefine = copy.deepcopy(example)
    redefine["refinements"][0]["definition"] = "Recognising a counterargument means agreeing with it."
    negatives["refinement with a definition field"] = redefine
    meaning = copy.deepcopy(example)
    meaning["refinements"][0]["kind"] = "meaning"
    negatives["refinement kind outside the closed list"] = meaning
    applicable = copy.deepcopy(eu)
    applicable["protection_mappings"][0]["basis"]["applicability"] = "applicable"
    negatives["legal basis marked applicable in a generic overlay"] = applicable
    unknown_target = copy.deepcopy(example)
    unknown_target["refinements"][0]["target"]["ref"] = "MS-ARG-999"
    negatives["target that does not resolve"] = unknown_target
    wrong_class = copy.deepcopy(example)
    wrong_class["refinements"][0]["target"]["class"] = "skill"
    negatives["known identifier with the wrong class"] = wrong_class
    wrong_registry = copy.deepcopy(example)
    wrong_registry["refinements"][0]["target"] = {"class": "skill", "ref": "LSK-999"}
    negatives["skill identifier that no skill registry defines"] = wrong_registry
    for label, overlay in negatives.items():
        if not problems(overlay, check, ids):
            failures.append(f"not rejected: {label}")

    if failures:
        print("Context-overlay contract test failed:")
        for f in failures:
            print("  - " + f)
        return 1
    print(f"[context overlay] schema valid; age-band example and existing EU overlay fit the contract; "
          f"{len(negatives)} invalid overlays rejected")
    return 0


if __name__ == "__main__":
    sys.exit(main())
