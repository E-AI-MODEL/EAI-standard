# EAI Standard REST API

This implementation gives software access to the Standard through HTTP. It
serves one repository snapshot and uses the existing reference validator for
profile evaluation. It does not change any canonical EAI definition, rule,
schema or identifier. It is not a second independent implementation.

## Start the server

Use Python 3.12 and a checkout of the particular Standard version to be served.
In that checkout:

```sh
python3 -m venv .venv
. .venv/bin/activate
pip install -r implementations/rest-api/requirements.txt
cd implementations/rest-api
uvicorn app:app --host 127.0.0.1 --port 8000 --no-access-log --limit-concurrency 16 --timeout-keep-alive 5
```

Set `EAI_REPO` to an absolute path to a separate checkout if needed. The server
loads the installed reference validator and its source contracts from that
checkout. It serves the source snapshot taken at startup; a git pull cannot
change a running evaluation. Restart the process when the source changes.

`GET /openapi.json` provides the machine-readable HTTP contract. No remote
Swagger UI scripts or stylesheets are loaded. The API version and the EAI
Standard version are independent.

## Public interface

| Method | Path | Purpose |
| --- | --- | --- |
| GET | `/health` | Read the served Standard version, reference-validator version and source identity. |
| GET | `/standard` | List the canonical artifacts and dispatchable profiles. |
| GET | `/standard/public-interface` | Read the authoritative manifest. |
| GET | `/standard/{artifact}` | Read canonical vocabulary, rules, protection, diagnostics, conformance or normative language selected by the manifest. YAML is represented as JSON; Markdown is text. |
| GET | `/standard/definitions/{term}` | Read a single definition. |
| GET | `/schemas` | List local schemas, canonical IDs and whether the manifest lists them as canonical. |
| GET | `/schemas/{name}` | Read one schema, such as `case.schema.json`. |
| GET | `/profiles` | See which profiles this reference validator dispatches. Dispatch does not imply full-profile support. |
| POST | `/validate/schema/{schema}` | Check JSON Schema structure, using only the local schema registry. |
| POST | `/validate/profile/{profile}` | Run the reference validator for the selected EAI conformance profile and return its complete canonical result. |

The supplied prototype paths such as `/standard/definitions`,
`/standard/concept-positioning`, `/standard/rules` and
`/standard/protection` are available through the canonical artifact route.
The former `POST /validate/{schema}` path remains a deprecated structural
alias. Prefer the explicit routes above.

## Structure is not EAI conformance

A structurally valid document can still refer to a non-existent EAI action or
process position. Those problems require the EAI validator.

Both POST routes accept JSON only. To check a repository example against a
profile, convert the YAML example to JSON without modifying its content:

```sh
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/standard/definitions/core_learning_action
python -c 'import json,yaml; print(json.dumps(yaml.safe_load(open("../../examples/semantic-alignment/meaning-split-valid.yaml",encoding="utf-8"))))' |
  curl -fsS -X POST http://127.0.0.1:8000/validate/profile/CP-02 \
    -H 'Content-Type: application/json' --data-binary @-
```

* On the **schema** route, HTTP 200 means `schema_valid: true`; HTTP 422
  means the structure failed. The response is explicitly a
  `schema_validation` result, not a conformance result. Errors include JSON
  Pointer paths; after 50 reported errors the result is marked truncated
  and reports a lower bound rather than an invented exact count.
* On the **profile** route, HTTP 200 means the evaluation returned a
  result. Read the actual `conformance`, `information_state`,
  `diagnostics`, `retained_unknowns` and evaluation scope, rather than
  interpreting HTTP success as approval. A `non_conformant` result
  carries the same HTTP status. In 0.6 the evaluation scope is canonical;
  in earlier source versions the reference validator may use its
  namespaced extension. The API does not move, reduce or reinterpret it.
  A CP-06 result checks an implementation declaration within the supported
  validator scope; it is not implementation certification.

Missing or unknown routes and profiles return 404. Invalid JSON, duplicate
member names, non-finite numeric values and unsupported request shapes return
400. Oversized or too-complex JSON returns 413; a non-JSON or compressed
body returns 415. An internal validator failure returns 500 instead of a pass.
When validation capacity is busy, the server may return 503.

## Bind a request to the source

Responses identify the served Standard via `X-EAI-Standard-Version` and the
source snapshot via `X-EAI-Source-SHA256`. When the source directories match
a clean Git checkout, `X-EAI-Source-Revision` also reports the commit.
`GET /health` includes the same values; `source_revision` is null if a
clean revision could not be established.

Set the optional request headers `X-EAI-Expected-Standard-Version` and
`X-EAI-Expected-Source-SHA256` to reject a server whose source differs from
your pin. The API returns 409 on a mismatch. The source fingerprint hashes
the ordered relative paths, lengths and SHA-256 digests of the repository
files in the startup snapshot, including the canonical artifacts, schemas,
supporting registries, proposals and reference-validator implementation.
The fingerprint is not a semantic certification or an independently signed
release receipt.

## Use without sending learner data outside your approved environment

The default configuration listens only on loopback. JSON requests never
become source files. The application does not write case bodies, retain
validation history, call an AI model or request remote schema references.
Error diagnostics may include parts of the supplied document in the response
to the requesting client. The server is not an authenticated public hosting
service: before allowing other machines to access it, decide where case
data may be processed, add access control and TLS, review the proxy and
server logging configuration, and apply deployment quotas. Use the
provided `--no-access-log` flag.

Request bodies are limited to 262,144 bytes, 48 nested levels and 20,000
JSON nodes (including object keys). The API bounds concurrent validation
work, but these application limits are not a full public-service
denial-of-service defence. Do not send sensitive educational data to an
unapproved host.

## Tests

```sh
pip install -r requirements-test.txt
bash run_tests.sh
```

The tests send synthetic documents through the API. They check local
schema references, compare profile responses with the underlying
reference validator, reproduce the prototype's false-positive structural
results for bad references, and exercise CP-04/05/06/07 transport,
source pinning, input limits and a real loopback HTTP request. This is
transport and reference integration evidence, not the independent
implementation comparison required by the 0.6 release gate.

Runtime requirements and the HTTP test client have exact direct dependency
versions. Transitive packages are resolved by pip; this is not a
hash-locked deployment environment.
