#!/usr/bin/env python3
"""Regression tests for validator behaviour that the canonical fixtures do not cover.

These tests belong to this implementation, not to the conformance suite. Each
starts from the canonical fixture base artifact.
"""
from __future__ import annotations

import copy
import json
import subprocess
import sys
from pathlib import Path

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
from eai_validator import DEFAULT_ROOT, Canon, validate_case  # noqa: E402

BASE = yaml.safe_load((DEFAULT_ROOT / "tests/conformance/machine-rule-fixtures.yaml")
                      .read_text(encoding="utf-8"))["base_artifact"]


def case(**changes):
    doc = copy.deepcopy(BASE)
    for key, value in changes.items():
        if value is None:
            doc.pop(key, None)
        else:
            doc[key] = value
    return doc


def codes(output):
    return sorted({d["code"] for d in output["diagnostics"]})


def test_each_missing_required_property_is_classified(canon):
    out = validate_case(case(goal=None, process_positions=None, primary_process_position=None), "CP-01", canon)
    assert codes(out) == ["EAI-D001", "EAI-D002"], codes(out)
    assert out["information_state"] == "incomplete"


def test_null_concept_position_is_an_explicit_unknown(canon):
    meanings = [{"id": "CM-1", "term": "memory", "meaning": "Learner later retrieves knowledge.",
                 "position_ref": None, "rationale": "Position not yet established."}]
    out = validate_case(case(concept_meanings=meanings), "CP-08", canon)
    assert codes(out) == ["EAI-D020"], codes(out)
    assert out["information_state"] == "contains_unknowns"
    assert {"path": "$.concept_meanings[0].position_ref"} in out["retained_unknowns"]


def test_null_action_kind_is_an_explicit_unknown(canon):
    doc = case()
    doc["actors"][0]["core_actions"][0]["action_kind"] = None
    out = validate_case(doc, "CP-08", canon)
    assert codes(out) == ["EAI-D020"], codes(out)


def test_empty_anchors_are_anchor_diagnostics(canon):
    cases = {
        "EAI-D001": case(goal=""),
        "EAI-D021": case(context=""),
    }
    no_actors = case()
    no_actors["actors"] = []
    no_actions = case()
    no_actions["actors"][0]["core_actions"] = []
    cases_list = list(cases.items()) + [("EAI-D021", no_actors), ("EAI-D021", no_actions)]
    for expected, doc in cases_list:
        out = validate_case(doc, "CP-01", canon)
        assert codes(out) == [expected], (expected, codes(out))
        assert out["information_state"] == "incomplete", (expected, out["information_state"])


def test_nested_protection_and_evidence_unknowns(canon):
    doc = case(evidence_items=[{"id": "E-1", "evidence_type": "EV-02", "observation": "Observed.",
                                "claim_types": ["none"], "source_actor": "unknown"}])
    doc["actors"][0]["core_actions"][0]["protection"] = {"dimensions": [{
        "requirement_id": "PRT-03", "status": "unknown", "bases": [{
            "type": "eai_normative_rule", "reference": "EAI-R007",
            "applicability": "unknown", "bindingness": "eai_normative"}]}]}
    out = validate_case(doc, "CP-07", canon)
    assert codes(out) == ["EAI-D020"], codes(out)
    assert out["information_state"] == "contains_unknowns"
    paths = {u["path"] for u in out["retained_unknowns"]}
    assert paths == {"$.evidence_items[0].source_actor",
                     "$.actors[0].core_actions[0].protection.dimensions[0].status",
                     "$.actors[0].core_actions[0].protection.dimensions[0].bases[0].applicability"}, paths


def test_malformed_identifiers_are_identifier_diagnostics(canon):
    doc = case(evidence_items=[{"id": "E-1", "evidence_type": "bogus", "observation": "Observed.",
                                "claim_types": ["none"]}])
    assert codes(validate_case(doc, "CP-01", canon)) == ["EAI-D026"]
    doc = case()
    doc["actors"][0]["core_actions"][0]["microstructures"][0]["ai_actions"] = ["bogus"]
    assert codes(validate_case(doc, "CP-02", canon)) == ["EAI-D026"]
    doc = case(concept_meanings=[{"id": "CM-1", "term": "memory", "meaning": "Storage.",
                                  "position_ref": "bogus", "rationale": "x"}])
    assert codes(validate_case(doc, "CP-08", canon)) == ["EAI-D026"]


def test_omitted_core_actions_is_an_anchor_gap(canon):
    doc = case()
    del doc["actors"][0]["core_actions"]
    out = validate_case(doc, "CP-01", canon)
    assert codes(out) == ["EAI-D021"], codes(out)
    assert out["information_state"] == "incomplete"


def test_protection_conclusion_without_basis(canon):
    def with_dimension(status):
        doc = case()
        doc["actors"][0]["core_actions"][0]["protection"] = {
            "dimensions": [{"requirement_id": "PRT-03", "status": status, "bases": [], "rationale": None}]}
        return validate_case(doc, "CP-07", canon)
    required = with_dimension("required")
    assert codes(required) == ["EAI-D023"] and required["conformance"] == "non_conformant", codes(required)
    unknown = with_dimension("unknown")
    assert codes(unknown) == ["EAI-D020"] and unknown["conformance"] == "conformant", codes(unknown)
    delegable = with_dimension("delegable")
    assert codes(delegable) == ["EAI-D023"], codes(delegable)
    bare = case()
    bare["actors"][0]["core_actions"][0]["protection"] = {"dimensions": [{
        "requirement_id": "PRT-03", "status": "delegable", "bases": [], "rationale": None}]}
    assert codes(validate_case(bare, "CP-06", canon)) == ["refval:artifact_type"]
    for other in ("CP-01", "CP-02", "CP-08"):
        assert codes(validate_case(bare, other, canon)) == [], other  # delegable rule is CP-07 only
    doc = case()
    doc["actors"][0]["core_actions"][0]["protection"] = {"dimensions": [{
        "requirement_id": "PRT-01", "status": "delegable", "bases": [],
        "rationale": "Technical clustering is not the judgement being claimed."}]}
    assert codes(validate_case(doc, "CP-07", canon)) == []


def test_invalid_actor_is_an_anchor_gap(canon):
    for value in ("bogus", None):
        doc = case()
        doc["actors"][0]["actor"] = value
        out = validate_case(doc, "CP-01", canon)
        assert codes(out) == ["EAI-D021"], (value, codes(out))
        assert out["information_state"] == "incomplete"


def test_scope_reports_where_evaluation_stopped(canon):
    full = validate_case(case(), "CP-01", canon)["extensions"][0]["data"]
    assert full["evaluation_completed"] is True and full["stopped_at"] is None
    invalid = validate_case(case(claim_type="bogus"), "CP-01", canon)
    data = invalid["extensions"][0]["data"]
    assert data["evaluation_completed"] is False and data["stopped_at"] == "schema_validation"
    assert codes(invalid) == ["EAI-D034"], codes(invalid)
    version = validate_case(case(standard_version="0.4.0-candidate"), "CP-01", canon)["extensions"][0]["data"]
    assert version["stopped_at"] == "standard_version"


def test_example_cases_do_not_contradict_expectations(canon):
    """The validator must not add a diagnostic the canonical example expectations rule out.

    Hybrid diagnostics in the expectations are not produced (the validator does
    not decide hybrid rules). EAI-D020 is tolerated because four expectations
    omit it despite contains_unknowns (README, open question 6).
    """
    for listing in sorted((DEFAULT_ROOT / "tests/conformance").glob("*-cases.yaml")):
        for entry in yaml.safe_load(listing.read_text(encoding="utf-8"))["cases"]:
            path = (listing.parent / entry["case"]).resolve()
            artifact = yaml.safe_load(path.read_text(encoding="utf-8"))
            profile = "CP-07" if any((a.get("protection") or {}).get("dimensions")
                                      for actor in artifact["actors"] for a in actor["core_actions"]) else "CP-03"
            out = validate_case(artifact, profile, canon)
            extra = set(codes(out)) - set(entry["expected_diagnostics"]) - {"EAI-D020"}
            assert not extra, (path.name, sorted(extra))
            assert out["information_state"] == entry["expected_information_state"], (
                path.name, out["information_state"])


def test_cli_does_not_approve_unreviewed_independent_mastery(canon):
    case_path = DEFAULT_ROOT / "examples/protection/ai-product-mastery-invalid.yaml"
    command = [sys.executable, str(Path(__file__).with_name("eai_validator.py")),
               str(case_path), "--profile", "CP-03"]
    legacy = subprocess.run(command, capture_output=True, text=True)
    assert legacy.returncode == 0, legacy.stderr
    receipt = json.loads(legacy.stdout)
    assert canon.result_validator.is_valid(receipt)
    assert receipt["conformance"] == "conformant"
    coverage = receipt["extensions"][0]["data"]
    assert coverage["machine_checks_completed"] is True
    assert coverage["full_profile_evaluated"] is False
    assert {"EAI-R007", "EAI-R008", "EAI-R010"} <= set(coverage["hybrid_rules_not_decided"])
    strict = subprocess.run(command + ["--require-full-review"], capture_output=True, text=True)
    assert strict.returncode == 2 and json.loads(strict.stdout) == receipt, strict.stderr
    summary = subprocess.run(command + ["--summary", "--require-full-review"],
                             capture_output=True, text=True)
    assert summary.returncode == 2, summary.stderr
    assert "Automatic checks passed." in summary.stdout
    assert "Full profile conformance not established." in summary.stdout
    assert "judgements require separate review." in summary.stdout


def test_cli_retains_blocking_machine_failures(canon):
    path = DEFAULT_ROOT / "examples/protection/ai-product-mastery-invalid.yaml"
    checked = yaml.safe_load(path.read_text(encoding="utf-8"))
    checked["standard_version"] = "0.4.0-candidate"
    out = validate_case(checked, "CP-03", canon)
    coverage = out["extensions"][0]["data"]
    assert out["conformance"] == "non_conformant"
    assert coverage["machine_checks_completed"] is False
    assert coverage["full_profile_evaluated"] is False
    assert coverage["stopped_at"] == "standard_version"
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as directory:
        bad = Path(directory) / "case.yaml"
        bad.write_text(yaml.safe_dump(checked), encoding="utf-8")
        cli = subprocess.run([sys.executable, str(Path(__file__).with_name("eai_validator.py")),
                              str(bad), "--profile", "CP-03", "--summary", "--require-full-review"],
                             capture_output=True, text=True)
    assert cli.returncode == 1, cli.stderr
    assert "Automatic checks stopped: unsupported standard version." in cli.stdout


def test_supported_rules_are_not_reported_as_reviewed(canon):
    for doc in (case(), case(claim_type="bogus"), case(standard_version="0.4.0-candidate")):
        data = validate_case(doc, "CP-03", canon)["extensions"][0]["data"]
        supported = set(data["machine_rules_supported"])
        outstanding = set(data["hybrid_rules_not_decided"]) | set(data["human_review_rules_not_decided"])
        assert supported and outstanding and supported.isdisjoint(outstanding)
        assert supported | outstanding == canon.rules
        assert data["full_profile_evaluated"] is False
        assert data["machine_checks_completed"] == (data["stopped_at"] is None)


def test_profile_dispatch(canon):
    for profile in ("CP-04", "CP-05", "CP-06", "CP-07"):
        assert validate_case(case(), profile, canon)["conformance"] == "non_conformant"
    declaration = {"artifact_type": "implementation_declaration", "implementation_id": "unverified-claim",
                   "standard_version": canon.version, "supported_profiles": ["CP-01","CP-02","CP-03","CP-04","CP-05","CP-07","CP-08"],
                   "structured_diagnostics": True, "unsupported_optional_semantics": [],
                   "protection_assessment_schema_support": True, "evaluation_scope_reported": True}
    out = validate_case(declaration, "CP-06", canon)
    assert out["information_state"] == "contains_unknowns"
    assert out["extensions"][0]["data"]["full_profile_evaluated"] is False
    declaration["supported_profiles"].pop()
    assert validate_case(declaration, "CP-06", canon)["conformance"] == "non_conformant"
    doc = yaml.safe_load((DEFAULT_ROOT / "adapters/edi-2.0/adapter.yaml").read_text())
    out = validate_case(doc, "CP-04", canon)
    assert out["conformance"] == "conformant" and out["information_state"] == "complete"
    doc["standard_version"] = "0.5.0-candidate"
    assert validate_case(doc, "CP-04", canon)["information_state"] == "contains_unknowns"
    doc["standard_version"] = canon.version
    doc["source_elements"].append(doc["source_elements"][0])
    assert "refval:source_partition_invalid" in codes(validate_case(doc, "CP-04", canon))
    skill = yaml.safe_load((DEFAULT_ROOT / "registries/skills/ai-interaction.yaml").read_text())["skills"][0]
    assert validate_case(skill, "CP-05", canon)["conformance"] == "conformant"
    del skill["family"]
    assert validate_case(skill, "CP-05", canon)["conformance"] == "non_conformant"


def test_references_and_contradictions(canon):
    doc = case()
    doc["primary_process_position"] = "missing"
    action = doc["actors"][0]["core_actions"][0]
    action["skill_refs"] = ["LSK-999"]
    action["microstructures"][0]["evidence_refs"] = ["E-absent"]
    action["microstructures"][0]["ai_actions"] = ["AIA-00", "AIA-03"]
    out = validate_case(doc, "CP-02", canon)
    assert {"EAI-D021", "EAI-D026", "refval:reference_unresolved", "refval:ambiguous_allocation"} <= set(codes(out))
    assert out["conformance"] == "non_conformant"
    doc = case()
    doc["process_positions"].append(doc["process_positions"][0])
    assert "refval:duplicate_id" in codes(validate_case(doc, "CP-01", canon))


def test_receipt_binds_artifact_and_actual_checks(canon):
    good = validate_case(case(), "CP-01", canon)["extensions"][0]["data"]
    bad = validate_case(case(goal=None), "CP-01", canon)["extensions"][0]["data"]
    assert good["artifact_sha256"] != bad["artifact_sha256"]
    assert good["checks_executed"] and good["machine_rules_evaluated"]
    assert bad["checks_executed"] == [] and bad["machine_rules_evaluated"] == []
    assert good["full_profile_evaluated"] is False


def test_candidate_receipt_rejects_contradictory_results(canon):
    sys.path.insert(0, str(DEFAULT_ROOT / "proposals/intent-exchange"))
    from receipt import validate_receipt
    out = validate_case(case(goal=None), "CP-01", canon)
    assert validate_receipt(out, canon)
    for mutate in ("conformance", "code", "severity", "coverage"):
        bad = copy.deepcopy(out)
        if mutate == "conformance":
            bad["conformance"] = "conformant"
        elif mutate == "code":
            bad["diagnostics"][0]["code"] = "EAI-D999"
        elif mutate == "severity":
            bad["diagnostics"][0]["severity"] = "info"
        else:
            bad["extensions"][0]["data"]["machine_rules_evaluated"] = ["EAI-R020"]
        try:
            validate_receipt(bad, canon)
        except ValueError:
            continue
        raise AssertionError(f"contradictory candidate receipt accepted: {mutate}")


def test_scope_is_exhaustive_and_stopped_state_is_consistent(canon):
    normal = validate_case(case(), "CP-02", canon)
    left = normal["evaluation_scope"]
    assert left == normal["extensions"][0]["data"]["evaluation_scope"]
    assert set(left["rules_decided"]) | {r["rule"] for r in left["rules_not_decided"]} == canon.rules
    assert set(left["requirements_decided"]) | {r["requirement"] for r in left["requirements_not_decided"]} == set(canon.standalone_requirements)
    assert left["completed"] and left["stopped_at"] is None
    assert all(canon.executability[r] == "machine" for r in left["rules_decided"])
    assert "EAI-R027" in left["rules_decided"]
    for mutate in ("absent_rule", "duplicate_across", "duplicate_within", "absent_requirement", "mismatched_state", "wrong_class"):
        damaged = copy.deepcopy(normal)
        scope = damaged["evaluation_scope"]
        if mutate == "absent_rule":
            scope["rules_decided"].pop()
        elif mutate == "duplicate_across":
            scope["rules_not_decided"].append({"rule": scope["rules_decided"][0], "reason": "not_supported"})
        elif mutate == "duplicate_within":
            repeated = scope["rules_not_decided"][0]["rule"]
            scope["rules_not_decided"].append({"rule": repeated, "reason": "not_supported"})
        elif mutate == "absent_requirement":
            scope["requirements_not_decided"].pop()
        elif mutate == "mismatched_state":
            scope["completed"] = False
        else:
            rule = scope["rules_not_decided"][0]
            rule["reason"] = "human_review_not_supplied" if canon.executability[rule["rule"]] != "human_review" else "hybrid_judgement_not_supplied"
        assert not canon.result_validator.is_valid(damaged), mutate
    stopped = validate_case(case(goal=None), "CP-01", canon)["evaluation_scope"]
    assert not stopped["completed"] and stopped["stopped_at"] == "schema_validation"
    assert not stopped["rules_decided"] and not stopped["requirements_decided"]
    assert all(x["reason"] == "evaluation_stopped" for x in stopped["rules_not_decided"] + stopped["requirements_not_decided"])


def test_scope_artifact_profile_and_review_boundaries(canon):
    adapter = yaml.safe_load((DEFAULT_ROOT / "adapters/edi-2.0/adapter.yaml").read_text())
    out = validate_case(adapter, "CP-04", canon)["evaluation_scope"]
    r = {x["rule"]: x["reason"] for x in out["rules_not_decided"]}
    assert r["EAI-R027"] == "not_applicable"
    assert r["EAI-R014"] == "hybrid_judgement_not_supplied"
    doc = case()
    doc["actors"][0]["core_actions"][0]["protection"] = {"dimensions": [
        {"requirement_id": "PRT-01", "status": "delegable", "bases": []}]}
    low = validate_case(doc, "CP-01", canon)
    high = validate_case(doc, "CP-07", canon)
    assert low["conformance"] == "conformant" and high["conformance"] == "non_conformant"
    assert {"rule": "EAI-R029", "reason": "not_required_by_profile"} in low["evaluation_scope"]["rules_not_decided"]
    assert "EAI-R029" in high["evaluation_scope"]["rules_decided"]
    mastery = yaml.safe_load((DEFAULT_ROOT / "examples/protection/ai-product-mastery-invalid.yaml").read_text())
    out = validate_case(mastery, "CP-03", canon)
    assert out["conformance"] == "conformant"
    reasons = {x["rule"]: x["reason"] for x in out["evaluation_scope"]["rules_not_decided"]}
    assert reasons["EAI-R007"] == "hybrid_judgement_not_supplied"
    assert reasons["EAI-R008"] == "hybrid_judgement_not_supplied"
    assert reasons["EAI-R010"] == "applicability_undetermined"


def test_local_case_microstructures_and_reserved_references(canon):
    doc = case()
    micros = doc["actors"][0]["core_actions"][0]["microstructures"]
    micros[0]["id"] = "LOCAL-MS-ILLUSTRATIVE"
    out = validate_case(doc, "CP-02", canon)
    assert out["conformance"] == "conformant" and "EAI-D026" not in codes(out)
    micros.append(copy.deepcopy(micros[0]))
    assert "refval:duplicate_id" in codes(validate_case(doc, "CP-02", canon))
    micros.pop()
    micros[0]["id"] = "MS-DOES-NOT-EXIST"
    assert "EAI-D026" in codes(validate_case(doc, "CP-02", canon))
    registry_item = {"id": "LOCAL-MS-ILLUSTRATIVE", "label": "local", "description": "local only"}
    assert validate_case(registry_item, "CP-05", canon)["conformance"] == "non_conformant"


def test_standalone_protection_assessment_scope(canon):
    doc = {"dimensions": [{"requirement_id": "PRT-03", "status": "delegable", "bases": [],
                           "rationale": "Explicit bounded rationale."}]}
    out = validate_case(doc, "CP-07", canon)
    assert out["conformance"] == "conformant"
    assert "EAI-R029" in out["evaluation_scope"]["rules_decided"]
    assert {"rule": "EAI-R027", "reason": "not_applicable"} in out["evaluation_scope"]["rules_not_decided"]
    doc["dimensions"][0]["rationale"] = None
    assert "EAI-D023" in codes(validate_case(doc, "CP-07", canon))
    doc["dimensions"][0]["status"] = "unknown"
    out = validate_case(doc, "CP-07", canon)
    assert out["information_state"] == "contains_unknowns"
    assert out["retained_unknowns"] == [{"path": "$.dimensions[0].status"}]


def test_declaration_reports_unverified_capabilities(canon):
    declaration = {"artifact_type": "implementation_declaration", "implementation_id": "unverified",
                   "standard_version": canon.version, "supported_profiles": ["CP-01", "CP-02", "CP-03", "CP-04", "CP-05", "CP-07", "CP-08"],
                   "structured_diagnostics": True, "unsupported_optional_semantics": [],
                   "protection_assessment_schema_support": True, "evaluation_scope_reported": True}
    out = validate_case(declaration, "CP-06", canon)
    assert out["conformance"] == "conformant"
    assert out["extensions"][0]["data"]["full_profile_evaluated"] is False
    scope = out["evaluation_scope"]
    assert "CP-06:evaluation_scope_reported" in scope["requirements_decided"]
    assert {"requirement": "CP-06:structured_diagnostics", "reason": "not_supported"} in scope["requirements_not_decided"]
    assert {"requirement": "CP-06:protection_assessment_schema_support", "reason": "not_supported"} in scope["requirements_not_decided"]
    del out["evaluation_scope"]
    assert not canon.result_validator.is_valid(out)


def main():
    canon = Canon(DEFAULT_ROOT)
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    failed = 0
    for test in tests:
        try:
            test(canon)
            print(f"[pass] {test.__name__}")
        except AssertionError as exc:
            failed += 1
            print(f"[FAIL] {test.__name__}: {exc}")
    print(f"\n{len(tests) - failed} of {len(tests)} self-tests passed.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
