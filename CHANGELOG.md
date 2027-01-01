# Changelog

All notable changes to the EAI Standard are recorded here.

## Unreleased

Non-normative additions; no canonical artifact changes.

- Add `docs/philosophy.md`, a position document on the design philosophy and on what the standard deliberately does not yet provide. Sources for the academic lineage are still to be added.
- Add the EAI Light entry route (`docs/eai-light/`): CP-01 as a complete first level, a minimal case template and a worked example that passes CP-01 automatic checks in the reference and independent Node implementations and is checked in CI.
- Add a draft proposal for positive decision criteria per AI action (`proposals/positive-decision-criteria/`), covering AIA-02 to AIA-11; the other AI actions and expert review remain open.
- Add a draft authoring-assistant prompt for EAI Light cases (`implementations/authoring-assistant/`).
- Add ADR-0001 (complete and align the standard before pilots), the route checklist `docs/route-to-0.9.md` and `scripts/route_status.py`, which measures its open items. The roadmap now places completion and book alignment before pilots; former 0.7 and 0.8 are merged into 0.8.
- Add review-rule fixtures (`tests/conformance/review-rule-fixtures.yaml`) for hybrid and human-review rules: 20 fixtures with the expected reviewer result and the automatic boundary, plus a recorded reason for the 7 rules and 2 informational codes that a case cannot express. Every rule and diagnostic code now has a test case or recorded reason; CI runs `run_review_fixtures.py` and fails through `route_status.py --require-test-coverage` when a new one lacks both.
- Dictionary: link 10 more EAI-specific terms to canonical definitions and identifiers (15 → 5 without a standard link). The remaining 5 have no counterpart in the standard and wait for a `descriptive` field in the next schema version; the dictionary schema is unchanged.
- Registries: add three learner microstructure registries (orientation and knowledge building, creation and production, social interaction and collaboration) with 43 candidate operations for the 20 learner skills that had no decomposition. Operations adapt earlier EAI core-action and micro-skill descriptions (office-prompt-architect-eai, E_AI 5.6 task-density matrix) without their scores; recorded as COV-RES-004. Learner skills without microstructures: 20 → 0.
- Registries: make deep coverage a checked status. `scripts/deep_contract.py` requires every deep skill to be complete (each observable example covered), usable (risk, signal, prompt, remediation and evidence type per operation), positioned (construct map) and exemplified (a conformant and a non-conformant listed case); it runs in CI. Link the 77 operations that had no item-level relation, derive `microstructure_refs` from relations, add six operations that close gaps in observable examples, add evidence types and provenance to the argumentation registry, and add non-conformant worked examples for argumentation and scaffolding. All 37 deep skills meet the contract; recorded as COV-RES-005.
- Documentation: the root README, `registries/README.md`, `docs/README.md`, `docs/conformance-suite.md`, the registry coverage audit and the roadmap now describe deep coverage as a checked status and list all thirteen microstructure registries; the construct map records the provenance of the argumentation registry.
- Registries: decompose the AI-interaction skills. A new learner AI-interaction registry adds 15 operations adapted from the EAI Rubrics 12.3 master set (epistemic reliability, transparency, bias, task density, co-regulation and learning continuity; no bands or scores) and from the justification mapping, AI-free zones and comparison strategies of the EAI promptbook. Three teacher operations cover AI-free steps, the distribution of thinking actions and assessment claims after AI participation, and seven existing operations are reused. Ten AI-interaction skills move from none to partial; AIS-011 stays none for lack of a source. Recorded as COV-RES-006.
- Registries: lift the orientation and knowledge-building, creation and production, and social interaction and collaboration registries to deep coverage. Add evidence types to all their operations, construct-map entries, and a conformant and a non-conformant worked example per registry (`examples/knowledge-building/`, `examples/creation/`, `examples/collaboration/`), included in the independent Node comparison. Four source-based operations close gaps in observable examples, among them choosing wording, which is recorded as a target only where formulation is practised. Twenty learner skills move from partial to deep; all 57 deep skills meet the contract. Recorded as COV-RES-007.
- Registries: add a teacher instruction and modelling registry (eleven operations) with a construct-map entry and a conformant and a non-conformant worked example. The EAI promptbook decomposition of the instruction phase is adapted rather than copied: activating is tied to the target thinking, visualising to the learners' difficulty, an operation is added for where a representation misleads, and checking understanding reuses the diagnostic operations. Six instruction skills meet the deep-coverage contract; TSK-025 stays partial for lack of a source on wait time. Recorded as COV-RES-008.
- Registries: add a teacher professional reflection registry (eight operations) and nine operations in existing teacher registries, with construct-map entries for the design and reflection registries and a conformant and a non-conformant worked example. Sources are adapted rather than copied: from the trainer manual's reflection worksheet, "who did the thinking" becomes part of reconstructing decision points, and a change for the next lesson is tied to the kind of case instead of becoming a rule for every case. All 57 teacher skills now have operations; eight more meet the deep-coverage contract. Recorded as COV-RES-009.

## 0.6.0 — Executable conformance (pre-1.0)

- Canonical version-bound evaluation scope, exhaustive coverage and explicit undecided reasons; CP-06 declaration reporting.
- Canonical `EAI-D034` for otherwise unclassified schema errors, and explicit local namespace for case-local constituent operations. List the unchanged skill and remediation item exchange schemas in the canonical manifest for CP-05 (registry contents remain non-normative).
- Reference automatic checks preserve unknowns and distinguish structural findings from unresolved human judgement. See [migration guidance](docs/migration-0.5-to-0.6.md).
- Historical `0.5.1-candidate`, `0.5.0-candidate`, and `0.4.0-candidate` source views remain separately pinned. Consumers must select the matching schema version.
- Add a separately authored Node implementation; 17 machine fixtures and 32 comparative evaluations (including four exchange calls) agree on the shared automatic scope. CP-05/06 are explicitly unsupported independently. Diagnostic effects are verified against the canonical codebook.
- Add the version-bound, non-normative REST API, keeping schema structure and reference-validator conformance separate.
- This release is pre-1.0, not educational or legal certification and not sector registration. See the [interoperability report](docs/independent-conformance-0.6.md).

## 0.5.1-candidate — Pre-0.6 harmonization (historical snapshot)

- Preserve the exact published 0.5.0 and 0.4.0 source pins and historical schema views. No release tag is moved or added.
- Normalize live registry standard/artifact versions, registry focus metadata and actor declarations; preserve original identifiers and legacy focus IDs.
- Validate complete registry files, family/group membership, references and exhaustive per-skill coverage. The historical audit remains unchanged.
- Close skill and intervention item contracts; custom fields must use namespaced extensions. This intentionally rejects previously accepted direct fields and typos.
- Add optional scoped decomposition declarations. CP-02/03/08 automatic results no longer report missing allocation detail as complete without a rationale. CP-01 stays usable at broad action level.
- Make missing CP-03 evidence explicit without overriding preserved uncertainty or claiming substantive evidence review.
- Add 23 candidate operations in the four existing priority domains; new skill coverage remains partial.
- Document schema fields and update validator implementation reporting. The existing 0.6 canonical evaluation-scope proposal remains unadopted; detailed coverage stays in the validator namespace.
- Add historical and current migration/regression checks to CI. See `docs/migration-0.5-to-0.5.1.md` for the intentional candidate contract changes and consumer impact.
- Add a non-canonical draft that annotates all 38 rules with artifact applicability and the profile requirements that check them (`proposals/0.6-evaluation-scope/applicability-draft.yaml`), with a CI check. It shows 14 rules no profile requirement checks, 6 profile requirements that check no rule, and two artifact types without a schema.
- Propose resolutions for those gaps in the 0.6 evaluation-scope proposal: rules that no profile requirement checks become profile-independent, `evaluation_scope` also reports profile requirements that check no rule, and implementations use the candidate declaration from `proposals/intent-exchange/`. Context overlays still lack a contract, so `EAI-R015` remains undetermined.
- Add a non-canonical context-overlay contract (`proposals/context-overlay/`): refinements only change expected complexity, independence, evidence threshold, protection basis or examples; there is no field to redefine a concept; legal bases stay potentially applicable. The existing EU overlay fits it without content changes, and `EAI-R015` becomes applicable to overlays in the applicability draft.
- Add a first developer implementation guide (`docs/implementation-guide.md`, non-normative): profiles and artifacts, loading and pinning the standard, the processing order, conformance and information state, coverage reporting under the 0.6 proposal, testing against the fixtures, the independent exchange trial and known gaps such as the registry-item schemas missing from the manifest.

## Earlier implementation changes after the 0.5.0 pin

- The candidate reference validator exposes machine-check coverage, provides a plain-language summary and can return a separate exit code when full review is required. The canonical 0.5 result schema and default exit codes are unchanged.

- Add a candidate reference validator under `implementations/reference-validator/` (non-normative). It evaluates the machine-evaluable part of a case, emits results that validate against `schemas/conformance-result.schema.json`, and passes all 17 machine-rule fixtures. CI now executes the fixture suite and the machine-rule release gate on every pull request. Its README lists open questions for the standard, such as how a result should state that hybrid rules were not decided.
- `docs/validator-core-contract.md` now lists `EAI-R034` in the machine set (five rules, matching `standard/rule-executability.yaml`).
- CI maintenance: GitHub Actions moved to their Node 24 releases (`checkout@v5`, `setup-python@v6`, `upload-artifact@v6`, `configure-pages@v6`, `upload-pages-artifact@v5`, `deploy-pages@v5`). The portal browser tests use Playwright 1.65.2 on Ubuntu 26.04; Playwright 1.56 did not support that runner, which is why the build had been pinned to Ubuntu 24.04.
- The two `0.4.0-candidate` sections in this changelog are merged under one heading.
- Reference validator: a delegable protection dimension without a rationale or basis now gives `EAI-D023`, as CP-07 requires.
- Add an open, non-canonical proposal for 0.6: `proposals/0.6-evaluation-scope/` (an optional `evaluation_scope` on conformance results and a generic schema diagnostic `EAI-D034`).
- Refine the non-canonical 0.6 proposal: require coverage for CP-06 and positive results with relevant checks left open, distinguish reasons for skipping a rule, and document three independent exchange cases. No canonical 0.5 changes.

## 0.5.0-candidate — Semantic alignment (release candidate)

- Promote the five concept positions and selected learner-specific concepts into the canonical manifest, definitions, relations, identifiers, rules and diagnostics. Preserve the proposal and dictionary as non-canonical sources.
- Add optional case-level concept meanings and an action kind on the existing core human action; learner specialization is structurally prohibited on teacher/professional and multiple-human actor records.
- Add CP-08 and include it in CP-06; fix the existing omission of CP-07 from the result schema. Current case and result schemas require the declared 0.5 candidate version. Earlier versions remain available through the pinned 0.4 source and versioned schema publication.
- Extend structural fixtures and distinguish machine-evaluable representation from hybrid and human-review requirements. A reference validator and independent implementation evidence remain 0.6 work.
- Update dictionary references, generated views and migration guidance. No new task-density scale, aggregate score, educational phase model or effectiveness claim is introduced.
- Preserve external source versions and supporting artifact versions. See [migration guidance](docs/migration-0.4-to-0.5.md) for compatibility boundaries.
- Adopt Apache-2.0 for original EAI material, retain third-party rights and attribution, and include the licence and notices in generated schema distributions. See [licence scope](LICENSE-SCOPE.md).

## 0.4.0-candidate — Standardisation hardening (release candidate)

Standardisation hardening without redesigning the substantive EAI architecture. The release tag `v0.4.0-candidate` also contains the final preparation and technical corrections listed first.

### Final preparation and technical corrections

#### Added

- a non-canonical 0.5 semantic alignment proposal under `proposals/0.5-semantic-alignment/`;
- proposed EAI Concept Positioning semantics: Education-native, Education-led, Shared, Technology-led and Technology-native;
- proposed learner-specific `core_learning_action` semantics while retaining the broader `core_human_action` for teacher/professional and other human cases;
- proposed canonicalisation path for Education in the Loop, Task Density, Support-Replacement Boundary, Evidence-Function Shift and Meaning-Making vs Addition.

- the non-normative bilingual **EAI Dictionary** under `dictionary/` (Hans Visser / EAI): 81 concepts with English and Dutch terms, definitions, a concept position, label, "why", practical use, related terms and pointers into the repository. `terms.yaml` is the source; `en.md` and `nl.md` are generated by `scripts/render_dictionary.py`. `dictionary` is listed as a non-canonical layer in `standard/public-interface.yaml`;
- `dictionary/sector-terms.yaml`: 13 Dutch sector terms (such as *menselijke regie*, *professioneel oordeel*, *zorgplicht*) with their relation to EAI constructs (`equivalent`, `broader`, `narrower`, `related` or `context_only`), validated against `dictionary/sector-terms.schema.json` and shown in the dictionary views;
- `scripts/validate.py` and a GitHub Actions workflow that check on every push that all YAML and JSON parse, all schemas are valid with locally resolvable `$ref`s, conformance result fixtures and machine-rule fixtures match the schemas, and example cases validate against the case schema;
- `tests/schema-migration-pending.txt`, a list for examples that may temporarily fail validation during a breaking schema change. It is currently empty.
- a `publish-schemas` GitHub Actions workflow that publishes the JSON Schemas to GitHub Pages at the URIs in their `$id`, and fails if an `$id` does not match its published path;

#### Fixed

- the ten examples in `examples/` and `system-profiles/examples/eai-extension-example.yaml` now use the 0.4 case serialisation (`process_positions[]`, `process_position_refs[]`, `ai_actions[]`, `evidence_refs[]` with structured `evidence_items[]`, `remediation_ref`, structured `human_control`) and validate against `schemas/case.schema.json`. Evidence items record their origin in `notes`. Their `claim_types` follow the actor and the `supports` of the evidence type (teacher evidence supports `professional_judgement`), so no item claims more than its type can support. Where the pre-0.4 example only named an `EV-*` type, the observation is a placeholder marked as unspecified, except in the examples whose expected information state is `complete` (`edi-2.0/guided-practice-valid`, `pedagogical/mentor-conversation-valid`), which now have concrete observations; where it gave free-text evidence, the assigned `EV-*` type is marked as assigned during migration. The former free-text `responsibility` is kept verbatim in `human_control.notes`. Conformance expectations in `tests/conformance/` are unchanged;
- `examples/self-regulation/learner-regulates-ai-supported-task.yaml`: evidence item `E-SR-05` used `EV-08`, which does not support the `current_performance` claim; it now uses `EV-02`;
- `schemas/remediation.schema.json` and `schemas/skill.schema.json` now use the same `$id` base (`https://e-ai-model.github.io/EAI-standard/`) as every other schema and `standard/identifiers.yaml`;
- ten YAML files that did not parse because of unquoted `: ` or leading backticks, including `standard/ai-actions.yaml`, `standard/diagnostics.yaml` and `standard/protection.yaml`. Only quoting changed; values are identical.

#### Changed

- the roadmap now places semantic alignment before executable conformance and the reference validator;
- README documentation now makes the semantic step before human-AI allocation explicit;
- `docs/` file names no longer carry chapter numbers, which had two `06` and two `07` chapters; the reading order is defined in `docs/README.md`.

- generate and validate version-specific schema copies from the current candidate and pinned predecessor commits; do not attempt deployment while Pages is disabled.

#### No canonical change yet

The 0.4 public interface remains authoritative until the semantic proposal is promoted in one coordinated change covering canonical vocabulary, identifiers, schemas, conformance, diagnostics and migration guidance.

### Standardisation hardening

#### Added

- canonical `standard/normative-language.md` using BCP 14 / RFC 2119 / RFC 8174 requirement semantics;
- canonical `standard/identifiers.yaml` with stable identifier classes and a candidate HTTP URI strategy;
- canonical `standard/protection.yaml` defining source-qualified, multi-dimensional protection assessment rather than a binary protected/unprotected flag;
- canonical `schemas/protection-assessment.schema.json` and optional protection assessment on case-level core human actions;
- canonical `PRT-*` protection requirement identifiers for human execution, human judgement, human evidence, effective human oversight, intervention authority, handback, re-demonstration and direct human interaction;
- normative rules and diagnostics requiring four core-action anchors, constituent microstructure semantics and non-conflation of legal, scientific, framework and institutional protection bases;
- `docs/protection-assessment.md` explaining how EAI proposes what should remain human, evidenced or under human control;
- `context/eu-regulatory-protection.yaml` as a non-canonical jurisdiction overlay for selected EU AI Act and GDPR mappings, with applicability and bindingness preserved;
- `evidence/protection-guidance.yaml` with evidence-informed candidate protection patterns that remain distinct from legal or EAI-normative requirements;
- explicit publication model separating specification, machine contract, conformance and implementation guidance;
- documentation for standard versioning and identifiers;
- documentation for the future executable conformance suite;
- conformant, conformant-with-unknowns and non-conformant result fixtures;
- machine-readable skill-to-microstructure coverage audit plus current-status and resolution tracking;
- learner self-regulation and metacognition registry with sixteen candidate microstructures covering goal setting, planning, strategy selection, monitoring, help regulation, regulatory handback, adjustment, effort regulation, self-evaluation and reflection;
- `REM-11 return_regulatory_control` remediation pattern;
- self-regulation worked examples and conformance fixtures showing the difference between visible task execution and learner regulation;
- human-readable self-regulation and metacognition documentation;
- reverse evidence mapping for the new self-regulation registry with explicit candidate-validation limits;
- explicit repository language policy: English is the default public language while original-language source terms remain preserved in source-preserving adapters and external official terminology.

#### Changed

- `standard/public-interface.yaml` is now explicitly the single authoritative manifest for the canonical public interface;
- canonical YAML artifacts use `standard_version` instead of an ambiguous generic top-level `version` field;
- governance now refers to the public-interface manifest instead of maintaining an independent canonical-file list;
- `core_human_action` now explicitly requires interpretation through context, goal, actor and process position;
- `microstructure` is now explicitly defined as a reusable registry operation that becomes a constituent operation within the selected core human action when used in a concrete case;
- protection is assessed per dimension and source rather than inferred from the skill, microstructure or AI-action label;
- case exchange may carry a structured protection assessment on each core human action without requiring protection on every case;
- conformance profiles now require source-qualified protection semantics when a protection assessment is reported;
- conformance and information completeness are separate result dimensions;
- conformance values are now `conformant` and `non_conformant`;
- information state is now `complete`, `contains_unknowns` or `incomplete`;
- diagnostics use an explicit `effect` of `none`, `uncertainty` or `non_conformance` rather than overloading a generic validity state;
- diagnostics whose underlying normative rule is mandatory now consistently block conformance when violated;
- `EAI-D015 source_element_unmapped` is now informational with `effect: none`, because CP-04 explicitly permits retained unmapped source elements;
- conformance result and diagnostic JSON Schemas were updated to the separated result model;
- conformance-result serialization now uses canonical `CP-*` profile identifiers rather than human-readable profile labels;
- EDI and pedagogical conformance fixtures were migrated to the two-axis result model;
- README and governance now distinguish standard version, supporting artifact versions and external source versions;
- README now states that a different presentation of existing semantics is not by itself reason for a canonical model change;
- the public README and Edustandaard-readiness documentation are now English by default;
- the non-normative system-profile transparency view now uses English default labels and questions;
- official Dutch EDI source labels and official Dutch Edustandaard assessment terms remain preserved where they are source terminology rather than EAI terminology;
- canonical skill identifier syntax now includes `AIS-*` cross-cutting AI-interaction skills in addition to `TSK-*` and `LSK-*`;
- adapter index references now use canonical conformance profile `CP-04` instead of the undefined `CP-ADAPTER` label;
- the argumentation guided-practice example now references the source-preserving Archer & Hughes adapter and canonical `AIA-*` action identifiers;
- evidence claim `CLM-008` now distinguishes professional judgement from tool operation, AI recommendation and nominal approval without turning EAI into a general teacher-competence framework;
- evidence claim `CLM-015` now keeps the strong empirical claim about AI role and remaining human work separate from the still-candidate EAI design response of action-level constructs;
- the pedagogical judgement registry now explicitly links its existing operations to `TSK-066`, `TSK-067` and `TSK-068`;
- current registry coverage is now reported separately from the original audit snapshot; learner deep candidate coverage increases from 4 to 13 skills and total microstructure count from 77 to 93.

#### Removed

- superseded `valid-result.json`, `unknown-result.json` and `invalid-result.json` fixtures that conflated structural conformance with substantive uncertainty;
- superseded `profiles/teacher.yaml` and `profiles/learner.yaml` artifacts that duplicated the current registry structure;
- superseded `schemas/profile.schema.json` associated with those legacy actor-profile files.

#### Breaking candidate change

This release changes conformance serialization from:

```text
state: valid | unknown | invalid
```

to:

```text
conformance: conformant | non_conformant
information_state: complete | contains_unknowns | incomplete
```

Diagnostic serialization changes from `state` to `effect`.

The conformance-result `profile` field now carries the canonical conformance profile identifier such as `CP-03`, not the descriptive label `assessment_evidence`.

Implementations of 0.3.x conformance output must migrate before claiming 0.4.0 compatibility.

#### Normative rationale

Unknown information is not itself a standards violation. A representation may conform precisely because it preserves uncertainty rather than inventing a stronger judgement. Conversely, an explicit normative violation remains non-conformant even when all underlying information is known.

This change repairs that distinction without changing the substantive EAI concepts of human action, AI action, evidence, handback, remediation, adapters or system profiles.

The protection-assessment addition makes an existing EAI question explicit: after a contextual core human action and human-AI allocation are known, what exactly should remain human, evidenced, overseen or returned to the human, and on what basis? It does not create a global list of protected skills. The same operation may receive a different protection assessment in a different goal, process position, claim or jurisdiction.

Legal, scientific, professional and framework-based sources remain distinct. EAI records their contribution and authority but does not convert scientific evidence into law or legal human-oversight requirements into a universal requirement for personal human execution of every operation.

The new self-regulation registry is non-canonical reusable content. It makes regulatory allocation inspectable without turning self-regulation into a universally protected action or changing the canonical standard surface.

#### Open release item

An explicit license and intellectual-property policy remains to be selected before EAI Standard is positioned as a stable reusable open standard. No license is implied by public repository availability.

## 0.3.1-candidate

Non-normative AI system profile add-on and explicit human-system boundary.

### Added

- `system-profiles/` companion layer for technical AI-system description;
- eight-layer capability taxonomy covering model, inference, orchestration, context/data, tools/actions, application, evaluation and governance/control;
- strict JSON Schema for vendor-neutral system profiles;
- machine-readable human-system boundary matrix;
- explicit rule that functional correspondence does not imply construct equivalence;
- many-to-many bridge from system capabilities to observable canonical EAI AI-actions;
- optional namespaced extension schema linking an EAI case to a system profile;
- vendor-neutral agentic LLM system-profile example;
- worked EAI case showing a technical system profile alongside teacher professional judgement;
- human-system boundary documentation covering system memory versus retention, system novelty performance versus transfer, recommendation versus professional judgement and autonomy versus responsibility;
- machine-readable system-profile index;
- cross-cutting `status-evidence-contract.yaml` distinguishing system capability, enabled deployment configuration, observed case behaviour and evidential basis;
- strict `feature-state.schema.json` for machine-readable feature-state records;
- typed `verification-types.yaml` distinguishing internal consistency, model evaluation, tool verification, source verification, independent external verification and human verification;
- strict `verification-event.schema.json` for verification traces.

### Changed

- repository README now explicitly separates system capability, observable AI action and EAI human-AI allocation;
- repository status advanced to `0.3.1-candidate`;
- system-profile schema now accepts optional cross-cutting `feature_states` and `verification_events` while preserving the existing eight-layer structure;
- system-profile taxonomy now states explicitly that a different human-readable grouping of the same information does not require a new semantic structure;
- system-profile example now demonstrates the difference between `supported`, `enabled` and `observed`, including the provenance of those assertions;
- internal system verification is no longer semantically interchangeable with independent verification.

### Normative impact

None. The canonical EAI public interoperability surface remains unchanged. System profiles are optional and non-normative. Basic EAI conformance does not depend on model name, vendor, model size, benchmark score, orchestration complexity or the presence of a system profile.

The system-profile hardening deliberately adds semantic distinctions only where two implementations could otherwise mean materially different things. It does not replace the eight-layer profile with a new information architecture.

### Design rules

Technical capability changes what a system may be able to perform. It does not determine which human action should be delegated or what counts as evidence of human learning, mastery, retention, transfer, professional judgement or responsibility.

A clearer human-readable grouping of the same system information is a presentation view, not by itself a reason to revise the semantic standard.

`Supported`, `enabled` and `observed` are different statements. A provider claim, deployment observation and independent test are also different evidence bases.

## 0.3.0-candidate

Architecture hardening for interoperability and first deep model adapters.

### Added

- canonical public interface manifest;
- canonical relation vocabulary;
- structured diagnostic codes;
- explicit `valid`, `unknown` and `invalid` conformance states;
- profile-specific conformance model;
- namespaced extension schema;
- conformance-result and diagnostic schemas;
- source-preserving adapter schema and template;
- implementation boundary documentation;
- conformance fixtures for valid, unknown and invalid results;
- architecture and extension documentation;
- machine-readable adapter and registry indexes;
- source-preserving Archer & Hughes Explicit Instruction adapter;
- source-preserving EDI 2.0 adapter using current official public model artifacts;
- source-preserving capital-D Direct Instruction adapter based on current NIFDI model descriptions;
- model-family index that keeps Explicit Instruction, EDI and Direct Instruction distinct;
- adapter-specific source files separating model-definition sources from effectiveness evidence;
- teacher diagnostic-judgement microstructure registry;
- teacher scaffolding-and-feedback microstructure registry;
- teacher pedagogical-relational-judgement microstructure registry;
- learner retrieval-and-independent-performance microstructure registry;
- EDI conformance examples for `valid`, `unknown` and `invalid` human-AI allocations;
- pedagogical conformance examples showing valid human judgement, invalid nominal approval of AI judgement and explicitly preserved uncertainty;
- construct-level reverse evidence map linking EAI rules and registries to bounded scientific claims;
- diagnostic `EAI-D020` for claim-relevant information that remains explicitly unknown.

### Changed

- case schema is now strict and only permits non-canonical data through namespaced extensions;
- microstructure schema is strict and extension-aware;
- adapter schema now preserves original source elements before EAI mappings are added;
- conformance documentation now distinguishes structural validity, unknown information and normative violations;
- README now reflects the layered interoperability architecture, implemented adapter family and pedagogical coverage;
- instruction-model evidence is explicitly separated from model identity and source description;
- scientific evidence documentation now supports two-way traceability from source to claim and from EAI construct back to evidence.

### Removed

- superseded synthetic `adapters/explicit-instruction/` family adapter that combined recurring features from multiple instruction sources without preserving a single source model. It was replaced by distinct source-preserving adapters and a non-normative family index.

### Design rules

External models, context overlays and implementations may refine or present EAI semantics but may not silently redefine canonical terms or discard unsupported source information.

Model-family overlap does not imply equivalence. Evidence for one instructional model must not be silently transferred to another.

Pedagogical and relational professional judgement must remain representable without forcing the situation into a lesson-phase model.

## 0.2.x-candidate

Expanded content and scientific evidence layer.

### Added

- learner and teacher/professional skills registries;
- extended argumentation microstructure registry;
- remediation registry;
- recent-first scientific evidence methodology;
- 2025-2026 evidence sources and bounded claim-source mappings;
- interoperability use cases and Edustandaard-readiness guidance.

## 0.1.0-candidate

Initial repository structure and first normative layer.

### Added

- model-independent scope and definitions;
- teacher/professional and learner profiles;
- normative rules for core human actions, AI takeover, evidence, handback and remediation;
- machine-readable definitions, AI actions and evidence types;
- first argumentation microstructure registry;
- first example case and conformance structure;
- adapter contract for external didactic and pedagogical models.

### Deliberately not included

- fixed universal lesson phases;
- age- or level-specific norms;
- curriculum-specific goals;
- a total score for AI use;
- internal development history or references to predecessor models.
