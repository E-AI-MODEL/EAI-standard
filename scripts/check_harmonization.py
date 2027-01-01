#!/usr/bin/env python3
"""Check live registry consistency and preservation of released schema views."""
from __future__ import annotations

import copy
import json
import re
import sys
from collections import Counter
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator
from build_schema_site import ROOT, git, source_schemas
from check_migration_0_5 import validator

FROZEN = {
    "0.4.0-candidate": "9f54d4eebd4d8636cd916e688e334407dfeeec08",
    "0.5.0-candidate": "316b54f1798431ef14cd406fe6c84701fa00da63",
}


def load(path):
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def check_registries():
    version = load("standard/public-interface.yaml")["standard_version"]
    index = load("registries/index.yaml")
    assert index["standard_version"] == version
    skills, microstructures, registry_ids = {}, {}, set()
    evidence = {x["id"] for x in load("standard/evidence-types.yaml")["evidence_types"]}
    for entry in index["skill_registries"]:
        doc = load("registries/" + entry["path"])
        assert doc["standard_version"] == version and "version" not in doc
        families = {f["id"] for f in doc["families"]}
        assert len(families) == len(doc["families"])
        for item in doc["skills"]:
            assert item["id"] not in skills
            assert item["family"] in families
            if item.get("microstructure_registry"):
                assert (ROOT / "registries" / Path(entry["path"]).parent / item["microstructure_registry"]).is_file()
            skills[item["id"]] = item
    registry_documents = []
    for entry in index["microstructure_registries"]:
        assert entry["id"] not in registry_ids
        registry_ids.add(entry["id"])
        doc = load("registries/" + entry["path"])
        assert doc["standard_version"] == version and "version" not in doc
        assert doc["registry_focus"]["id"] == entry["id"]
        for sid in doc["registry_focus"].get("primary_skills", []):
            assert sid in skills, sid
        for sid in entry.get("skills", []):
            assert sid in skills, sid
        groups = {g["id"] for g in doc["groups"]}
        assert len(groups) == len(doc["groups"])
        for item in doc["microstructures"]:
            assert item["id"] not in microstructures
            assert item.get("group") in groups
            assert item["actor"] == doc["registry_focus"]["actor"]
            assert set(item.get("evidence_types", [])) <= evidence
            microstructures[item["id"]] = item
        registry_documents.append(doc)
    for doc in registry_documents:
        relations = doc.get("relations", []) + [r for m in doc["microstructures"] for r in m.get("relations", [])]
        for rel in relations:
            assert rel["target"] in skills or rel["target"] in microstructures, rel
    rows = load("registries/coverage/skill-status.yaml")
    assert rows["standard_version"] == version
    assert len(rows["skills"]) == len(skills)
    assert {r["skill_ref"] for r in rows["skills"]} == set(skills)
    contributors = {}
    for mid, item in microstructures.items():
        targets = [r["target"] for r in item.get("relations", []) if r["type"] == "contributes_to"]
        # Every operation is usable for allocation only through a skill it contributes to.
        assert targets, f"operation without contributes_to relation: {mid}"
        # Writing rule: verb + object (+ context or criterion), snake_case, at least two words.
        assert re.fullmatch(r"[a-z]+(_[a-z0-9]+)+", item["label"]), f"operation label is not verb_object: {mid}"
        for target in targets:
            contributors.setdefault(target, set()).add(mid)
    for row in rows["skills"]:
        assert row["coverage"] in {"deep", "partial", "none"}
        assert row["rationale"].strip()
        linked = contributors.get(row["skill_ref"], set())
        # microstructure_refs is derived from the item-level relations, never maintained separately.
        assert set(row["microstructure_refs"]) == linked, f"microstructure_refs differ from relations: {row['skill_ref']}"
        assert len(row["microstructure_refs"]) == len(set(row["microstructure_refs"])), row["skill_ref"]
        assert not (linked and row["coverage"] == "none"), f"coverage none although operations contribute: {row['skill_ref']}"
        examples = set(skills[row["skill_ref"]].get("observable_examples") or [])
        for example, ops in (row.get("observable_coverage") or {}).items():
            assert example in examples, f"unknown observable example {example} for {row['skill_ref']}"
            assert ops and set(ops) <= linked, f"observable_coverage uses a non-contributing operation: {row['skill_ref']}"
    current = load("registries/coverage/current-status.yaml")
    assert current["standard_version"] == version
    for name, prefix in (("teacher_professional", "TSK-"), ("learner", "LSK-"), ("ai_interaction_cross_cutting", "AIS-")):
        selected = [r for r in rows["skills"] if r["skill_ref"].startswith(prefix)]
        counts = Counter(r["coverage"] for r in selected)
        expected = current["current_summary"][name]
        assert expected["skill_count"] == len(selected)
        assert all(expected[s] == counts[s] for s in ("deep", "partial", "none"))
    assert current["current_summary"]["microstructure_count"] == len(microstructures)
    assert current["current_summary"]["microstructure_registries"] == len(registry_ids)
    # The initial audit is a historical artifact, not a live 0.5.1 document.
    original = git("show", f"{FROZEN['0.5.0-candidate']}:registries/coverage/skill-microstructure-coverage.yaml")
    assert (ROOT / "registries/coverage/skill-microstructure-coverage.yaml").read_text() == original
    print(f"[harmonization] {len(skills)} skills, {len(microstructures)} operations, exhaustive coverage and references checked")


LOCAL_CASE_IDS = {
    "examples/argumentation/explicit-guided-practice.yaml": "MS-EXAMPLE-ADJUST-SUPPORT",
    "examples/protection/ai-product-mastery-invalid.yaml": "MS-EXAMPLE-REASON",
    "examples/protection/science-as-law-invalid.yaml": "MS-EXAMPLE-REASON",
}


def migrated_case(old, path, version):
    expected = copy.deepcopy(old)
    expected["standard_version"] = version
    if path in LOCAL_CASE_IDS:
        for actor in expected.get("actors") or []:
            for action in actor.get("core_actions") or []:
                for micro in action.get("microstructures") or []:
                    if micro["id"] == LOCAL_CASE_IDS[path]:
                        micro["id"] = "LOCAL-" + micro["id"]
    return expected


def check_migration():
    pins = load("schema-snapshots.json")
    assert all(pins.get(k) == v for k, v in FROZEN.items()), "Released pins must not move"
    current = source_schemas()
    after = validator(current)
    version = load("standard/public-interface.yaml")["standard_version"]
    pin = FROZEN["0.5.0-candidate"]
    before = validator(source_schemas(pin))
    paths = [p for p in git("ls-tree", "-r", "--name-only", pin).splitlines()
             if p.startswith("examples/") and p.endswith(".yaml")
             or p == "system-profiles/examples/eai-extension-example.yaml"]
    for path in paths:
        old = yaml.safe_load(git("show", f"{pin}:{path}"))
        new = load(path)
        before.validate(old)
        after.validate(new)
        assert new == migrated_case(old, path, version), path
        assert not after.is_valid(old), path
    if version == "0.6.0":
        pin_051 = "426858b008ab03f8c51ef0199e2052f2ea15a9dc"
        assert pins.get("0.5.1-candidate") == pin_051, "0.5.1 pin must preserve the last working candidate"
        historical = validator(source_schemas(pin_051))
        paths_051 = [p for p in git("ls-tree", "-r", "--name-only", pin_051).splitlines()
                     if p.startswith("examples/") and p.endswith(".yaml")
                     or p == "system-profiles/examples/eai-extension-example.yaml"]
        for path in paths_051:
            old = yaml.safe_load(git("show", f"{pin_051}:{path}"))
            historical.validate(old)
            new = load(path)
            after.validate(new)
            assert new == migrated_case(old, path, version), path
            assert not after.is_valid(old), path
        print(f"[migration] {len(paths_051)} pinned 0.5.1 documents preserved except version and local-ID namespace")
    # A formerly accepted typo now fails only in the new candidate.
    skill = {"id": "TSK-999", "family": "example", "label": "example", "description": "example",
             "observble_examples": [123]}
    assert Draft202012Validator(source_schemas(pin)["schemas/skill.schema.json"]).is_valid(skill)
    assert not Draft202012Validator(current["schemas/skill.schema.json"]).is_valid(skill)
    print(f"[harmonization] {len(paths)} 0.5 cases preserved except version and documented local IDs; stricter contracts and immutable pins checked")


def check_profile_boundaries():
    sys.path.insert(0, str(ROOT / "implementations/reference-validator"))
    from eai_validator import Canon, validate_case
    canon = Canon()
    base = load("examples/semantic-alignment/meaning-split-valid.yaml")
    action = base["actors"][0]["core_actions"][0]
    del action["microstructures"]
    assert validate_case(base, "CP-01", canon)["information_state"] == "complete"
    assert validate_case(base, "CP-02", canon)["information_state"] == "incomplete"
    action["decomposition"] = {"status": "not_needed", "rationale": "Single scoped operation; no differing allocation is represented."}
    result = validate_case(base, "CP-02", canon)
    assert result["information_state"] == "complete"
    assert result["extensions"][0]["data"]["full_profile_evaluated"] is False
    assert result["extensions"][0]["data"]["evaluation_scope"]["rules_not_decided"]
    action["decomposition"]["status"] = "unknown"
    assert validate_case(base, "CP-02", canon)["information_state"] == "incomplete"
    action["decomposition"]["status"] = "provided"
    assert validate_case(base, "CP-02", canon)["conformance"] == "non_conformant"
    base = load("examples/semantic-alignment/meaning-split-valid.yaml")
    base["claim_type"] = "independent_mastery"
    assert validate_case(base, "CP-03", canon)["information_state"] == "incomplete"
    base["unknowns"] = ["No independent performance evidence has been collected; mastery is not established."]
    assert validate_case(base, "CP-03", canon)["information_state"] == "contains_unknowns"
    bad = copy.deepcopy(base)
    bad["goal"] = ""
    result = validate_case(bad, "CP-01", canon)
    assert result["extensions"][0]["data"]["evaluation_scope"]["completed"] is False
    assert {x["rule"] for x in result["extensions"][0]["data"]["evaluation_scope"]["rules_not_decided"]} == canon.rules
    skill = load("registries/skills/teacher.yaml")["skills"][0]
    skill["observable_exampls"] = []
    assert validate_case(skill, "CP-05", canon)["conformance"] == "non_conformant"
    print("[harmonization] profile-specific missing information, uncertainty, review scope and typo rejection checked")


if __name__ == "__main__":
    check_registries()
    check_migration()
    check_profile_boundaries()
