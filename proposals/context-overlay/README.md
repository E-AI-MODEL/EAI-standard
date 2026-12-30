# Proposal: context overlay contract

**Status:** non-canonical proposal, 0.1.0-proposal. Nothing in this directory changes the 0.5.1 candidate interface or `context/`.

Target: 0.6.x, as input to the [evaluation-scope proposal](../0.6-evaluation-scope/README.md#draft-applicability-annotation).

## Problem

`EAI-R015` says that context overlays (age, level, subject, curriculum, jurisdiction) MAY refine expected complexity, independence or evidence, but MUST NOT silently change the meaning of core EAI terms. `EAI-D016` diagnoses a breach. But overlays have no contract: `context/README.md` describes them in prose, and the one overlay, [`context/eu-regulatory-protection.yaml`](../../context/eu-regulatory-protection.yaml), has its own shape. A validator therefore cannot recognise an overlay, and the [applicability draft](../0.6-evaluation-scope/applicability-draft.yaml) has to report `EAI-R015` as `applicability_undetermined`.

## Proposed contract

[`context-overlay.schema.json`](context-overlay.schema.json) defines a context overlay as an artifact with `artifact_type: context_overlay`. Its design follows the rule it serves:

- **Refining is the only operation.** A refinement targets a canonical or registry identifier (skill, microstructure, evidence type, protection requirement, AI action, remediation pattern) and has a `kind` from a closed list: `expected_complexity`, `expected_independence`, `evidence_threshold`, `protection_basis` or `example`. These are the five things `context/README.md` lets an overlay change.
- **There is no field to redefine.** A refinement has no `definition` or `meaning` field, and the schema allows no additional properties. Local concepts belong in namespaced extensions (`EAI-R021`).
- **Legal bases stay unresolved.** In `protection_mappings`, a `law_or_regulation` basis must be `potentially_applicable` or `unknown`. An overlay is generic for a context; whether a law applies depends on the concrete deployment (`EAI-R030`).
- **Dimensions are declared.** `dimensions` lists what the overlay refines, from the list in `context/README.md`.

## What this makes machine-checkable, and what it does not

With the contract, a validator can recognise an overlay, so `EAI-R015` becomes **applicable** to it. The structural part is then decidable: targets resolve, refinement kinds are allowed, no redefinition fields, legal bases unresolved. Whether an `expectation` text nevertheless shifts the meaning of its target stays a substantive judgement, so `EAI-R015` remains a hybrid rule and is reported as `hybrid_judgement_not_supplied` until review input is supplied. That is the intended boundary in `standard/rule-executability.yaml`.

## Test

[`test_context_overlay.py`](test_context_overlay.py) runs in CI and checks that:

1. the schema is valid and resolves against the canonical schemas;
2. [`example-age-band.yaml`](example-age-band.yaml), which works out the `recognise_counterargument` example from `context/README.md`, validates and its targets resolve;
3. the existing EU overlay fits the contract without losing or changing content. It is converted in memory: fields map one-to-one, and the AI Act scope note moves into a namespaced extension. The test fails if the conversion would drop a field;
4. six invalid overlays are rejected: a refinement with a `definition` field, a refinement kind outside the list, a legal basis marked `applicable`, a target that does not resolve, a known identifier with the wrong class (`skill` for a microstructure), and a skill identifier that no skill registry defines. A target resolves only within the registry or vocabulary of its declared class.

## Compatibility

- `context/eu-regulatory-protection.yaml` is unchanged. Adopting the contract would add `artifact_type`, `overlay_id` and `dimensions` to it and move the scope note into an extension, as the test does.
- Cases, adapters, registries and results are unaffected.

## Alternatives considered

1. **Keep overlays as prose.** No change, but `EAI-R015` stays undeterminable and overlays cannot be exchanged.
2. **Let an overlay restate a definition with a "refined meaning".** Rejected: that is exactly what `EAI-R015` forbids, and a validator could not tell refinement from redefinition.
3. **Fold overlays into the case schema.** Rejected: an overlay describes a context for many cases, not one case.

## Open points

- Should overlays get a conformance profile, or be checked only through `EAI-R015` and `EAI-R030`?
- Should refinements be allowed to target canonical definitions (`standard/definitions.yaml`) as well as identifiers, for example to give an age-appropriate example of `handback`?
- Is the `OVL-` identifier prefix acceptable, and should it be added to `standard/identifiers.yaml` on adoption?
