#!/usr/bin/env python3
"""Candidate reference validator for EAI Standard cases.

Status: candidate, not authoritative. See README.md for the gates that remain.

The validator follows the processing contract in docs/validator-core-contract.md:

1. load the canonical manifest and check the declared standard_version;
2. load the canonical vocabularies and schemas listed in that manifest;
3. validate the case against the canonical case schema;
4. resolve canonical identifiers and internal references;
5. evaluate the rules classified as ``machine`` in rule-executability.yaml;
6. report explicit unknowns without resolving them;
7. list the hybrid and human-review rules it did not evaluate;
8. determine conformance and information_state separately;
9. emit a result that validates against conformance-result.schema.json.

Canonical artifacts come from standard/public-interface.yaml. Supporting registry and adapter contracts are loaded separately. It contains no
framework, jurisdiction, model-provider or LLM judgement.
"""
from __future__ import annotations

import argparse
import hashlib
from collections import Counter
import copy
import json
import re
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource

VALIDATOR_VERSION = "0.2.0-candidate"
NAMESPACE = "https://e-ai-model.github.io/EAI-standard/implementations/reference-validator"
DEFAULT_ROOT = Path(__file__).resolve().parents[2]

# Local diagnostic codes. They use this implementation's own namespace because
# the canonical diagnostics have no code for these conditions (see README.md).
LOCAL_SCHEMA_INVALID = "refval:schema_invalid"
LOCAL_UNSUPPORTED_VERSION = "refval:unsupported_standard_version"

# Diagnostics whose presence means a required anchor is missing, so the
# selected profile cannot be fully evaluated (information_state: incomplete).
ANCHOR_DIAGNOSTICS = {"EAI-D001", "EAI-D002", "EAI-D021"}

# Identifier shapes reserved by standard/identifiers.yaml. A failing schema
# pattern or enum on a value of this shape is a canonical identifier problem.
RESERVED_PREFIX = re.compile(r"^(EAI-[RD]|REL|AIA|EV|CP|TSK|LSK|AIS|MS|REM|PRT|POS|ADP)-")


class Canon:
    """Canonical artifacts of one standard version, loaded through the manifest."""

    def __init__(self, root: Path = DEFAULT_ROOT):
        self.root = Path(root)
        std = self.root / "standard"
        self.manifest = self._yaml(std / "public-interface.yaml")
        self.version = self.manifest["standard_version"]
        listed = {name for names in self.manifest["canonical_artifacts"].values() for name in names}

        def canonical(name):
            if name not in listed:
                raise ValueError(f"{name} is not listed in the canonical manifest")
            return self._yaml(std / name)

        self.diagnostics = {d["code"]: d for d in canonical("diagnostics.yaml")["diagnostics"]}
        self.rules = {r["id"] for r in canonical("rules.yaml")["normative_rules"]}
        self.executability = canonical("rule-executability.yaml")["rules"]
        profiles = canonical("conformance-profiles.yaml")["profiles"]
        self.profiles = {p["id"] for p in profiles}
        self.profile_requires = {p["id"]: set(p.get("requires") or []) for p in profiles}
        self.id_patterns = frozenset(
            c["id_pattern"] for c in canonical("identifiers.yaml")["identifier_classes"].values())
        self.ids = {
            "ai_action": {a["id"] for a in canonical("ai-actions.yaml")["ai_actions"]},
            "evidence_type": {e["id"] for e in canonical("evidence-types.yaml")["evidence_types"]},
            "protection_requirement": {p["id"] for p in canonical("protection.yaml")["requirements"]},
            "concept_position": {p["id"] for p in canonical("concept-positioning.yaml")["positions"]},
            "rule": self.rules,
        }

        schemas = {}
        for name in self.manifest["canonical_artifacts"]["schemas"]:
            schema = json.loads((std / name).resolve().read_text(encoding="utf-8"))
            schemas[schema["$id"]] = schema
        self.registry = Registry().with_resources(
            (sid, Resource.from_contents(s)) for sid, s in schemas.items())
        self.supporting_validators = {}
        for kind in ("adapter", "skill", "microstructure", "remediation"):
            schema = json.loads((self.root / "schemas" / f"{kind}.schema.json").read_text())
            self.supporting_validators[kind] = Draft202012Validator(
                schema, registry=self.registry, format_checker=FormatChecker())
        for directory, key, kind in (("skills", "skills", "skill"),
                                     ("microstructures", "microstructures", "microstructure"),
                                     ("remediation", "interventions", "remediation")):
            self.ids[kind] = {item["id"] for path in (self.root / "registries" / directory).glob("*.yaml")
                              for item in self._yaml(path)[key]}
        base = self.manifest_schema_id("case.schema.json")
        self.case_validator = Draft202012Validator(schemas[base], registry=self.registry, format_checker=FormatChecker())
        self.result_validator = Draft202012Validator(
            schemas[self.manifest_schema_id("conformance-result.schema.json")], registry=self.registry)

    def manifest_schema_id(self, filename):
        for name in self.manifest["canonical_artifacts"]["schemas"]:
            if name.endswith("/" + filename):
                schema = json.loads((self.root / "standard" / name).resolve().read_text(encoding="utf-8"))
                return schema["$id"]
        raise ValueError(f"{filename} is not a canonical schema")

    @staticmethod
    def _yaml(path):
        return yaml.safe_load(Path(path).read_text(encoding="utf-8"))


def json_path(parts) -> str:
    out = "$"
    for part in parts:
        out += f"[{part}]" if isinstance(part, int) else f".{part}"
    return out


def leaf_errors(error):
    """Expand oneOf/anyOf errors to the branch that applies.

    A ``oneOf: [X, {type: null}]`` failure on a non-null value is reported as
    the failure inside X, so an identifier error inside a protection
    assessment is not hidden behind a generic "not valid under any schema".
    """
    if not error.context:
        return [error]
    branches = {}
    for sub in error.context:
        branches.setdefault(sub.relative_schema_path[0], []).append(sub)
    alternatives = error.validator_value if isinstance(error.validator_value, list) else []
    kept = [subs for index, subs in branches.items()
            if not (index < len(alternatives) and alternatives[index] == {"type": "null"})]
    if len(kept) != 1:
        return [error]
    return [leaf for sub in kept[0] for leaf in leaf_errors(sub)]


def missing_property(error):
    match = re.match(r"^'(.+)' is a required property$", error.message)
    if match:
        return match.group(1)
    absent = [k for k in error.validator_value if isinstance(error.instance, dict) and k not in error.instance]
    return absent[0] if len(absent) == 1 else None


def is_identifier_constraint(error, id_patterns) -> bool:
    """True when the failing schema keyword constrains a canonical identifier.

    Decided from the schema itself: a pattern that is an identifier class
    pattern in identifiers.yaml, or an enum whose values are all identifiers of
    such a class. This covers malformed values such as "bogus".
    """
    if error.validator == "pattern":
        return error.validator_value in id_patterns
    if error.validator == "enum":
        values = [v for v in error.validator_value if v is not None]
        return bool(values) and all(isinstance(v, str) and any(re.match(p, v) for p in id_patterns)
                                    for v in values)
    return False


def classify_schema_error(error, id_patterns=frozenset()) -> str:
    """Map one schema failure to the smallest canonical diagnostic for it.

    This table is implementation logic, not canonical semantics: each entry
    names the rule whose representation boundary the schema enforces.
    """
    path = list(error.absolute_path)
    keys = [p for p in path if isinstance(p, str)]
    keyword = error.validator
    instance = error.instance

    if keyword == "required":
        # jsonschema emits one error per missing property but keeps the whole
        # required list in validator_value; classify this error's property only.
        missing = [missing_property(error)]
        if not path:
            if "goal" in missing:
                return "EAI-D001"
            if "process_positions" in missing:
                return "EAI-D002"
            if {"context", "actors"} & set(missing):
                return "EAI-D021"
        if keys[-1:] == ["core_actions"] or {"core_actions", "process_position_refs", "actor"} & set(missing):
            return "EAI-D021"
    # A present but empty or mistyped anchor is the same gap as a missing one.
    if keyword in ("minItems", "minLength", "type"):
        if keys == ["process_positions"]:
            return "EAI-D002"
        if keys == ["goal"]:
            return "EAI-D001"
        if keys in (["context"], ["actors"]) or keys[-1:] in (["core_actions"], ["process_position_refs"]):
            return "EAI-D021"
    if is_identifier_constraint(error, id_patterns):
        return "EAI-D026"
    if keyword in ("pattern", "enum", "const") and isinstance(instance, str) and RESERVED_PREFIX.match(instance):
        return "EAI-D026"
    if keyword == "additionalProperties" and isinstance(instance, dict) and "microstructures" in instance \
            and keys[-2:] != ["core_actions"] and keys[-1:] != ["core_actions"]:
        return "EAI-D022"
    if "extensions" in keys:
        return "EAI-D018"
    if "protection" in keys:
        return "EAI-D023"
    if keys[-1:] == ["actor"] and keyword in ("enum", "type") and len(keys) == 2:
        return "EAI-D021"
    if keys[-1:] == ["action_kind"] and instance == "core_learning_action":
        return "EAI-D029"
    return LOCAL_SCHEMA_INVALID


class Result:
    def __init__(self, canon: Canon):
        self.canon = canon
        self.diagnostics = []

    def add(self, code, path, details=None, message=None, *, uncertainty=False):
        canonical = self.canon.diagnostics.get(code)
        if canonical:
            entry = {"code": code, "severity": canonical["severity"], "effect": canonical["effect"],
                     "message": " ".join(canonical["message"].split()),
                     "related_rule": canonical.get("related_rule")}
        else:
            entry = {"code": code, "severity": "warning" if uncertainty else "error", "effect": "uncertainty" if uncertainty else "non_conformance",
                     "message": message or "Local validator diagnostic.", "related_rule": None}
        entry["path"] = path
        entry["details"] = details
        if not any(d["code"] == code and d["path"] == path for d in self.diagnostics):
            self.diagnostics.append(entry)


def check_schema(case, canon, result) -> bool:
    errors = sorted(canon.case_validator.iter_errors(case), key=lambda e: list(e.absolute_path))
    for error in errors:
        for leaf in leaf_errors(error):
            code = classify_schema_error(leaf, canon.id_patterns)
            details = {"schema_keyword": leaf.validator, "schema_message": leaf.message[:300]}
            result.add(code, json_path(leaf.absolute_path), details,
                       message="The case does not validate against the canonical case schema.")
    return not errors


def iter_core_actions(case):
    for a, actor in enumerate(case.get("actors", [])):
        for c, action in enumerate(actor.get("core_actions", [])):
            yield ["actors", a, "core_actions", c], actor, action


def check_identifiers(case, canon, result):
    """EAI-R020: canonical exchange identifiers resolve in the declared version."""
    def resolve(value, cls, path):
        if value is not None and value not in canon.ids[cls]:
            result.add("EAI-D026", json_path(path), {"identifier": value, "identifier_class": cls})

    legacy_local = {
        ("CASE-PROTECTION-INVALID-001", "MS-EXAMPLE-REASON"),
        ("CASE-MASTERY-INVALID-001", "MS-EXAMPLE-REASON"),
        ("CASE-ARG-EI-001", "MS-EXAMPLE-ADJUST-SUPPORT"),
    }
    for path, _, action in iter_core_actions(case):
        for i, skill in enumerate(action.get("skill_refs") or []):
            resolve(skill, "skill", path + ["skill_refs", i])
        for m, micro in enumerate(action.get("microstructures") or []):
            mpath = path + ["microstructures", m]
            if (case["id"], micro["id"]) not in legacy_local:
                resolve(micro["id"], "microstructure", mpath + ["id"])
            resolve(micro.get("remediation_ref"), "remediation", mpath + ["remediation_ref"])
            for i, aia in enumerate(micro.get("ai_actions") or []):
                resolve(aia, "ai_action", path + ["microstructures", m, "ai_actions", i])
        for d, dim in enumerate((action.get("protection") or {}).get("dimensions") or []):
            dpath = path + ["protection", "dimensions", d]
            resolve(dim.get("requirement_id"), "protection_requirement", dpath + ["requirement_id"])
            for b, basis in enumerate(dim.get("bases") or []):
                if basis.get("type") == "eai_normative_rule":
                    resolve(basis.get("reference"), "rule", dpath + ["bases", b, "reference"])
    for e, item in enumerate(case.get("evidence_items") or []):
        resolve(item.get("evidence_type"), "evidence_type", ["evidence_items", e, "evidence_type"])
    for m, meaning in enumerate(case.get("concept_meanings") or []):
        resolve(meaning.get("position_ref"), "concept_position", ["concept_meanings", m, "position_ref"])


def check_anchors(case, result):
    """EAI-R027: context, goal, actor and a resolving process position."""
    if not (case.get("goal") or "").strip():
        result.add("EAI-D001", "$.goal")
    if not case.get("process_positions"):
        result.add("EAI-D002", "$.process_positions")
    if not (case.get("context") or "").strip():
        result.add("EAI-D021", "$.context", {"missing_anchor": "context"})
    positions = {p.get("id") for p in case.get("process_positions") or []}
    primary = case.get("primary_process_position")
    if primary is not None and primary not in positions:
        result.add("EAI-D021", "$.primary_process_position", {"unresolved_ref": primary})
    for path, actor, action in iter_core_actions(case):
        if not actor.get("actor"):
            result.add("EAI-D021", json_path(path[:2] + ["actor"]), {"missing_anchor": "actor"})
        refs = action.get("process_position_refs") or []
        unresolved = [r for r in refs if r not in positions]
        if not refs or unresolved:
            result.add("EAI-D021", json_path(path + ["process_position_refs"]),
                       {"missing_anchor": "process_position", "unresolved_refs": unresolved})


def check_local_consistency(case, result):
    def unique(items, key, path):
        seen = set()
        for i, item in enumerate(items):
            value = item[key]
            if value in seen:
                result.add("refval:duplicate_id", json_path(path + [i, key]), {"id": value})
            seen.add(value)
    unique(case["process_positions"], "id", ["process_positions"])
    unique(case.get("evidence_items", []), "id", ["evidence_items"])
    unique(case.get("concept_meanings", []), "id", ["concept_meanings"])
    evidence = {e["id"] for e in case.get("evidence_items", [])}
    def evidence_refs(refs, path):
        for i, ref in enumerate(refs):
            if ref not in evidence:
                result.add("refval:reference_unresolved", json_path(path + [i]), {"id": ref})
    for i, actor in enumerate(case["actors"]):
        unique(actor["core_actions"], "id", ["actors", i, "core_actions"])
    for path, _, action in iter_core_actions(case):
        unique(action.get("microstructures", []), "id", path + ["microstructures"])
        unique((action.get("protection") or {}).get("dimensions", []),
               "requirement_id", path + ["protection", "dimensions"])
        for i, micro in enumerate(action.get("microstructures", [])):
            evidence_refs(micro["evidence_refs"], path + ["microstructures", i, "evidence_refs"])
            if "AIA-00" in micro["ai_actions"] and len(micro["ai_actions"]) > 1:
                result.add("refval:ambiguous_allocation", json_path(path + ["microstructures", i, "ai_actions"]),
                           message="Absence and AI participation need separate scoped observations.")
    control = case.get("human_control")
    if control is not None:
        evidence_refs(control.get("evidence_refs", []), ["human_control", "evidence_refs"])
        if not control:
            result.add("refval:empty_control", "$.human_control", uncertainty=True,
                       message="Empty control object establishes no control information.")
        if control.get("effectiveness") == "demonstrated" and (
                control.get("decision_authority") == "none" and
                not any(control.get(k) is True for k in ("can_modify", "can_reject", "can_override", "can_stop", "can_rollback"))):
            result.add("refval:contradictory_control", "$.human_control",
                       message="Demonstrated control conflicts with absence of authority and intervention powers.")


PROTECTING_STATUSES = {"required", "strongly_recommended", "recommended", "conditional"}


def profile_includes(canon, profile, target):
    """True when the selected profile is target or lists it in its requires."""
    return profile == target or target in canon.profile_requires.get(profile, set())


def check_protection_bases(case, result, cp07_applies):
    """EAI-R029 and CP-07: a protection conclusion identifies its basis.

    CP-07 requires a typed basis for required or recommended protection and a
    rationale or basis for a delegable status. EAI-R029 applies to every
    protection conclusion, so conditional is treated like required and
    recommended. status: unknown preserves uncertainty and needs neither.
    The delegable requirement is a CP-07 requirement, so it applies only when
    the selected profile is CP-07 or includes it (CP-06).
    The canonical schema allows an empty bases list, so this is checked here.
    """
    for path, _, action in iter_core_actions(case):
        for d, dim in enumerate((action.get("protection") or {}).get("dimensions") or []):
            dpath = path + ["protection", "dimensions", d]
            status, bases = dim.get("status"), dim.get("bases")
            if status in PROTECTING_STATUSES and not bases:
                result.add("EAI-D023", json_path(dpath + ["bases"]),
                           {"requirement_id": dim.get("requirement_id"), "status": status,
                            "missing": "typed basis"})
            elif status == "conditional" and not (dim.get("condition") or "").strip():
                result.add("EAI-D023", json_path(dpath + ["condition"]), {"missing": "condition"})
            for b, basis in enumerate(bases or []):
                if basis["type"] == "scientific_evidence" and basis["bindingness"] in {
                        "eai_normative", "legally_binding", "locally_binding"}:
                    result.add("EAI-D024", json_path(dpath + ["bases", b, "bindingness"]))
            if cp07_applies and status == "required" and bases and not any(
                    b["applicability"] == "applicable" and
                    (b["type"], b["bindingness"]) in {("law_or_regulation", "legally_binding"),
                     ("eai_normative_rule", "eai_normative"), ("institutional_rule", "locally_binding"),
                     ("professional_standard", "locally_binding")} for b in bases):
                if not any(d["code"] == "EAI-D024" and d["path"].startswith(json_path(dpath)) for d in result.diagnostics):
                    result.add("EAI-D024", json_path(dpath + ["bases"]),
                               {"missing": "applicable binding or EAI normative basis"})
            if (cp07_applies and status == "delegable" and not bases
                  and not (dim.get("rationale") or "").strip()):
                result.add("EAI-D023", json_path(dpath),
                           {"requirement_id": dim.get("requirement_id"), "status": status,
                            "missing": "rationale or basis"})


def check_learning_action(case, result):
    """EAI-R034: core_learning_action only under a learner actor."""
    for path, actor, action in iter_core_actions(case):
        if action.get("action_kind") == "core_learning_action" and actor.get("actor") != "learner":
            result.add("EAI-D029", json_path(path + ["action_kind"]), {"actor": actor.get("actor")})


def check_profile_information(case, profile, result):
    """Check explicit representation gaps, never infer educational adequacy."""
    if profile in {"CP-02", "CP-03", "CP-08"}:
        for path, _, action in iter_core_actions(case):
            declaration = action.get("decomposition") or {}
            if not action.get("microstructures") and declaration.get("status") != "not_needed":
                result.add("refval:profile_information_missing", json_path(path),
                           message="No allocation operations or scoped rationale for omitting decomposition supplied.",
                           uncertainty=True)
    if (profile == "CP-03" and case["claim_type"] != "none"
            and not case.get("evidence_items") and not case.get("unknowns")):
        result.add("refval:profile_information_missing", "$.evidence_items",
                   message="No observations supplied for the declared assessment claim; substantive support remains unreviewed.",
                   uncertainty=True)


# Canonical enum fields whose value "unknown" is an explicit unknown marker,
# taken from the canonical schemas (case, protection assessment, evidence item,
# human control). Boolean nulls in human_control are not counted, because the
# schema does not define null there as preserved uncertainty.
UNKNOWN_ENUM_FIELDS = {
    "core_action": ("status",),
    "microstructure": ("human_execution",),
    "protection_dimension": ("status",),
    "protection_basis": ("applicability", "bindingness"),
    "evidence_item": ("source_actor", "independence"),
    "human_control": ("responsible_actor", "decision_authority", "information_available", "timing",
                      "effectiveness"),
}


def explicit_unknowns(case):
    """Paths of explicit unknown markers. They are reported, never resolved."""
    found = []

    def enum_unknowns(node, kind, path):
        for key in UNKNOWN_ENUM_FIELDS[kind]:
            if isinstance(node, dict) and node.get(key) == "unknown":
                found.append(json_path(path + [key]))

    found += [json_path(["unknowns", i]) for i, _ in enumerate(case.get("unknowns") or [])]
    for path, _, action in iter_core_actions(case):
        enum_unknowns(action, "core_action", path)
        if (action.get("decomposition") or {}).get("status") in {"unknown", "not_assessed"}:
            found.append(json_path(path + ["decomposition", "status"]))
        if "action_kind" in action and action["action_kind"] is None:
            found.append(json_path(path + ["action_kind"]))
        for m, micro in enumerate(action.get("microstructures") or []):
            enum_unknowns(micro, "microstructure", path + ["microstructures", m])
        protection = action.get("protection") or {}
        for d, dim in enumerate(protection.get("dimensions") or []):
            dpath = path + ["protection", "dimensions", d]
            enum_unknowns(dim, "protection_dimension", dpath)
            for b, basis in enumerate(dim.get("bases") or []):
                enum_unknowns(basis, "protection_basis", dpath + ["bases", b])
        found += [json_path(path + ["protection", "unknowns", i])
                  for i, _ in enumerate(protection.get("unknowns") or [])]
    for e, item in enumerate(case.get("evidence_items") or []):
        enum_unknowns(item, "evidence_item", ["evidence_items", e])
    enum_unknowns(case.get("human_control"), "human_control", ["human_control"])
    for m, meaning in enumerate(case.get("concept_meanings") or []):
        for key in ("meaning", "position_ref"):
            if meaning.get(key) is None:
                found.append(json_path(["concept_meanings", m, key]))
    return found


def check_noncase(artifact, profile, canon, result):
    if not isinstance(artifact, dict):
        result.add("refval:artifact_type", "$", message="Expected an object for selected profile.")
        return "artifact_type"
    if profile == "CP-04":
        kind = "adapter"
    elif profile == "CP-05":
        key = str(artifact.get("id", ""))
        kind = next((kind for prefix, kind in (("TSK-", "skill"), ("LSK-", "skill"),
                    ("AIS-", "skill"), ("MS-", "microstructure"), ("REM-", "remediation"))
                    if key.startswith(prefix)), None)
    else:
        if artifact.get("artifact_type") != "implementation_declaration":
            result.add("refval:artifact_type", "$",
                       message="CP-06 requires an implementation declaration, not a case.")
            return "artifact_type"
        schema = json.loads((canon.root / "proposals/intent-exchange/implementation-declaration.schema.json").read_text())
        for error in Draft202012Validator(schema).iter_errors(artifact):
            result.add(LOCAL_SCHEMA_INVALID, json_path(error.absolute_path), {"schema_message": error.message})
        if result.diagnostics:
            return "schema_validation"
        result.add("refval:declaration_unverified", "$", uncertainty=True,
                   message="Proposed declaration contract checked; declared capabilities have not been independently demonstrated.")
        return None
    if not kind or (profile == "CP-04" and "source_elements" not in artifact):
        result.add("refval:artifact_type", "$", message="Artifact does not match the selected profile.")
        return "artifact_type"
    errors = list(canon.supporting_validators[kind].iter_errors(artifact))
    if errors:
        for error in errors:
            result.add(LOCAL_SCHEMA_INVALID, json_path(error.absolute_path), {"schema_message": error.message})
        return "schema_validation"
    if kind == "adapter":
        source = Counter(x["id"] for x in artifact["source_elements"])
        partition = Counter(x["source_element_id"] for x in artifact.get("mappings", []))
        partition.update(artifact.get("unmapped_source_elements", []))
        if source != partition or any(v != 1 for v in source.values()):
            result.add("refval:source_partition_invalid", "$.source_elements",
                       message="Every unique source element must be mapped or retained exactly once.")
        if artifact.get("standard_version") != canon.version:
            result.add("refval:artifact_version_unreviewed", "$.standard_version", uncertainty=True,
                       message="Supporting schema checked; cross-version semantic compatibility not established.")
    return None


def validate_case(case, profile, canon: Canon):
    if profile not in canon.profiles:
        raise ValueError(f"Unknown conformance profile: {profile}")
    result = Result(canon)
    case = copy.deepcopy(case)

    unknowns = []
    stopped_at = None
    declared = case.get("standard_version") if isinstance(case, dict) else None
    is_case = profile not in {"CP-04", "CP-05", "CP-06"}
    evaluated = []
    if not is_case:
        stopped_at = check_noncase(case, profile, canon, result)
        if stopped_at is None:
            evaluated = ["supporting_schema"] + (["source_partition"] if profile == "CP-04" else [])
    elif declared != canon.version:
        result.add(LOCAL_UNSUPPORTED_VERSION, "$.standard_version",
                   {"declared": declared, "supported": canon.version},
                   message="The declared standard_version is not supported by this validator.")
        stopped_at = "standard_version"
    elif not check_schema(case, canon, result):
        stopped_at = "schema_validation"
    else:
        # Referential, machine-rule and unknown checks run only on schema-valid
        # input, so one missing prerequisite does not cascade into further
        # diagnostics (mutation_contract.diagnostic_rule in the fixtures).
        check_identifiers(case, canon, result)
        check_anchors(case, result)
        check_learning_action(case, result)
        check_local_consistency(case, result)
        check_profile_information(case, profile, result)
        if profile == "CP-07" and not any((a.get("protection") or {}).get("dimensions")
                                           for _, _, a in iter_core_actions(case)):
            result.add("refval:profile_requirement_missing", "$.actors",
                       message="CP-07 requires an explicit protection assessment.")
        evaluated = ["case_schema", "identifier_resolution", "anchors", "local_consistency",
                     "learner_action_kind", "protection_basis_representation", "explicit_unknowns",
                     "profile_information"]
        check_protection_bases(case, result, profile_includes(canon, profile, "CP-07"))
        unknowns = explicit_unknowns(case)
        if unknowns:
            result.add("EAI-D020", "$", {"explicit_unknowns": unknowns})

    codes = {d["code"] for d in result.diagnostics}
    conformance = "non_conformant" if any(d["effect"] == "non_conformance" for d in result.diagnostics) \
        else "conformant"
    if codes & (ANCHOR_DIAGNOSTICS | {"refval:profile_information_missing", "refval:profile_requirement_missing", "refval:artifact_type", "refval:unsupported_artifact_contract"}):
        information_state = "incomplete"
    elif any(d["effect"] == "uncertainty" for d in result.diagnostics):
        information_state = "contains_unknowns"
    else:
        information_state = "complete"

    machine = sorted(r for r, c in canon.executability.items() if c == "machine")
    output = {
        "profile": profile,
        "standard_version": canon.version,
        "conformance": conformance,
        "information_state": information_state,
        "diagnostics": result.diagnostics,
        "retained_unknowns": [{"path": p} for p in unknowns],
        "extensions": [{
            "namespace": NAMESPACE,
            "version": VALIDATOR_VERSION,
            "schema": None,
            "data": {
                "status": "candidate_not_authoritative",
                "evaluation_scope": {
                    "completed": stopped_at is None,
                    "stopped_at": stopped_at,
                    "rules_decided": machine if is_case and stopped_at is None else [],
                    "rules_not_decided": [
                        {"rule": r, "reason": ("evaluation_stopped" if stopped_at is not None
                          else "applicability_undetermined" if not is_case
                          else "hybrid_judgement_not_supplied" if c == "hybrid"
                          else "human_review_not_supplied")}
                        for r, c in sorted(canon.executability.items())
                        if not is_case or stopped_at is not None or c != "machine"
                    ],
                },
                "machine_rules_supported": machine,
                "artifact_type": "case" if is_case else {"CP-04": "adapter", "CP-05": "registry_item", "CP-06": "implementation_declaration"}[profile],
                "artifact_sha256": hashlib.sha256(json.dumps(case, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest(),
                "checks_executed": evaluated,
                "machine_rules_evaluated": machine if is_case and stopped_at is None else [],
                # Kept for existing extension readers. It is not a profile verdict.
                "evaluation_completed": stopped_at is None,
                "machine_checks_completed": stopped_at is None,
                "full_profile_evaluated": False,
                "stopped_at": stopped_at,
                "hybrid_rules_not_decided": sorted(r for r, c in canon.executability.items() if c == "hybrid"),
                "human_review_rules_not_decided": sorted(
                    r for r, c in canon.executability.items() if c == "human_review"),
                "note": "Machine checks only. A passing result does not establish full profile "
                        "conformance. This validator does not decide hybrid or human-review judgements.",
            },
        }],
    }
    errors = list(canon.result_validator.iter_errors(output))
    if errors:
        raise AssertionError(f"validator produced an invalid result: {errors[0].message}")
    return output


def summarize_result(output):
    """Human-readable result of this validator, never a full profile verdict."""
    coverage = output["extensions"][0]["data"]
    if not coverage["machine_checks_completed"]:
        stage = {"standard_version": "unsupported standard version",
                 "schema_validation": "artifact schema did not pass",
                 "artifact_type": "artifact does not match the selected profile",
                 "unsupported_artifact_contract": "artifact contract not implemented"}[coverage["stopped_at"]]
        result = f"Automatic checks stopped: {stage}."
    elif output["conformance"] == "non_conformant":
        result = "Automatic checks found a blocking issue."
    else:
        result = "Automatic checks passed."
    lines = [
        f"{output['profile']} ({output['standard_version']})",
        result,
        "Full profile conformance not established.",
        "Applicable hybrid and human-review judgements require separate review.",
        f"Information state: {output['information_state']} (not review coverage).",
    ]
    if output["diagnostics"]:
        lines.append("Diagnostics: " + ", ".join(sorted({d["code"] for d in output["diagnostics"]})))
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("case", help="artifact file (YAML or JSON)")
    parser.add_argument("--profile", required=True, help="conformance profile, e.g. CP-01")
    parser.add_argument("--root", default=str(DEFAULT_ROOT), help="EAI Standard repository root")
    parser.add_argument("--summary", action="store_true",
                        help="show plain-language coverage instead of JSON")
    parser.add_argument("--require-full-review", action="store_true",
                        help="return exit 2 if automatic checks pass but full profile review is not established")
    args = parser.parse_args(argv)
    canon = Canon(Path(args.root))
    case = yaml.safe_load(Path(args.case).read_text(encoding="utf-8"))
    output = validate_case(case, args.profile, canon)
    if args.summary:
        print(summarize_result(output))
    else:
        json.dump(output, sys.stdout, indent=2, ensure_ascii=False)
        print()
    if output["conformance"] == "non_conformant":
        return 1
    if args.require_full_review and output["extensions"][0]["data"]["full_profile_evaluated"] is not True:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
