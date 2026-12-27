# Framework-agnostic validator core contract

The EAI validator core evaluates EAI artefacts against a declared EAI Standard version and conformance profile. It is deliberately independent of instructional frameworks, AI providers, jurisdictions, user interfaces and storage systems.

## Boundary

The core answers a bounded question: does the supplied representation satisfy the machine-evaluable and explicitly represented requirements of the selected EAI conformance profile, and what material information remains unknown?

It does not decide whether an instructional framework is good, whether an intervention is effective, whether a legal regime applies when applicability requires legal interpretation, or whether a professional educational judgement is substantively correct.

Frameworks such as EDI or Explicit Instruction enter through source-preserving adapters. Jurisdiction-specific material enters through context overlays. Scientific findings enter through the evidence layer. None of these may add hidden rules to the validator engine.

## Processing contract

A conforming validator implementation should process an artefact in this order:

1. load the declared `standard_version` and canonical manifest;
2. load the selected `CP-*` conformance profile;
3. validate the artefact against its canonical JSON Schema;
4. resolve and validate canonical identifiers and internal references;
5. evaluate rules classified as `machine` in `standard/rule-executability.yaml`;
6. evaluate the machine-detectable portion of `hybrid` rules without manufacturing the unresolved judgement;
7. mark `human_review` requirements when their substantive conclusion is necessary for the requested interpretation;
8. determine `conformance` and `information_state` separately;
9. emit canonical diagnostics using `schemas/conformance-result.schema.json`.

## No hidden semantics

A validator MUST NOT create normative meaning that is absent from canonical EAI artefacts. In particular, an LLM, classifier, heuristic or implementation-specific policy MUST NOT silently convert a `hybrid` or `human_review` rule into a deterministic EAI rule.

An implementation may use AI to assist a reviewer, but the resulting judgement must be represented as supplied review input or evidence rather than as authority of the validator itself.

## Hardened case representation

The current 0.5.1 candidate retains the 0.5 action model:

- `process_positions[]` so a case can occupy more than one relevant process position;
- `primary_process_position` only as an optional presentation/routing aid;
- `process_position_refs[]` on each core human action so the four required anchors remain explicit;
- canonical `AIA-*` identifiers in `ai_actions[]`;
- structured `evidence_items[]` and microstructure `evidence_refs[]`;
- structured `human_control` instead of free-text responsibility;
- optional dimension-specific `protection` under a core human action.

The model does not require every core human action to be decomposed. Under
CP-02/03/08, the candidate implementation reports absent allocation detail as
incomplete unless a scoped `decomposition.status: not_needed` declaration gives
a rationale. The schema also permits explicit `unknown` and `not_assessed`
declarations. Their substantive adequacy still requires review. See
[migration guidance](migration-0.5-to-0.5.1.md).

The contextual requirement remains unchanged: Microstructures are required only when finer decomposition is necessary to distinguish materially different allocation, evidence, handback, remediation or protection states.

## Protection

`CP-07` validates the representation of a protection assessment. It can deterministically check dimensions, statuses and basis presence. It cannot by itself determine disputed legal applicability, scientific sufficiency for a new context or a professional judgement that has not been supplied as evidence or review input.

A legal source, scientific claim, recognised framework and institutional rule therefore remain distinguishable throughout validation. Authority overstatement remains hybrid because correctness of the external authority may require source or legal interpretation.

## Conformance versus review

The validator returns only what the supplied representation and canonical rules justify. A structurally conformant case can still contain unknowns. Unresolved substantive review is reported separately from the case's information
state. Missing review alone does not make otherwise supplied case information
unknown or incomplete. Material uncertainty and missing required information can
still produce `contains_unknowns` or `incomplete`, respectively. The candidate
implementation records its scope in a namespaced extension; a shared canonical
scope field remains the existing 0.6 proposal. The validator must never fill the gap merely to produce a binary answer.

## Framework agnosticism test

The validator core fails its architectural purpose if adding a new instructional model, jurisdiction or scientific evidence source requires changing core validation code solely because of that model's vocabulary. Such additions should normally be representable through adapters, overlays, evidence mappings or data-driven canonical registries.

## Machine-rule fixture gate

The machine-rule coverage matrix is green at the specification level. `tests/conformance/machine-rule-matrix.yaml` contains no pending machine-rule fixtures. Every rule whose **complete normative meaning** is currently classified as `machine` has a deterministic positive and negative fixture in `tests/conformance/machine-rule-fixtures.yaml`.

The fixture work deliberately tightened the executability boundary. A rule is `machine` only when the complete rule can be decided from canonical structured data. A rule remains `hybrid` when a validator can check one structural fragment but cannot decide the complete normative meaning without contextual interpretation.

The current machine set is:

- `EAI-R020` stable canonical identifiers;
- `EAI-R027` four core-action anchors;
- `EAI-R028` constituent microstructure representation;
- `EAI-R029` source-qualified dimensional protection representation;
- `EAI-R034` learner-only `core_learning_action` specialization.

For example, `EAI-R002` is hybrid: presence of a process position is structurally checkable, but whether its terminology truly preserves the process or model actually being used is not. `EAI-R021` is also hybrid: namespace syntax is checkable, but whether local semantics are being passed off as canonical EAI semantics cannot be inferred from namespace syntax alone.

No separate unknown fixture is required for the five machine rules. Their machine-evaluable question is structural, referential or representational. Substantive uncertainty belongs to hybrid rules and to the separate `information_state` result rather than being forced into a false third outcome for these checks.

## Reference implementation gate

The specification-side fixture gate is now satisfied. This does **not** yet mean an authoritative reference validator exists.

A candidate implementation is available in [`implementations/reference-validator/`](../implementations/reference-validator/README.md). It passes every fixture in the matrix and runs in CI, but it is not authoritative until maintainers have reviewed it and the open questions listed in its README are decided.

The candidate already passes the executable checks below. Authoritative status
still requires maintainer review and resolution of the documented boundaries.
These checks describe that implementation gate; they do not establish the
separate two-implementation 0.6 gate. A reference implementation must:

1. loads the canonical manifest and declared standard version;
2. executes every fixture in the green machine-rule matrix;
3. produces the expected schema result, conformance result, information state and canonical diagnostics;
4. proves that all referenced canonical identifiers and diagnostics resolve;
5. runs the same suite automatically in CI;
6. introduces no hidden framework, jurisdiction, model-provider or LLM judgement into machine validation.

A green fixture matrix establishes the test contract. Passing that contract in
CI supplies bounded implementation evidence. Neither alone establishes complete
substantive review or independent interoperability.

## Semantic alignment

In 0.5, the optional `concept_meanings[]` and `action_kind` fields encode contextual distinctions without introducing a second action layer. CP-08 requires semantic analysis where materially relevant. The explicit learner-only specialization is structurally checkable. Meaning equivalence, educational design order, task density and evidence interpretation require the hybrid or human-review route specified in `standard/rule-executability.yaml`. No output-length heuristic or numeric score may replace that review.
