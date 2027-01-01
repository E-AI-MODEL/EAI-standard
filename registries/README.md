# Registries

Registries contain reusable educational content that instantiates EAI Standard concepts without becoming part of the normative vocabulary itself.

Current registry families include:

- skills;
- microstructures;
- remediation interventions.

The registry index also exposes the cross-cutting AI-interaction skill inventory and candidate coverage audits.

## Registry rule

A registry item describes a reusable human capability, operation or intervention pattern. It does **not** become a core human action merely because it exists in a registry.

Core status remains contextual and depends on:

- actor;
- goal;
- process position;
- concrete educational or professional situation.

## Coverage is not assumed

The existence of a skill in a skill registry does not mean that the skill is already fully decomposed into microstructures.

The current teacher/professional and learner skill inventories are intentionally broader than the current deep microstructure coverage. This is explicit rather than hidden. The machine-readable audit is:

- [`coverage/skill-microstructure-coverage.yaml`](coverage/skill-microstructure-coverage.yaml)

The audit distinguishes:

- `deep`: the skill meets the deep-coverage contract: every observable example is covered by an operation, each of those operations states risk, signal, prompt, remediation and evidence type, and its registry is placed in the construct map and used in a conformant and a non-conformant worked example (checked by `scripts/deep_contract.py`);
- `partial`: material operations are represented, but action-level coverage is not yet complete;
- `none`: no operation contributes to the skill.

These are development states, not quality scores and not conformance states. The current status per skill is in [`coverage/skill-status.yaml`](coverage/skill-status.yaml); the contract is explained in the [registry coverage audit](../docs/registry-coverage-audit.md).

## When decomposition is needed

A dedicated microstructure registry is **not** required for every skill. Decomposition is most useful when a larger skill hides materially different:

- human and AI execution;
- evidence conditions;
- support levels;
- handback requirements;
- remediation routes;
- professional or learner regulation.

Where the same smaller operation recurs across skills, reuse is preferred over duplicating a separate decomposition for each parent skill.

## Writing operations

Follow the EAI analysis method: inventory the actions in the situation, select the core action, decompose it into
micro-skills and state for each how it shows in behaviour or work.

- **Label:** verb + object, optionally with a context or criterion, in snake_case (`select_idea_by_stated_criteria`,
  `evaluate_source_for_argument`). A topic (`sources`, `feedback`) is not an operation. CI rejects labels that are not
  at least two words.
- **Description:** one observable human operation, not a goal or an attitude.
- **Fields:** state the AI takeover risk, an observable signal, a diagnostic prompt, a remediation hint and at least one
  canonical evidence type. Deep coverage requires all of them.
- **Relations:** every operation has at least one item-level `contributes_to` relation. The per-skill
  `microstructure_refs` in `coverage/skill-status.yaml` are derived from these relations and checked against them.

## Cross-cutting AI-interaction skills

`skills/ai-interaction.yaml` describes human capabilities that become relevant when AI participates in a task. These skills do not create a separate human actor and do not replace teacher/professional or learner skills.

Their microstructure coverage should therefore reuse existing human-action microstructures wherever possible. A dedicated AI-interaction microstructure should only be added when a genuinely distinct human operation remains after reuse.

[`microstructures/learner-ai-interaction.yaml`](microstructures/learner-ai-interaction.yaml) holds those distinct operations, such as checking an AI claim outside the AI or recording what was asked, what the AI proposed and what the learner did with it. Teacher-side operations on AI participation are in the task and evidence design registry. Its note records the EAI rubric and promptbook sources.

## Version metadata

Every live skill, microstructure and intervention registry declares
`standard_version: 0.6.0` and a separate `artifact_version`.
The artifact revision changes when its container or content changes; it is not
forced to equal the standard release. Microstructure containers use
`registry_focus` with the index registry ID. Older bundle identifiers are retained
as `legacy_id`. Original operation IDs and meanings are preserved.

Complete files validate against `schemas/registry.schema.json`. Skills and
interventions reject undeclared direct fields; local metadata belongs in
namespaced `extensions`. Field absence does not mean evidence of absence.

The initial coverage audit and human-action source partitions remain historical
or separately versioned source artifacts. Their old version labels are retained.
The exhaustive current per-skill view is
[`coverage/skill-status.yaml`](coverage/skill-status.yaml). The current totals are
checked against it, rather than maintained as an unverified second account.

## Stability

Registry items should use stable identifiers. Their descriptions may be refined in backward-compatible releases. A semantic change that would cause an existing identifier to mean something materially different should use a new identifier.

## Relations

Registry items may refer to canonical EAI relations, evidence types, AI actions and other registry items. Such links must not create a circular definition that makes the registry redefine the normative standard.

## Extensions

Registry-specific metadata that is not part of the shared schema must use namespaced extensions.

## Scientific support

Where a registry item carries a substantive educational claim, the claim should be linked to the evidence layer rather than presenting the registry entry itself as scientific validation.
