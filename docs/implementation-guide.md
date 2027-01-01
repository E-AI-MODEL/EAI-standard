# Implementation guide

For developers who build a validator, exporter or other tool that reads or writes EAI artifacts. Non-normative: where this guide and a canonical artifact in [`standard/public-interface.yaml`](../standard/public-interface.yaml) disagree, the canonical artifact wins. Written for `0.6.0`; proposal artifacts remain non-canonical.

The 0.6 interoperability condition calls for at least two **independent** implementations that represent the same cases and reach compatible results. The [separately authored Node implementation](../implementations/independent-node/) and [reference validator](../implementations/reference-validator/) meet this condition within the shared tested automatic scope; see the [comparison report](independent-conformance-0.6.md). This guide supports further implementations without reading either implementation's code.

## 1. What "independent" means here

Build from the published specification, schemas, fixtures and this guide. You may run the [reference validator](../implementations/reference-validator/) to compare results, but do not port its code or copy its internal tables: two implementations that share code cannot show that the specification is unambiguous. Where you had to guess, record it; those records are the most useful output of a second implementation.

## 2. Choose what you implement

Implement one or more conformance profiles from [`standard/conformance-profiles.yaml`](../standard/conformance-profiles.yaml). Each profile applies to one artifact type.

| Profile | Artifact | Schema | Notes |
|---|---|---|---|
| CP-01 basic case exchange | case | [`case.schema.json`](../schemas/case.schema.json) | The smallest useful profile. Start here. |
| CP-02 human/AI allocation | case | same | Adds microstructures, separate execution and canonical AI actions. |
| CP-03 assessment evidence | case | same, plus [`evidence-item.schema.json`](../schemas/evidence-item.schema.json) | Adds claims, claim-matched evidence and handback. |
| CP-07 protection assessment | protection assessment, usually embedded in a case | [`protection-assessment.schema.json`](../schemas/protection-assessment.schema.json) | Dimension-specific statuses and typed bases. |
| CP-08 semantic alignment | case | case schema | Concept meanings and learner-specific action kind. |
| CP-04 model adapter | adapter | [`adapter.schema.json`](../schemas/adapter.schema.json) | Source-preserving mapping of an external model. |
| CP-05 registry item | skill, microstructure or remediation item | [`registry.schema.json`](../schemas/registry.schema.json), [`skill.schema.json`](../schemas/skill.schema.json), [`microstructure.schema.json`](../schemas/microstructure.schema.json), [`remediation.schema.json`](../schemas/remediation.schema.json) | See [known gaps](#9-known-gaps-you-will-hit). |
| CP-06 full interoperability | implementation declaration | [`implementation-declaration.schema.json`](../schemas/implementation-declaration.schema.json) | Requires all other profiles. |

A sensible order is CP-01, then CP-02 and CP-07, then CP-03 and CP-08. CP-04 and CP-05 are independent of the case profiles.

## 3. Load the standard

1. **Read the manifest.** `standard/public-interface.yaml` lists every canonical vocabulary, rule, conformance and schema file. Load only those as authority. Registries, adapters, examples, evidence, context overlays and proposals are non-canonical layers (`non_canonical_layers` in the manifest).
2. **Pin a version.** Every case, result and registry envelope carries `standard_version`. The current schemas fix it with `const: 0.6.0`. Reject an artifact that declares a version you do not implement, rather than reading it as the current one. Released views live under `releases/<version>/` on the published site; their `$id` values are version-specific. See [versioning and identifiers](versioning-and-identifiers.md).
3. **Resolve schemas locally.** Every `$id` starts with `https://e-ai-model.github.io/EAI-standard/schemas/`. Register all schemas from the pinned version in your JSON Schema library's resolver and resolve `$ref` locally. Do not fetch `$id` URLs at validation time: the unversioned URLs follow the current version and can change under you.
4. **Load identifiers.** [`standard/identifiers.yaml`](../standard/identifiers.yaml) gives one pattern per identifier class (`AIA-`, `EV-`, `PRT-`, `POS-`, `EAI-R`, `EAI-D`, `CP-`, skills, `MS-`, `REM-`, `ADP-`). Canonical identifiers resolve against the vocabulary files (`ai-actions.yaml`, `evidence-types.yaml`, `protection.yaml`, `concept-positioning.yaml`); skill, microstructure and remediation identifiers resolve against `registries/`.

## 4. Processing order

The [validator core contract](validator-core-contract.md#processing-contract) fixes the order. Practical notes per step:

1. **Version and manifest.** Stop with an explicit result if the version is unsupported; do not continue with guesses.
2. **Profile.** The profile decides which requirements count towards its verdict. It never changes what a field means.
3. **Schema validation.** A schema failure is a finding, not a crash. Map it to the most specific canonical diagnostic you can, for example a missing `process_positions` to `EAI-D002` or an unknown AI action to `EAI-D026`. A schema failure that belongs to no rule has no canonical code yet (see [known gaps](#9-known-gaps-you-will-hit)).
4. **Identifiers and local references.** Check that every identifier matches the pattern of its class **and** resolves within that class. A microstructure ID used where a skill is expected is an error even if it exists. Check local references too: process-position references, evidence references, unique IDs.
5. **Machine rules.** [`standard/rule-executability.yaml`](../standard/rule-executability.yaml) classifies every rule as `machine`, `hybrid` or `human_review`. Only the machine rules (currently `EAI-R020`, `R027`, `R028`, `R029`, `R034`) may be decided fully by software.
6. **Hybrid rules.** Check only the deterministic part. A structural pass never closes the rule: leave the substantive judgement open.
7. **Human-review rules.** Mark that review is needed when the requested interpretation depends on it. Never fill it in.
8. **Conformance and information state.** Determine them separately (next section).
9. **Result.** Emit a result that validates against [`conformance-result.schema.json`](../schemas/conformance-result.schema.json).

Run steps 4 to 7 only on schema-valid input. Otherwise one missing field cascades into findings that merely restate it; the fixtures expect the smallest diagnostic set.

## 5. Conformance, information state and diagnostics

Read [conformance](conformance.md) first. In short:

- `conformance` is `non_conformant` when at least one diagnostic has `effect: non_conformance`; otherwise `conformant`.
- `information_state` is separate. `incomplete` means required information is missing in a way that prevents the profile from being evaluated: a missing anchor (goal, context, actor, process position), and since 0.5.1 also, for example, a CP-03 claim without observations or missing allocation detail under CP-02/03/08 without a scoped rationale (see [migration to 0.5.1](migration-0.5-to-0.5.1.md)). `contains_unknowns` means uncertainty is explicitly preserved. Otherwise `complete`.
- An explicit unknown is **not** a failure. Report it (`EAI-D020`) and keep it visible in `retained_unknowns`. Turning an unknown into a stronger claim is the failure.
- Take `severity`, `effect`, `message` and `related_rule` from [`standard/diagnostics.yaml`](../standard/diagnostics.yaml); do not invent your own values for canonical codes.
- Local diagnostics and local data go into namespaced extensions (`https://…` namespace you control), never into canonical codes or fields. See [extensions and diagnostics](extensions-and-diagnostics.md).

Explicit unknown markers include `unknowns` lists, the value `unknown` in canonical enums (core-action `status`, `human_execution`, protection `status`, `applicability`, `bindingness`, evidence `source_actor` and `independence`, human-control enums), `action_kind: null`, a null concept `meaning` or `position_ref`, and unresolved decomposition declarations.

## 6. Report what you decided

A `conformant` result from automatic checks is not a full verdict: most rules are hybrid. In 0.6.0 the [canonical evaluation scope](../schemas/evaluation-scope.schema.json) identifies what was decided and what remains open. `completed` means execution completed, not full-profile approval.

- Use `rules_decided`, `rules_not_decided`, `requirements_decided` and `requirements_not_decided`; report every canonical rule and separate standalone profile requirement exactly once. CP-06 always requires scope, and other positive results require it when relevant or potentially relevant requirements remain undecided.
- Derive applicability and profile checks from [`standard/rule-executability.yaml`](../standard/rule-executability.yaml) and [`standard/conformance-profiles.yaml`](../standard/conformance-profiles.yaml). Do not use the historical applicability draft as normative authority.
- Never report a hybrid or human-review rule as decided because its structural part passed. Preserve reasons, including `not_applicable`, `not_required_by_profile`, `applicability_undetermined`, and any halted or unsupported checks.

## 7. Test your implementation

1. **Machine-rule fixtures.** [`tests/conformance/machine-rule-fixtures.yaml`](../tests/conformance/machine-rule-fixtures.yaml) gives one base case and, per fixture, a list of JSON-Pointer mutations (`add`, `replace`, `remove`, RFC 6902 semantics). Materialise each input, run your validator with the fixture's profile, and compare `schema_valid`, `conformance`, `information_state` and the **set** of diagnostic codes with `expected`. [`machine-rule-matrix.yaml`](../tests/conformance/machine-rule-matrix.yaml) says which fixtures each machine rule needs. All 17 should pass.
   [`review-rule-fixtures.yaml`](../tests/conformance/review-rule-fixtures.yaml) uses the same base case for hybrid and human-review rules. Check `expected_automatic`: your validator must not decide these rules on its own, and most fixtures must stay automatically conformant. `expected_review` is the result a human reviewer should reach.
2. **Example cases.** `tests/conformance/*-cases.yaml` give expected results for worked examples. Many expected diagnostics there are hybrid (`EAI-D007`, `D008`, `D010`, `D024`); an automatic validator should **not** produce them, and should not produce a diagnostic those expectations rule out. Four older expectations omit `EAI-D020` despite `contains_unknowns`.
3. **Result shape.** Validate every result you emit against the result schema. [`conformant-result.json`](../tests/conformance/conformant-result.json), [`conformant-with-unknowns-result.json`](../tests/conformance/conformant-with-unknowns-result.json) and [`non-conformant-result.json`](../tests/conformance/non-conformant-result.json) are reference shapes.
4. **Compare, do not copy.** Run the reference validator on the same inputs and record every difference: in conformance, information state, diagnostics and coverage. A difference is not automatically your bug; it may show an ambiguity in the specification.

## 8. The independent exchange trial

The 0.6 gate is an exchange between two tools, not only fixture agreement. The [evaluation-scope proposal](../proposals/0.6-evaluation-scope/README.md#independent-exchange-trial) describes three cases: an artifact boundary (the EDI 2.0 adapter under CP-04), a profile boundary (a delegable protection dimension under CP-01 and CP-07) and a review boundary (`examples/protection/ai-product-mastery-invalid.yaml` under CP-03). For each, exchange the input and the result between your tool and the reference implementation and record tool and version, input hash, profile, decision coverage and every difference in meaning after import and export. Use synthetic data only: no real student work or personal data is needed.

## 9. Boundaries and remaining questions

These are open in the standard, not in your implementation. Record how you handled them.

- **CP-05 registry items:** the manifest declares the existing `skill`, `microstructure` and `remediation` item schemas as canonical exchange contracts. `registry.schema.json` remains a version-pinned supporting schema for a complete registry container; its registry content is not canonical and the CP-05 item validator does not alone validate a complete registry.
- **Generic schema failure:** use canonical `EAI-D034` when no more specific diagnostic applies.
- **CP-06 declaration is canonical, not certification.** The [declaration schema](../schemas/implementation-declaration.schema.json) requires declared scope reporting; it does not prove implementation capability. Context overlays retain their [separate proposed contract](../proposals/context-overlay/README.md).
- **Independent comparison scope:** CP-05 and CP-06 have not been independently implemented by the Node tool. Do not treat the REST API as the second implementation.
- **`adapter.schema.json` allows a null `standard_version`.** Decide explicitly whether your tool accepts such an adapter.

## 10. Declare your implementation

State what your tool supports, as listed in [implementations](../implementations/README.md#requirements): EAI Standard version, supported profiles and artifacts, unsupported optional semantics, the extension namespaces you understand and how you retain unknown information. For a CP-06 claim, use the [implementation declaration schema](../schemas/implementation-declaration.schema.json). Report interpretation differences as GitHub issues; they feed future release decisions and the [conformance suite](conformance-suite.md).

## What an implementation must not do

From the contract and the conformance suite, collected in one place:

- compute an aggregate EAI score or decide educational effectiveness (`EAI-R016`, `EAI-R026`);
- infer missing evidence, or treat an unknown as failed or as safe (`EAI-R012`);
- let an LLM, classifier or heuristic decide a hybrid or human-review rule;
- treat a law as applicable because a context overlay or education label mentions it (`EAI-R030`);
- add meaning to a canonical field, or use an EAI-shaped identifier for local semantics (`EAI-R021`).

For 0.6, read the canonical evaluation coverage before treating a result as approval. A null optional override or rollback capability is retained as unresolved; it does not alone establish missing material information. Explicit material unknowns still affect `information_state`. CP-04 permits the informational EAI-D015 for unmapped source elements but it is not required for a valid result.
