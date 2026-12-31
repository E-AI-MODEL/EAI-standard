# Governance

EAI Standard is developed and maintained as a public, inspectable standard. The official 0.6.0 release remains pre-1.0: it is not stable 1.0 or a registered sector standard, and individual non-canonical entries may still be candidates.

The governance model is designed to support open standardisation, balanced stakeholder participation, transparent change management and sustainable maintenance.

## Canonical material

The authoritative list of canonical EAI Standard artifacts is maintained in:

- `standard/public-interface.yaml`

Governance documents, README files and explanatory documentation MUST NOT maintain an independent competing list of normative artifacts. If a discrepancy exists, `standard/public-interface.yaml` is the manifest that identifies the canonical public interface, and the discrepancy itself must be treated as a specification defect.

Documentation explains the standard but does not override canonical definitions, rules, vocabularies, schemas or conformance semantics unless that document is explicitly listed as canonical in the public interface manifest.

Registries, adapters, context overlays, evidence files, system profiles, examples and implementations are non-canonical layers unless a future release explicitly changes their status through the governance process.

## Normative language

Canonical requirement keywords follow BCP 14 as defined by RFC 2119 and RFC 8174. See `standard/normative-language.md`.

A canonical requirement expressed with `MUST` or `MUST NOT` is blocking for the conformance profile to which it applies. `SHOULD` requirements may be departed from only with an explicit rationale that does not conflict with another mandatory requirement.

## Language versions

The EAI Standard is published in English. It may be accompanied by material in other languages, in particular Dutch for the Dutch education sector. The following rules determine which version applies.

1. **Canonical text is English.** The canonical artifacts listed in `standard/public-interface.yaml` are authoritative in English only. Where a translation, summary or other-language document differs from the English canonical text, the English text applies.
2. **Source terms keep their source language.** Original-language terminology preserved in adapters, context overlays or evidence (for example the Dutch phase names of EDI 2.0 or of the formatieve toetscyclus) is authoritative for what the external source says. The EAI interpretation of that source and its mapping to EAI semantics are authoritative in English.
3. **Other-language material is informative.** Translations, Dutch-language guidance, position papers, audience-specific case descriptions and the Dutch side of bilingual vocabularies are informative. They may use the words the sector already uses, but they MUST NOT present new EAI requirements, distinctions or claims as canonical. Clearly identified proposals, independently sourced sector guidance and empirical claims may be published as non-canonical material; they do not override the standard.
4. **Conflicts are defects.** A difference in meaning between language versions is a defect. It is resolved by correcting the other-language text. If the difference shows that the English text itself is unclear, the English text is first changed through the normal change process and the other-language text is then updated.
5. **Version reference.** Every translation or other-language document that describes or maps to the standard states which `standard_version` it describes. External source editions retain their own source version and provenance. A change to canonical English text that affects an existing other-language document is not complete until that document is updated or explicitly marked as outdated.
6. **Sector terms.** When a term already used in the sector (for example *menselijke regie*) serves as the entry point for a canonical construct (for example `human_control`), the correspondence is recorded explicitly, together with any difference in scope. A sector term that is broader or narrower than the canonical construct is labelled as such and is not treated as a synonym.

## Roles

During the candidate phase the following roles are distinguished, even where one person temporarily fulfils more than one role:

- **maintainers**: manage releases, repository quality and merge decisions;
- **editors**: prepare normative text, schemas and documentation;
- **domain reviewers**: review educational, pedagogical and professional semantics;
- **implementation reviewers**: test whether the specification can be implemented consistently;
- **architecture reviewers**: assess interoperability, information modelling and alignment with sector architecture;
- **contributors**: propose issues, examples, adapters, evidence or changes;
- **users**: apply the standard in educational or technical settings and provide implementation feedback.

Before a stable 1.0 release, maintenance must no longer depend on a single individual.

## Open process

Normative development should be observable through the public repository.

Substantive proposals should normally be discussed through public issues and pull requests. A proposal that changes normative semantics should state:

- the problem being solved;
- the relevant use case;
- affected definitions or rules;
- examples before and after the change;
- compatibility impact;
- effect on teacher/professional and learner cases;
- effect on model adapters, registries and schemas;
- alternatives considered;
- evidence where empirical claims are made.

Decisions should be traceable to the proposal or discussion that motivated them.

## Decision making

During the candidate phase maintainers make merge and release decisions after public review where practical.

A normative change should be accepted because it improves semantic clarity, interoperability, implementation quality or educational applicability. It should not be accepted only because one stakeholder prefers a particular instructional model, product or technology.

A different presentation or grouping of existing semantics is not, by itself, sufficient reason to change the canonical information model. Canonical change should address a real semantic ambiguity, interoperability failure, missing distinction or testability problem.

Substantial changes should seek review from more than one stakeholder role. Disagreement should be recorded where it affects interpretation or future compatibility.

Before 1.0, a more formal multi-party decision model must be established and documented.

## Stakeholder balance

Development should actively seek input from both users and implementers. Relevant perspectives include:

- teachers and other education professionals;
- learners or learner representatives where appropriate;
- education organisations;
- suppliers and developers;
- educational researchers and domain experts;
- information architects and interoperability experts;
- public and sector organisations.

Participation does not imply endorsement of every normative choice.

## Versioning

`standard_version` identifies the EAI Standard release against which a canonical artifact is published.

Other version fields have narrower meanings:

- `artifact_version`: optional revision of an independently versioned non-canonical artifact;
- `source_version`: version of an external source represented through an adapter;
- `profile_version`: version of an optional profile format or profile instance.

A generic top-level `version` field is deprecated for canonical artifacts because it is ambiguous.

### Patch

Clarifications, spelling corrections, non-semantic examples and documentation repairs.

### Minor

Backward-compatible additions such as new canonical identifiers, optional fields, registry items, evidence types or adapters.

### Major

Changes to the meaning of canonical terms, required fields, normative rules or conformance behaviour.

Before 1.0, breaking changes may still occur in candidate releases, but they must be explicit, recorded in `CHANGELOG.md` and accompanied by migration information where existing implementations are affected.

## Identifiers

Canonical identifier and URI rules are defined in `standard/identifiers.yaml`.

Stable identifiers identify semantic concepts rather than repository file locations. Before stable 1.0, candidate identifiers may still change, but changes must be explicit. After 1.0, an identifier must not be silently repurposed for incompatible semantics.

## Evidence and normative choices

Scientific or external evidence may inform the standard, but evidence sources and normative design choices remain distinguishable.

A source does not become a rule merely because it is cited. A normative rule must not be presented as empirically validated unless supporting evidence warrants that claim.

## Conformance and uncertainty

Conformance and information completeness are separate result dimensions.

An artifact can conform while explicitly preserving unknown information. Unknown information becomes a conformance problem only when a profile requires information that is structurally absent, or when uncertainty is converted into a stronger unsupported claim or judgement.

See `standard/conformance-profiles.yaml`, `standard/diagnostics.yaml` and `docs/conformance.md`.

## Implementations and feedback

The standard should be tested in more than one implementation context before 1.0. Implementation experience should be documented sufficiently to show:

- where interpretation differed;
- which fields or rules were difficult to apply;
- whether independent implementations produced compatible representations;
- what changed as a result of the test.

## Licensing and intellectual property

The project has adopted Apache-2.0 for original EAI Standard material that it is authorized to license. The authoritative licence text is in [LICENSE](LICENSE). The applicable material, third-party exclusions and attribution boundaries are documented in [LICENSE-SCOPE.md](LICENSE-SCOPE.md) and [NOTICE](NOTICE).

Contributors must have the right to submit their contributions under the project licence and identify material subject to separate rights. See [CONTRIBUTING.md](CONTRIBUTING.md). The maintainers must address reported rights conflicts before including affected material in a release.

The licensing decision does not establish full historical rights clearance, open governance, adoption evidence or registration. These remain separate requirements for stable standardisation.

## Maintenance and lifecycle

Stable releases require a documented lifecycle covering:

- ownership and maintenance responsibility;
- release cadence;
- backwards compatibility;
- deprecation;
- migration guidance;
- issue handling;
- security or urgent corrections where applicable;
- archival of superseded versions.

The candidate phase may use a lighter process, but the target is sustainable open maintenance rather than repository ownership by a single author.

## Candidate status

Before 1.0, definitions and structures may still change. Candidate releases should prefer semantic clarity over premature stability where the two conflict.

The development process is guided by the five Edustandaard assessment themes: added value, support/adoption, open standardisation, architectural alignment and future sustainability. See `docs/edustandaard-readiness.md`.
