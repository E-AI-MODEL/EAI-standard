"""Non-normative REST access to one EAI Standard source snapshot.

The schema route checks document structure. The profile route delegates to the
reference validator and returns its result unmodified. Neither establishes
educational adequacy or certifies an implementation.
"""
from __future__ import annotations

import asyncio
import hashlib
import importlib.util
import json
import math
import os
import subprocess
import sys
import tempfile
from contextlib import asynccontextmanager
from pathlib import Path

import yaml
from fastapi import FastAPI, HTTPException, Request
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import JSONResponse, PlainTextResponse
from jsonschema import Draft202012Validator, FormatChecker
from referencing import Registry, Resource
from starlette.requests import ClientDisconnect

API_VERSION = "0.1.0"
DEFAULT_ROOT = Path(__file__).resolve().parents[2]
MAX_BYTES = 262_144
MAX_DEPTH = 48
MAX_NODES = 20_000
MAX_SCHEMA_ERRORS = 50
SOURCE_DIRS = (
    "standard", "schemas", "registries", "proposals",
    "implementations/reference-validator",
)
SOURCE_SUFFIXES = {".json", ".yaml", ".yml", ".md", ".py", ".txt"}
REQUEST_BODY = {
    "requestBody": {
        "required": True,
        "content": {"application/json": {"schema": {}}},
        "description": "JSON document. YAML and URLs are not accepted.",
    }
}


def git_revision(root: Path) -> str | None:
    """Identify a clean source checkout when git is available, not by guessing."""
    try:
        # Only the configured, server-controlled source directory is inspected.
        checkout = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--show-toplevel"],
            capture_output=True, text=True, timeout=5, check=True,
        ).stdout.strip()
        if Path(checkout).resolve() != root:
            return None
        revision = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "HEAD"],
            capture_output=True, text=True, timeout=5, check=True,
        ).stdout.strip()
        status = subprocess.run(
            ["git", "-C", str(root), "status", "--porcelain",
             "--untracked-files=all", "--", *SOURCE_DIRS],
            capture_output=True, text=True, timeout=5, check=True,
        ).stdout
        return revision if len(revision) == 40 and not status else None
    except (OSError, subprocess.SubprocessError):
        return None


def source_files(root: Path) -> list[Path]:
    files = []
    for name in SOURCE_DIRS:
        directory = root / name
        if directory.is_symlink() or not directory.is_dir():
            raise ValueError(f"Source directory missing or not a real directory: {name}")
        for path in directory.rglob("*"):
            if path.is_symlink():
                raise ValueError(f"Symbolic link in source snapshot: {path.relative_to(root)}")
            if path.is_file() and path.suffix in SOURCE_SUFFIXES and "__pycache__" not in path.parts:
                files.append(path.relative_to(root))
    return sorted(files, key=lambda p: p.as_posix())


def fingerprint(root: Path, paths: list[Path], target: Path | None = None) -> str:
    """Hash the ordered source paths and the exact bytes read at those paths."""
    digest = hashlib.sha256()
    for rel in paths:
        path = root / rel
        if path.is_symlink() or not path.resolve().is_relative_to(root):
            raise ValueError("Source file escaped the configured checkout.")
        content = path.read_bytes()
        encoded = rel.as_posix().encode("utf-8")
        digest.update(len(encoded).to_bytes(4, "big"))
        digest.update(encoded)
        digest.update(len(content).to_bytes(8, "big"))
        digest.update(hashlib.sha256(content).digest())
        if target is not None:
            dest = target / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(content)
    return digest.hexdigest()


class Source:
    """A startup-time local snapshot, containing source files but no user cases."""

    def __init__(self, source_root: Path, snapshot_root: Path):
        source_root = source_root.resolve()
        snapshot_root = snapshot_root.resolve()
        before = git_revision(source_root)
        paths = source_files(source_root)
        self.sha256 = fingerprint(source_root, paths, snapshot_root)
        # A concurrent checkout/edit must not silently create a mixed release.
        if source_files(source_root) != paths or fingerprint(source_root, paths) != self.sha256:
            raise ValueError("Source changed during startup. Restart with an immutable checkout.")
        after = git_revision(source_root)
        self.revision = before if before and before == after else None
        self.root = snapshot_root

        std = snapshot_root / "standard"
        self.manifest = yaml.safe_load((std / "public-interface.yaml").read_text(encoding="utf-8"))
        self.version = self.manifest["standard_version"]
        self.artifacts = {"public-interface": (std / "public-interface.yaml", self.manifest)}
        self.canonical_schemas = set()

        # The manifest, not an API-maintained list, determines what is canonical.
        for group, names in self.manifest["canonical_artifacts"].items():
            for name in names:
                path = (std / name).resolve()
                if not path.is_file() or not path.is_relative_to(snapshot_root):
                    raise ValueError("Manifest path is missing or outside the snapshot.")
                if group == "schemas":
                    if path.parent != snapshot_root / "schemas":
                        raise ValueError("Canonical schema is outside the schema directory.")
                    self.canonical_schemas.add(path.name)
                elif path.parent == std and path.suffix in {".yaml", ".yml", ".md"}:
                    text = path.read_text(encoding="utf-8")
                    value = yaml.safe_load(text) if path.suffix != ".md" else text
                    if path.stem in self.artifacts:
                        raise ValueError("Duplicate standard artifact route.")
                    self.artifacts[path.stem] = (path, value)
                else:
                    # Fail rather than report a narrower interface as complete.
                    raise ValueError(f"Unsupported canonical artifact: {name}")

        self.schemas = {}
        resources = {}
        # Supporting schemas are discoverable, but not promoted into the manifest.
        for path in sorted((snapshot_root / "schemas").glob("*.schema.json")):
            schema = json.loads(path.read_text(encoding="utf-8"))
            Draft202012Validator.check_schema(schema)
            sid = schema["$id"]
            if sid in resources:
                raise ValueError("Duplicate schema identifier.")
            resources[sid] = Resource.from_contents(schema)
            self.schemas[path.name] = schema
        if self.canonical_schemas - self.schemas.keys():
            raise ValueError("A canonical schema is not available in the local schema registry.")
        # No default external loader is installed. Relative references resolve
        # only to the local resources; an unresolved reference fails closed.
        self.registry = Registry().with_resources(resources.items())
        self.schema_validators = {
            name: Draft202012Validator(schema, registry=self.registry, format_checker=FormatChecker())
            for name, schema in self.schemas.items()
        }

        ref = snapshot_root / "implementations/reference-validator/eai_validator.py"
        module_name = "_eai_reference_validator_" + self.sha256
        spec = importlib.util.spec_from_file_location(module_name, ref)
        if spec is None or spec.loader is None:
            raise ValueError("Reference validator could not be loaded.")
        module = importlib.util.module_from_spec(spec)
        # Some implementation modules require their name to exist while loading.
        sys.modules[module_name] = module
        try:
            spec.loader.exec_module(module)
            self.canon = module.Canon(snapshot_root)
        finally:
            sys.modules.pop(module_name, None)
        if self.canon.version != self.version:
            raise ValueError("Reference validator and canonical manifest disagree on the standard version.")
        self.validator = module
        self.profiles = sorted(self.canon.profiles)
        self.validator_version = module.VALIDATOR_VERSION

    def identity(self):
        return {
            "api_version": API_VERSION,
            "standard_version": self.version,
            "source_revision": self.revision,
            "source_sha256": self.sha256,
            "reference_validator_version": self.validator_version,
        }

    def schema_name(self, name: str) -> str:
        filename = name if name.endswith(".schema.json") else name + ".schema.json"
        if filename not in self.schemas:
            raise HTTPException(404, "Unknown schema.")
        return filename

    def headers(self):
        return {
            "X-EAI-Standard-Version": self.version,
            "X-EAI-Source-SHA256": self.sha256,
            **({"X-EAI-Source-Revision": self.revision} if self.revision else {}),
        }


def reject_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON member.")
        result[key] = value
    return result


def reject_constant(_value):
    raise ValueError("Non-finite JSON number.")


def check_size_and_shape(value):
    stack = [(value, 1)]
    count = 0
    while stack:
        node, depth = stack.pop()
        count += 1
        if count > MAX_NODES or depth > MAX_DEPTH:
            raise HTTPException(413, "JSON document is too deeply nested or has too many members.")
        if isinstance(node, dict):
            if count + len(node) * 2 > MAX_NODES:
                raise HTTPException(413, "JSON document has too many members.")
            for key, entry in node.items():
                key.encode("utf-8", "strict")
                count += 1
                stack.append((entry, depth + 1))
        elif isinstance(node, list):
            if count + len(node) > MAX_NODES:
                raise HTTPException(413, "JSON document has too many members.")
            stack.extend((entry, depth + 1) for entry in node)
        elif isinstance(node, str):
            node.encode("utf-8", "strict")
        elif isinstance(node, float) and not math.isfinite(node):
            raise ValueError("Non-finite JSON number.")


async def json_document(request: Request):
    if request.headers.get("content-type", "").split(";", 1)[0].strip().lower() != "application/json":
        raise HTTPException(415, "Content-Type must be application/json.")
    if request.headers.get("content-encoding", "identity").lower() != "identity":
        raise HTTPException(415, "Compressed request bodies are not accepted.")
    if "content-length" in request.headers:
        try:
            length = int(request.headers["content-length"])
            if length < 0:
                raise ValueError("Negative body length.")
        except ValueError:
            raise HTTPException(400, "Invalid Content-Length.") from None
        if length > MAX_BYTES:
            raise HTTPException(413, "JSON request exceeds the byte limit.")
    buf = bytearray()
    try:
        async for chunk in request.stream():
            if len(buf) + len(chunk) > MAX_BYTES:
                raise HTTPException(413, "JSON request exceeds the byte limit.")
            buf.extend(chunk)
    except ClientDisconnect:
        raise HTTPException(400, "Request disconnected.") from None
    try:
        document = json.loads(
            bytes(buf).decode("utf-8", "strict"),
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=reject_constant,
        )
        check_size_and_shape(document)
        return document
    except (ValueError, RecursionError, UnicodeError):
        raise HTTPException(400, "Invalid JSON document.") from None


def json_pointer(parts):
    # RFC 6901 escaping, empty string for the root.
    return "".join("/" + str(part).replace("~", "~0").replace("/", "~1") for part in parts)


def structural_result(source: Source, name: str, document):
    errors = []
    for error in source.schema_validators[name].iter_errors(document):
        if len(errors) == MAX_SCHEMA_ERRORS:
            return {
                "kind": "schema_validation",
                "standard_version": source.version,
                "schema": source.schemas[name]["$id"],
                "canonical_schema": name in source.canonical_schemas,
                "schema_valid": False,
                "errors_truncated": True,
                "error_count": None,
                "error_count_at_least": MAX_SCHEMA_ERRORS + 1,
                "errors": errors,
            }
        errors.append({
            "path": json_pointer(error.absolute_path),
            "keyword": error.validator,
            "message": error.message[:500],
        })
    return {
        "kind": "schema_validation",
        "standard_version": source.version,
        "schema": source.schemas[name]["$id"],
        "canonical_schema": name in source.canonical_schemas,
        "schema_valid": not errors,
        "errors_truncated": False,
        "error_count": len(errors),
        "errors": errors,
    }


def create_app(source_root: Path | None = None) -> FastAPI:
    root = Path(source_root) if source_root is not None else Path(os.environ.get("EAI_REPO", DEFAULT_ROOT))

    @asynccontextmanager
    async def lifespan(api):
        # Snapshot only repository sources. The validator may need to consult
        # supporting files during an evaluation, so a git pull cannot change
        # the answer mid-request. All requested JSON stays in process memory.
        with tempfile.TemporaryDirectory(prefix="eai-standard-source-") as directory:
            api.state.source = Source(root, Path(directory))
            api.state.slots = asyncio.Semaphore(2)
            yield

    api = FastAPI(
        title="EAI Standard REST API",
        description=(
            "Read-only access to one EAI Standard source snapshot. "
            "Schema validation and reference-validator profile checks are distinct. "
            "Neither is educational certification. The version of the standard "
            "served by this process is reported at /health."
        ),
        version=API_VERSION,
        # No third-party script or stylesheet is loaded by a documentation page.
        # The machine-readable OpenAPI contract is available locally.
        docs_url=None,
        redoc_url=None,
        lifespan=lifespan,
    )

    @api.middleware("http")
    async def response_metadata(request, call_next):
        source = request.app.state.source
        expected_version = request.headers.get("X-EAI-Expected-Standard-Version")
        expected_source = request.headers.get("X-EAI-Expected-Source-SHA256")
        if ((expected_version is not None and expected_version != source.version)
                or (expected_source is not None and expected_source != source.sha256)):
            response = JSONResponse({"detail": "Server source does not match the requested version or fingerprint."},
                                    status_code=409)
        else:
            response = await call_next(request)
        for key, value in source.headers().items():
            response.headers[key] = value
        response.headers["Cache-Control"] = "no-store"
        return response

    @api.get("/health")
    def health(request: Request):
        return {"status": "ok", **request.app.state.source.identity()}

    @api.get("/standard")
    def standard_index(request: Request):
        source = request.app.state.source
        return {**source.identity(), "artifacts": sorted(source.artifacts),
                "profile_dispatch": source.profiles}

    @api.get("/standard/definitions/{term}")
    def definition(term: str, request: Request):
        source = request.app.state.source
        terms = source.artifacts["definitions"][1]["terms"]
        if term not in terms:
            raise HTTPException(404, "Unknown term.")
        return {"term": term, **terms[term]}

    @api.get("/standard/{artifact}")
    def standard_artifact(artifact: str, request: Request):
        source = request.app.state.source
        if artifact not in source.artifacts:
            raise HTTPException(404, "Unknown standard artifact.")
        path, value = source.artifacts[artifact]
        return PlainTextResponse(value, media_type="text/markdown") if path.suffix == ".md" else value

    @api.get("/schemas")
    def list_schemas(request: Request):
        source = request.app.state.source
        return [
            {"name": name, "id": schema["$id"],
             "canonical": name in source.canonical_schemas}
            for name, schema in source.schemas.items()
        ]

    @api.get("/schemas/{name}")
    def schema(name: str, request: Request):
        source = request.app.state.source
        return source.schemas[source.schema_name(name)]

    @api.get("/profiles")
    def profiles(request: Request):
        source = request.app.state.source
        return {
            "standard_version": source.version,
            "profile_dispatch": source.profiles,
            "scope": "reference_validator_automatic_checks",
            "canonical_definitions": "/standard/conformance-profiles",
            "note": "Dispatch support does not establish full-profile conformance or certification.",
        }

    async def evaluate(request, operation, *args):
        try:
            async with asyncio.timeout(1):
                await request.app.state.slots.acquire()
        except TimeoutError:
            raise HTTPException(503, "Validation capacity is temporarily unavailable.") from None
        try:
            # A bounded number of validations are sent to the worker pool.
            # Do not log request content or expose an implementation exception.
            return await run_in_threadpool(operation, *args)
        except Exception:
            raise HTTPException(500, "Validation could not be completed.") from None
        finally:
            request.app.state.slots.release()

    @api.post("/validate/schema/{schema_name}", openapi_extra=REQUEST_BODY)
    async def validate_structure(schema_name: str, request: Request):
        source = request.app.state.source
        name = source.schema_name(schema_name)
        document = await json_document(request)
        result = await evaluate(request, structural_result, source, name, document)
        return JSONResponse(result, status_code=200 if result["schema_valid"] else 422)

    # Compatibility route for the supplied standalone prototype. The result is
    # still explicitly schema-only and never uses an unqualified valid flag.
    @api.post("/validate/{schema_name}", deprecated=True, openapi_extra=REQUEST_BODY)
    async def old_validate(schema_name: str, request: Request):
        return await validate_structure(schema_name, request)

    @api.post(
        "/validate/profile/{profile}",
        openapi_extra=REQUEST_BODY,
        response_description=(
            "The reference validator's canonical conformance-result document "
            "(see /schemas/conformance-result.schema.json), even when non_conformant. "
            "HTTP 200 means evaluation ran, not that the case passed."
        ),
    )
    async def validate_profile(profile: str, request: Request):
        source = request.app.state.source
        if profile not in source.profiles:
            raise HTTPException(404, "Unknown conformance profile.")
        document = await json_document(request)
        if not isinstance(document, dict):
            raise HTTPException(400, "The selected conformance profile expects a JSON object.")

        def profile_result():
            result = source.validator.validate_case(document, profile, source.canon)
            # Do not repair or reinterpret the canonical result in the API.
            source.canon.result_validator.validate(result)
            if result["profile"] != profile or result["standard_version"] != source.version:
                raise ValueError("Reference validator result identity differs.")
            return result

        result = await evaluate(request, profile_result)
        return JSONResponse(result)

    return api


app = create_app()
