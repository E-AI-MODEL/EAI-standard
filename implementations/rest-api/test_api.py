"""REST transport tests against the reference validator and repository fixtures."""
import copy
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml
from fastapi.encoders import jsonable_encoder
from fastapi.testclient import TestClient

from app import DEFAULT_ROOT, MAX_BYTES, MAX_DEPTH, SOURCE_DIRS, create_app


ROOT = DEFAULT_ROOT


def read_yaml(path):
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def learning_case():
    return read_yaml("examples/semantic-alignment/meaning-split-valid.yaml")


def diagnostics(body):
    return {entry["code"] for entry in body["diagnostics"]}


def scope(body):
    # Pre-0.6 reference results store scope in the implementation extension.
    # From 0.6 the result must expose the same coverage in the canonical field.
    if "evaluation_scope" in body:
        return body["evaluation_scope"]
    if body["standard_version"] == "0.6.0":
        raise AssertionError("0.6 result omitted the canonical evaluation_scope")
    return body["extensions"][0]["data"]["evaluation_scope"]


class RESTTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.api = create_app(ROOT)
        cls.client_context = TestClient(cls.api)
        cls.client = cls.client_context.__enter__()
        cls.source = cls.api.state.source

    @classmethod
    def tearDownClass(cls):
        cls.client_context.__exit__(None, None, None)

    def test_browser_examples_match_rest_reference(self):
        if self.source.version != "0.6.0":
            self.skipTest("Browser workbench is pinned to 0.6.0")
        for path in ("examples/edi-2.0/guided-practice-valid.yaml", "examples/edi-2.0/small-closure-ai-takeover.yaml", "examples/pedagogical/mentor-conversation-valid.yaml"):
            with self.subTest(path=path):
                self.equivalent("CP-03", read_yaml(path))

    def equivalent(self, profile, document):
        expected = self.source.validator.validate_case(
            document, profile, self.source.canon,
        )
        response = self.client.post(f"/validate/profile/{profile}", json=document)
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(body, expected, "REST modified the reference result")
        self.source.canon.result_validator.validate(body)
        self.assertEqual(response.headers["X-EAI-Standard-Version"], self.source.version)
        self.assertEqual(response.headers["X-EAI-Source-SHA256"], self.source.sha256)
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertNotIn("valid", body)
        self.assertNotIn("schema_valid", body)
        if body["standard_version"] == "0.6.0":
            # The 0.6 release reports coverage canonically, not just in an
            # implementation-specific extension. Do not copy its decisions here.
            coverage = scope(body)
            all_rules = (coverage["rules_decided"]
                         + [item["rule"] for item in coverage["rules_not_decided"]])
            self.assertEqual(len(all_rules), len(set(all_rules)))
            self.assertEqual(set(all_rules), set(self.source.canon.executability))
        return body

    def test_source_identity_and_pin(self):
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["standard_version"], self.source.manifest["standard_version"])
        self.assertEqual(body["source_sha256"], response.headers["X-EAI-Source-SHA256"])
        self.assertRegex(body["source_sha256"], "^[0-9a-f]{64}$")
        expected_headers = {
            "X-EAI-Expected-Standard-Version": body["standard_version"],
            "X-EAI-Expected-Source-SHA256": body["source_sha256"],
        }
        self.assertEqual(self.client.get("/standard", headers=expected_headers).status_code, 200)
        self.assertEqual(self.client.get("/health", headers={
            "X-EAI-Expected-Standard-Version": "older-version"
        }).status_code, 409)
        self.assertEqual(self.client.post("/validate/profile/CP-01", json=learning_case(), headers={
            "X-EAI-Expected-Source-SHA256": "0" * 64
        }).status_code, 409)

    def test_every_manifest_artifact_is_exposed(self):
        manifest = self.client.get("/standard/public-interface").json()
        self.assertEqual(manifest, self.source.manifest)
        artifacts = self.client.get("/standard").json()["artifacts"]
        for family, members in manifest["canonical_artifacts"].items():
            for member in members:
                if family == "schemas":
                    response = self.client.get(f"/schemas/{Path(member).name}")
                    self.assertEqual(response.status_code, 200, member)
                    self.assertEqual(response.json(), self.source.schemas[Path(member).name])
                else:
                    route = Path(member).stem
                    self.assertIn(route, artifacts)
                    response = self.client.get(f"/standard/{route}")
                    self.assertEqual(response.status_code, 200, member)
                    if Path(member).suffix == ".md":
                        self.assertEqual(response.text, self.source.artifacts[route][1])
                    else:
                        self.assertEqual(response.json(), jsonable_encoder(self.source.artifacts[route][1]))
        listing = self.client.get("/schemas").json()
        self.assertEqual({s["name"] for s in listing if s["canonical"]}, self.source.canonical_schemas)
        self.assertEqual({s["name"] for s in listing}, set(self.source.schemas))
        self.assertEqual(self.client.get("/profiles").json()["profile_dispatch"], self.source.profiles)

    def test_definition_by_term(self):
        document = self.client.get("/standard/definitions").json()
        selected = self.client.get("/standard/definitions/core_learning_action")
        self.assertEqual(selected.status_code, 200)
        self.assertEqual(selected.json(), {
            "term": "core_learning_action", **document["terms"]["core_learning_action"],
        })
        self.assertEqual(self.client.get("/standard/definitions/does-not-exist").status_code, 404)

    def test_schema_structure_and_local_ref(self):
        document = read_yaml("examples/self-regulation/learner-regulates-ai-supported-task.yaml")
        with patch("urllib.request.urlopen", side_effect=AssertionError("network reference attempted")):
            response = self.client.post("/validate/schema/case", json=document)
        self.assertEqual(response.status_code, 200, response.text)
        self.assertTrue(response.json()["schema_valid"])
        self.assertEqual(response.json()["kind"], "schema_validation")
        self.assertNotIn("conformance", response.json())
        self.assertNotIn("valid", response.json())
        invalid = self.client.post("/validate/schema/case", json={"id": "test"})
        self.assertEqual(invalid.status_code, 422)
        self.assertFalse(invalid.json()["schema_valid"])
        self.assertGreater(invalid.json()["error_count"], 0)
        # The supplied prototype's route remains explicitly structural.
        alias = self.client.post("/validate/case", json=document)
        self.assertEqual(alias.json(), response.json())

    def test_reproduced_false_valid_cases(self):
        for name, code in (("process", "EAI-D021"), ("action", "EAI-D026")):
            with self.subTest(name=name):
                document = learning_case()
                if name == "process":
                    document["actors"][0]["core_actions"][0]["process_position_refs"] = ["PP-NONEXISTENT"]
                else:
                    document["actors"][0]["core_actions"][0]["microstructures"][0]["ai_actions"] = ["AIA-99"]
                schema_result = self.client.post("/validate/schema/case", json=document)
                self.assertEqual(schema_result.status_code, 200)
                self.assertTrue(schema_result.json()["schema_valid"])
                profile_result = self.equivalent("CP-02", document)
                self.assertEqual(profile_result["conformance"], "non_conformant")
                self.assertIn(code, diagnostics(profile_result))

    def test_case_profile_dispatch(self):
        for profile in ("CP-01", "CP-02", "CP-03", "CP-08"):
            with self.subTest(profile=profile):
                body = self.equivalent(profile, learning_case())
                self.assertEqual(body["conformance"], "conformant")

    def test_human_review_and_unknowns_not_assumed_complete(self):
        document = read_yaml("examples/protection/ai-product-mastery-invalid.yaml")
        body = self.equivalent("CP-03", document)
        self.assertIn("EAI-D020", diagnostics(body))
        self.assertTrue(body["retained_unknowns"])
        pending = {item["rule"]: item["reason"] for item in scope(body)["rules_not_decided"]}
        self.assertTrue(pending)
        self.assertTrue(pending.keys() & {"EAI-R007", "EAI-R010"})
        self.assertTrue(any("judgement" in reason or "review" in reason
                            for reason in pending.values()))

    def test_wrong_version_has_no_completed_evaluation(self):
        document = learning_case()
        document["standard_version"] = "0.0.0"
        body = self.equivalent("CP-01", document)
        self.assertEqual(body["conformance"], "non_conformant")
        self.assertFalse(scope(body)["completed"])
        self.assertEqual(scope(body)["stopped_at"], "standard_version")
        self.assertEqual(scope(body)["rules_decided"], [])

    def test_cp04_adapter_and_source_partition(self):
        document = read_yaml("adapters/edi-2.0/adapter.yaml")
        body = self.equivalent("CP-04", document)
        self.assertEqual(body["conformance"], "conformant")
        invalid = copy.deepcopy(document)
        invalid["source_elements"].append(copy.deepcopy(invalid["source_elements"][0]))
        self.assertEqual(self.equivalent("CP-04", invalid)["conformance"], "non_conformant")

    def test_cp05_registry_item(self):
        item = read_yaml("registries/skills/learner.yaml")["skills"][0]
        self.assertEqual(self.equivalent("CP-05", item)["conformance"], "conformant")
        broken = copy.deepcopy(item)
        broken.pop("description")
        self.assertEqual(self.equivalent("CP-05", broken)["conformance"], "non_conformant")

    def test_cp06_declaration_is_not_certification(self):
        document = {
            "artifact_type": "implementation_declaration",
            "implementation_id": "test-only",
            "standard_version": self.source.version,
            "supported_profiles": ["CP-01", "CP-02", "CP-03", "CP-04", "CP-05", "CP-07", "CP-08"],
            "structured_diagnostics": True,
            "unsupported_optional_semantics": [],
            "protection_assessment_schema_support": True,
        }
        if self.source.version == "0.6.0":
            document["evaluation_scope_reported"] = True
        body = self.equivalent("CP-06", document)
        self.assertEqual(body["conformance"], "conformant")
        self.assertTrue(scope(body)["rules_not_decided"])
        self.assertIn("uncertainty", {d["effect"] for d in body["diagnostics"]})
        # A case sent to the declaration endpoint cannot establish CP-06.
        self.assertEqual(self.equivalent("CP-06", learning_case())["conformance"], "non_conformant")

    def test_cp07_profile_boundary(self):
        document = learning_case()
        action = document["actors"][0]["core_actions"][0]
        action["protection"] = {"dimensions": [
            {"requirement_id": "PRT-01", "status": "delegable", "bases": []}
        ]}
        self.assertNotIn("EAI-D023", diagnostics(self.equivalent("CP-01", document)))
        self.assertIn("EAI-D023", diagnostics(self.equivalent("CP-07", document)))

    def test_cp07_standalone(self):
        document = {"dimensions": [{
            "requirement_id": "PRT-01", "status": "delegable",
            "bases": [], "rationale": "Synthetic example. Delegable for this task.",
        }]}
        body = self.equivalent("CP-07", document)
        if self.source.version == "0.6.0":
            self.assertEqual(body["conformance"], "conformant")
            invalid = copy.deepcopy(document)
            invalid["dimensions"][0].pop("rationale")
            self.assertIn("EAI-D023", diagnostics(self.equivalent("CP-07", invalid)))
        else:
            # The previous candidate's reference only supported an embedded
            # protection assessment. The REST layer must not invent support.
            self.assertEqual(body["conformance"], "non_conformant")

    def test_invalid_requests_and_body_bounds(self):
        for content in (
            b"{", b'{"a":1,"a":2}', b'{"a":NaN}', b'{"a":1e999}',
            b'{"a":"\\ud800"}', b'{"a":"\xff"}',
        ):
            with self.subTest(content=content):
                response = self.client.post("/validate/schema/case", content=content,
                                            headers={"content-type": "application/json"})
                self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.post("/validate/schema/case", content=b"id: x").status_code, 415)
        self.assertEqual(self.client.post("/validate/schema/case", content=b"{}",
            headers={"content-type": "application/json", "content-encoding": "gzip"}).status_code, 415)
        self.assertEqual(self.client.post("/validate/profile/CP-01", json=[]).status_code, 400)
        self.assertEqual(self.client.post("/validate/schema/case", content=b" " * (MAX_BYTES + 1),
            headers={"content-type": "application/json"}).status_code, 413)
        # Streaming input cannot rely on Content-Length alone.
        def chunks():
            for _ in range(5):
                yield b" " * (MAX_BYTES // 4)
        self.assertEqual(self.client.post("/validate/schema/case", content=chunks(),
            headers={"content-type": "application/json"}).status_code, 413)
        nested = b"[" * (MAX_DEPTH + 1) + b"0" + b"]" * (MAX_DEPTH + 1)
        self.assertEqual(self.client.post("/validate/schema/case", content=nested,
            headers={"content-type": "application/json"}).status_code, 413)

    def test_no_arbitrary_paths(self):
        for path in ("/schemas/missing", "/standard/missing", "/schemas/%2e%2e%2f.git%2fconfig"):
            self.assertIn(self.client.get(path).status_code, {404, 405})
        self.assertEqual(self.client.post("/validate/profile/CP-99", json={}).status_code, 404)
        self.assertEqual(self.client.post("/validate/schema/missing", json={}).status_code, 404)
        self.assertEqual(self.client.get("/openapi.json").status_code, 200)
        self.assertEqual(self.client.get("/docs").status_code, 404)

    def test_backend_exception_is_not_a_pass_and_does_not_echo_body(self):
        secret = "synthetic-case-text-should-not-enter-error"
        with patch.object(self.source.validator, "validate_case", side_effect=RuntimeError(secret)):
            response = self.client.post("/validate/profile/CP-01", json={"context": secret})
        self.assertEqual(response.status_code, 500)
        self.assertNotIn(secret, response.text)
        self.assertNotIn("conformant", response.text)
        self.assertEqual(response.headers["Cache-Control"], "no-store")


class SnapshotTest(unittest.TestCase):
    def test_changes_to_original_checkout_do_not_mutate_a_running_snapshot(self):
        with tempfile.TemporaryDirectory() as directory:
            copy_root = Path(directory)
            for name in SOURCE_DIRS:
                shutil.copytree(ROOT / name, copy_root / name, ignore=shutil.ignore_patterns("__pycache__"))
            original = copy_root / "standard/definitions.yaml"
            with TestClient(create_app(copy_root)) as client:
                first = client.get("/health").json()
                first_defs = client.get("/standard/definitions").json()
                # Alter only the temporary source copy, never the real repository.
                original.write_text(original.read_text(encoding="utf-8") + "\n# Snapshot test marker\n",
                                     encoding="utf-8")
                self.assertEqual(client.get("/health").json(), first)
                self.assertEqual(client.get("/standard/definitions").json(), first_defs)
                self.assertEqual(first["source_revision"], None)
            with TestClient(create_app(copy_root)) as restarted:
                self.assertNotEqual(restarted.get("/health").json()["source_sha256"],
                                    first["source_sha256"])


if __name__ == "__main__":
    unittest.main()
