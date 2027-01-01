<p align="center"><a href="https://e-ai-model.github.io/EAI-standard/"><strong>Open the live EAI Standard portal ↗</strong></a></p>

<p align="center">
  <a href="https://e-ai-model.github.io/EAI-standard/"><img src="docs/images/eai-standard-hero.svg" alt="EAI Standard: human action, AI contribution and evidence" width="100%"></a>
</p>
<p align="center"><strong>Open, model-independent specification for human action in education when AI participates.</strong></p>

<p align="center">
  <a href="https://github.com/E-AI-MODEL/EAI-standard/releases/tag/v0.6.0">Release 0.6.0</a> ·
  <a href="implementations/rest-api/">REST API</a> ·
  <a href="docs/independent-conformance-0.6.md">Interoperability</a>
</p>

<p align="center">
  <a href="https://github.com/E-AI-MODEL/EAI-standard/actions/workflows/validate.yml"><img src="https://github.com/E-AI-MODEL/EAI-standard/actions/workflows/validate.yml/badge.svg?branch=main" alt="Repository validation"></a>
  <a href="https://github.com/E-AI-MODEL/EAI-standard/actions/workflows/publish-schemas.yml"><img src="https://github.com/E-AI-MODEL/EAI-standard/actions/workflows/publish-schemas.yml/badge.svg?branch=main" alt="Schema publication"></a>
  <a href="LICENSE">Apache-2.0</a> · <strong>0.6.0 · Official pre-1.0 release</strong>
</p>

---

## Explore, implement, verify

| **01 / Explore the standard** | **02 / Integrate with software** |
|:---|:---|
| Browse definitions, concept relations, rules, evidence and examples in the [interactive portal](https://e-ai-model.github.io/EAI-standard/). | Use the [canonical manifest](standard/public-interface.yaml), [JSON schemas](https://e-ai-model.github.io/EAI-standard/#schemas), [validator contract](docs/validator-core-contract.md) or [REST API](implementations/rest-api/). |
| **03 / Understand human action** | **04 / Verify interoperability** |
| Read the [educational purpose](docs/overview.md), [core concepts](docs/core-concepts.md) and [worked case](examples/semantic-alignment/meaning-split-valid.yaml). | Run the [Python reference validator](implementations/reference-validator/) or [independent Node implementation](implementations/independent-node/); read the [0.6 comparison](docs/independent-conformance-0.6.md). |

| **38** | **81** | **8** | **32** |
|:---:|:---:|:---:|:---:|
| [Normative rules](https://e-ai-model.github.io/EAI-standard/#rules) | [Dictionary entries](https://e-ai-model.github.io/EAI-standard/#dictionary) | [Conformance profiles](standard/conformance-profiles.yaml) | [Comparative evaluations¹](docs/independent-conformance-0.6.md) |

¹ Reproducible 0.6 engineering trial across the shared automatic scope of two separately authored implementations, not certification or proof of educational effectiveness. CP-05/06 are not implemented independently.

## Why EAI Standard?

The EAI Standard does not prescribe a didactic or pedagogical model. It makes visible which human actions are intended in a concrete educational or learning situation, what role AI takes, what human evidence still matters, which human dimensions should remain protected, and what happens when AI performs an intended human action.

The same grammar applies to the **teacher/professional** (didactic action, pedagogical action and professional judgement) and the **learner** (cognitive, metacognitive, social and self-regulatory action).

<p align="center"><img src="docs/images/eai-analysis.svg" alt="The analysis proceeds from context, goal, actor and process position through core human action and allocation to protection, evidence and handback if required." width="100%"></p>

## What's new in 0.6.0

| Area | Release |
|---|---|
| Evaluation scope | Every canonical rule and separate profile requirement accounted for; unresolved judgements remain explicit. |
| Diagnostics | `EAI-D034` reports otherwise unclassified schema failure. |
| Conformance | CP-06 includes evaluation-scope reporting; a self-declaration is not certification. |
| Interoperability | Python and independently authored Node implementations agree on the tested shared automatic scope (32 comparative evaluations; six exchange assertions). |
| REST | Version-bound HTTP transport, with separate structural validation and profile evaluation. No public API host is implied. |
| Compatibility | Explicit case-local `LOCAL-MS-*` namespace; historical snapshots retained. |

<p align="center"><a href="docs/independent-conformance-0.6.md"><img src="docs/images/eai-interoperability.svg" width="100%" alt="A version-bound case is evaluated by the Python reference validator and independently authored Node implementation; 32 comparative evaluations in their shared automatic scope."></a></p>

**[Release notes](https://github.com/E-AI-MODEL/EAI-standard/releases/tag/v0.6.0) · [Migration guide](docs/migration-0.5-to-0.6.md) · [Changelog](CHANGELOG.md)**

## Quick start

Use the published version with its corresponding schemas. The reference validator and the REST transport are tools, not normative artifacts.

```bash
git clone --branch v0.6.0 https://github.com/E-AI-MODEL/EAI-standard.git
cd EAI-standard
python -m pip install -r scripts/requirements.txt
python implementations/reference-validator/eai_validator.py \
  examples/edi-2.0/guided-practice-valid.yaml --profile CP-01
```

<details>
<summary><strong>Start the REST API locally</strong></summary>

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r implementations/rest-api/requirements.txt
cd implementations/rest-api
uvicorn app:app --host 127.0.0.1 --port 8000 --no-access-log
```

In a second terminal:

```bash
curl -fsS http://127.0.0.1:8000/health
```

See the [API documentation](implementations/rest-api/README.md) for request headers, input limits, OpenAPI and the distinction between schema validation and EAI conformance. The API is included in the repository; GitHub Pages serves static documentation, not the API service.

</details>

## The specification in depth

**Version:** `0.6.0` (official pre-1.0 release; not stable 1.0). [Licence scope](LICENSE-SCOPE.md) · [Canonical interface](standard/public-interface.yaml).

<details>
<summary><strong>Documentation and educational foundations</strong></summary>

## Semantic order before allocation

The standard starts by determining what a concept means in this case, where that meaning comes from, and which domain sets its boundary before comparing human and AI action.

The analysis follows one sequence, retaining the four anchors of a human action: context, goal, actor and process position. Concept meanings are distinguished where relevant before the observed AI contribution is interpreted.

For learner cases, **core learning action** is a learner-specific specialization of the broader `core_human_action`: the step to which the learner must personally give substantive meaning at that point in the learning process. This does not replace teacher/professional core actions.

Version 0.5 formalises **EAI Concept Positioning**: Education-native, Education-led, Shared, Technology-led and Technology-native. Positions describe where meaning comes from; they are not a quality scale. The same word may refer to different constructs and those meanings must be positioned separately.

The canonical definitions, positions, relations and rules are listed in [`standard/public-interface.yaml`](standard/public-interface.yaml). See [semantic alignment](docs/semantic-alignment.md) and [migration from 0.4](docs/migration-0.4-to-0.5.md). The [original proposal](proposals/0.5-semantic-alignment/) and [dictionary](dictionary/) retain their non-normative status.

## Pre-0.6 harmonization

The prior 0.5.1 candidate normalizes live registry metadata, validates complete
registry files, rejects unknown skill/intervention fields and records scoped
reasons for missing allocation detail. It adds 23 candidate operations only in
four documented priority domains. The published 0.5.0 snapshot stays fixed.
See [migration guidance](docs/migration-0.5-to-0.5.1.md) and the
[current coverage view](registries/coverage/current-status.yaml). The existing
[0.6 evaluation-scope proposal](proposals/0.6-evaluation-scope/) provides the design rationale for the canonical scope contract.

## What changed in 0.6

- Canonical `evaluation_scope` reports all rules and separate profile requirements exactly once when present. It distinguishes irrelevant, out-of-profile, unsupported, stopped and unresolved review or applicability.
- `EAI-D034` reports generic schema failure when no specific diagnostic applies.
- CP-06 declarations explicitly include scope reporting; a self-declaration does not establish a capability or provide certification.
- Reserved microstructure identifiers resolve to their registry; case-local `LOCAL-MS-*` identifiers may label local constituent operations and are not canonical IDs.
- See [migration from 0.5 to 0.6](docs/migration-0.5-to-0.6.md) and [conformance](docs/conformance.md).

## What changed in 0.5

- Concept positions now have canonical identifiers `POS-01` to `POS-05`. A case can distinguish multiple meanings of the same word using `concept_meanings[]`.
- `action_kind: core_learning_action` identifies a learner-specific action without creating a second action level.
- Education in the Loop, Task Density, the Support-Replacement Boundary, Evidence-Function Shift and Meaning-Making vs Addition now have canonical definitions and associated rules.
- `CP-08` adds semantic alignment to the conformance profiles; `CP-06` includes it.
- The 0.5 case and result schemas require an explicit version. The previous 0.4 schema source is pinned for migration and publication.

See [the changelog](CHANGELOG.md) for the full change record. The new terms and fields do not establish educational effectiveness.

</details>

<details>
<summary><strong>Information model, human action and protection</strong></summary>

## Basic unit

```text
context + goal + actor + process position
                |
         concept meanings (where relevant)
                |
         core human action
         (learner specialization where applicable)
                |
         microstructures (where needed)
                |
         observed AI contribution and allocation
         (task density for the core learning action)
                |
         protection and human evidence
                |
         handback, remediation and re-demonstration
         (where required)
```

A **core human action** is context-dependent and is always interpreted through four anchors: context, goal, actor and process position. An action is not inherently protected or unprotected merely because of its name.

A **microstructure** is a smaller constituent human operation inside the selected core human action when decomposition is needed. Registry microstructures can be reused across skills and cases, but they do not form a parallel case level beside the core human action.

## Design rules

1. The standard does not define universal educational phases. An existing educational model keeps its own phases and terminology through an adapter.
2. A core human action is interpreted through context, goal, actor and process position.
3. A core human action may contain multiple microstructures.
4. In a concrete case, selected microstructures are constituent operations of the selected core human action.
5. Human execution and AI execution are recorded separately.
6. The amount of AI output is not a measure of task takeover. The relevant question is which intended human action AI performs.
7. AI output is not automatically evidence of human action or learning.
8. Current performance, independent mastery, retention and transfer are different evidence claims.
9. Unknown information remains `unknown`; missing information is not silently filled in.
10. When AI performs a core human action and a claim about human mastery or professional judgement is required, the action must be returned to the human and made visible again unless equivalent direct human evidence already exists.
11. Protection is assessed per human dimension and with an explicit basis. Scientific evidence, law, recognised frameworks and local rules are not interchangeable sources of authority.
12. An educational model may refine the standard but may not change the meaning of canonical concepts.
13. A different presentation of the same semantics is not a reason to change the canonical information model.

## Canonical standard and supporting layers

The repository is deliberately layered:

- [`standard/`](standard/) contains the canonical public interface: definitions, concept positions, relations, rules, AI actions, evidence semantics, protection semantics, identifiers, diagnostics, conformance profiles and normative language;
- [`schemas/`](schemas/) contains machine-readable contracts associated with that interface;
- [`registries/`](registries/) contains extensible skills, microstructures and interventions;
- [`adapters/`](adapters/) contains **source-preserving** mappings to existing didactic, pedagogical and professional models;
- [`context/`](context/) contains overlays such as age, level, subject, curriculum, jurisdiction and externally defined requirements;
- [`evidence/`](evidence/) contains scientific grounding, claim-source mappings and evidence-informed protection guidance;
- [`system-profiles/`](system-profiles/) is a **non-normative technical companion layer** for the system configuration around an observable AI action;
- [`examples/`](examples/) contains worked cases;
- [`tests/`](tests/) contains conformance fixtures;
- [`implementations/`](implementations/) contains non-normative implementation material;
- [`dictionary/`](dictionary/) contains the non-normative, bilingual (EN/NL) **EAI Dictionary**: 81 concepts between education and technology, each with a concept position.

The **only authoritative list** of canonical artifacts is [`standard/public-interface.yaml`](standard/public-interface.yaml). Other documents refer to that manifest and do not maintain competing lists.

## Publication model

EAI distinguishes four publication products that must preserve the same semantics:

1. **Specification**: what the concepts and rules mean;
2. **Machine contract**: how that meaning is exchanged in machine-readable form;
3. **Conformance**: when an artifact or implementation applies the standard consistently;
4. **Implementation guidance**: how the standard can be used in concrete systems and educational contexts without introducing new canonical semantics.

See [`docs/standard-publication-model.md`](docs/standard-publication-model.md).

## Human and system are different analysis layers

The standard separates three questions:

1. **What can the technical system do and how is it configured?** This may optionally be described in a system profile.
2. **What does the system actually do in this task?** This is described with canonical AI actions.
3. **What does that AI action mean for the intended human action, required protection and available human evidence?** This is the EAI analysis.

```text
SYSTEM PROFILE
model + inference + orchestration + context + tools + autonomy
                         |
                         v
OBSERVABLE AI ACTION
question / hint / classify / recommend / perform / execute
                         |
                         v
EAI STANDARD
human action / allocation / protection / evidence / handback / remediation
```

The central boundary rule is:

> **Functional correspondence does not imply construct equivalence.**

A system may, for example, persist information, solve a novel task or recommend an intervention. That does not make system memory the same construct as human retention, novel system task performance the same as human transfer, or an AI recommendation the same as professional judgement.

See [`docs/human-system-boundary.md`](docs/human-system-boundary.md) and [`system-profiles/human-system-boundary.yaml`](system-profiles/human-system-boundary.yaml).

## Source-preserving adapters

An adapter does not rewrite an existing educational model into EAI terminology. The original source structure is preserved first. EAI mappings are added separately. A source element without a defensible mapping remains present and is explicitly marked as unmapped.

This prevents models such as Expliciete Directe Instructie 2.0 (EDI), Direct Instruction or Explicit Instruction from being simplified merely to fit the standard.

The first instruction adapters are candidates:

- [`adapters/explicit-instruction-archer-hughes/`](adapters/explicit-instruction-archer-hughes/): Archer & Hughes Explicit Instruction;
- [`adapters/edi-2.0/`](adapters/edi-2.0/): Expliciete Directe Instructie 2.0;
- [`adapters/direct-instruction-engelmann/`](adapters/direct-instruction-engelmann/): capital-D Direct Instruction in the Engelmann tradition.

The repository also includes the [formative assessment cycle adapter](adapters/formatieve-toetscyclus-gulikers-baartman/) for Gulikers and Baartman. The instruction-family comparison below concerns the three instruction adapters, not the formative assessment cycle.

The models are deliberately not merged. The family index in [`adapters/direct-explicit-instruction-family/`](adapters/direct-explicit-instruction-family/) makes overlap and structural differences visible without claiming equivalence.

## Human action and microstructures

In addition to broad teacher/professional and learner skills, sixteen microstructure registries decompose skills into smaller human operations.

Registries whose primary skills all meet the deep-coverage contract:

- argumentation;
- professional diagnosis and interpretation of learner evidence;
- scaffolding, feedback and fading support;
- professional evaluation and reflection: comparing options, reflecting on one's own process and adapting later practice;
- learner self-regulation and metacognition;
- learner orientation and knowledge building;
- learner creation and production;
- learner social interaction and collaboration.

Registries where most primary skills meet it:

- pedagogical and relational professional judgement (12 of 16);
- instruction and modelling: explaining, choosing examples and representations, modelling and regulating complexity (6 of 7);
- retrieval, independent reperformance, retention and transfer (6 of 8).

Candidate registries with mainly partial coverage:

- learner inquiry and source evaluation;
- learner reasoning and problem solving;
- learner AI interaction: directing, checking and correcting AI and making its contribution traceable;
- teacher assessment and evidence judgement;
- teacher task and evidence design (2 of 16 primary skills deep).

Per-skill status is in [`registries/coverage/skill-status.yaml`](registries/coverage/skill-status.yaml).

Deep coverage is a checked status: every observable example of the skill is covered by an operation, each operation states risk, signal, prompt, remediation and evidence type, and the registry is placed in the construct map and used in a conformant and a non-conformant worked example. [`scripts/deep_contract.py`](scripts/deep_contract.py) checks this in CI; see the [registry coverage audit](docs/registry-coverage-audit.md). The registry index is in [`registries/index.yaml`](registries/index.yaml).

## Protection assessment

EAI can propose what should remain human, evidenced or under meaningful human control once the contextual core human action and actual human-AI allocation are known.

Protection is deliberately multi-dimensional. The standard separately represents:

- human execution;
- human judgement;
- human evidence;
- effective human oversight;
- human authority to intervene;
- handback;
- re-demonstration;
- direct human interaction.

Each dimension can be `required`, `strongly_recommended`, `recommended`, `conditional`, `delegable` or `unknown`. A single blanket `protected: true/false` flag is not conformant because it hides what is actually being preserved.

Protection conclusions are also source-qualified. EAI distinguishes an EAI normative rule, applicable law or regulation, scientific evidence, a recognised framework, a professional standard and an institutional rule. Their authority and bindingness must not be conflated.

The canonical vocabulary is [`standard/protection.yaml`](standard/protection.yaml) and the machine contract is [`schemas/protection-assessment.schema.json`](schemas/protection-assessment.schema.json). Evidence-informed candidate guidance is in [`evidence/protection-guidance.yaml`](evidence/protection-guidance.yaml). Jurisdiction-specific mappings, such as selected EU AI Act and GDPR requirements, remain in context overlays such as [`context/eu-regulatory-protection.yaml`](context/eu-regulatory-protection.yaml).

See [`docs/protection-assessment.md`](docs/protection-assessment.md).

## System profile companion layer

[`system-profiles/`](system-profiles/) can describe a concrete AI configuration without pulling technical system properties into normative EAI human-action semantics.

The existing eight-layer technical structure remains deliberately stable. Alternative human-readable groupings are treated as projections of the same information, not as reasons to redesign the semantic model.

The companion layer distinguishes:

- what a system **supports**;
- what is **enabled** in a deployment;
- what is actually **observed** in a concrete case;
- the **evidence basis** for a technical assertion.

It also distinguishes internal model checks, source verification, independent external verification and human verification.

</details>

<details>
<summary><strong>Conformance, validation and publication</strong></summary>

## Conformance

From 0.4.0 onward, conformance and information uncertainty are separate result dimensions.

**Conformance:**

- `conformant`;
- `non_conformant`.

**Information state:**

- `complete`;
- `contains_unknowns`;
- `incomplete`.

An artifact can therefore be correctly represented according to the standard while still containing explicitly unknown information. Preserving uncertainty is not a failure. Silently turning that uncertainty into a stronger conclusion may be.

Conformance results use canonical profile identifiers such as `CP-01` and `CP-03`. Validators return structured diagnostics with a `severity` and a separate `effect`. See [`docs/conformance.md`](docs/conformance.md), [`standard/diagnostics.yaml`](standard/diagnostics.yaml) and [`standard/conformance-profiles.yaml`](standard/conformance-profiles.yaml).

## Run the checks

Use Python 3.12 (the CI version) and a Git checkout with full history:

```bash
python -m pip install -r scripts/requirements.txt
python scripts/validate.py
python scripts/check_migration_0_5.py
python scripts/check_harmonization.py
python scripts/render_dictionary.py --check
python scripts/build_schema_site.py
```

These checks validate schema structure, local references, repository metadata, example documents, expected schema validity of fixtures, dictionary views and the pinned 0.4-to-0.5 example migration. They do not execute every normative EAI rule, adjudicate educational meaning, certify an implementation or establish independent mastery. The reference validator executes machine checks separately. The independent Node comparison and REST transport tests run in the publication gate. Results cover the tested automatic requirements of CP-01–04, CP-07 and CP-08; CP-05/06 are not implemented independently. See the [0.6 interoperability report](docs/independent-conformance-0.6.md).

[CI results](https://github.com/E-AI-MODEL/EAI-standard/actions) | [Conformance suite](docs/conformance-suite.md)

## Schema publication

The [EAI Standard Portal](https://e-ai-model.github.io/EAI-standard/) is a browsable view of the current release and pinned historical repository sources: concepts, relations, schemas, rules, evidence, cases, adapters and versions. The [publication workflow](.github/workflows/publish-schemas.yml) generates it, validates schema references and publishes Git tags and releases from the source pins. It does not add normative content. When GitHub Pages is enabled with GitHub Actions as its publishing source, the intended site is `https://e-ai-model.github.io/EAI-standard/`.

- `schemas/`, `system-profiles/` and `dictionary/` serve the current release schema views.
- `releases/0.6.0/` serves the 0.6 release views.
- `releases/0.5.1-candidate/` serves the immutable 0.5.1 historical snapshot.
- `releases/0.5.0-candidate/` serves the immutable published 0.5 views.
- `releases/0.4.0-candidate/` serves the pinned 0.4 schema views.

The generated site includes the licence text, scope and attribution notices at its root and alongside the version-specific schema collections. Use the [pinned source map](schema-snapshots.json) when HTTP publication is unavailable. Version selection must follow the declared standard version, not successful validation against an arbitrary schema. A successful site build is not evidence of a live deployment; concept identifier URLs under `id/` are a separate publication concern.

## Identifiers and versions

Canonical concepts use stable identifiers such as `EAI-R007`, `EV-03`, `AIA-09`, `PRT-04`, `TSK-035`, `LSK-071` and `AIS-001`. [`standard/identifiers.yaml`](standard/identifiers.yaml) also defines a candidate strategy for globally identifiable HTTP URIs without requiring JSON-LD or RDF.

`standard_version` identifies the EAI Standard release. `artifact_version`, `source_version` and `profile_version` have narrower lifecycle meanings where needed. Generic top-level `version` is deprecated for canonical artifacts.

Normative terms such as `MUST`, `SHOULD` and `MAY` follow BCP 14. See [`standard/normative-language.md`](standard/normative-language.md).

</details>

<details>
<summary><strong>Language, governance, evidence and open-standard boundaries</strong></summary>

## Language policy

English is the default language for canonical semantics, public documentation, registries and implementation guidance. Original-language terminology is preserved where it belongs to a source model, publication, proper name or external official framework. A translation or localised presentation may be added, but it must not silently replace or redefine canonical meaning.

For source-preserving adapters this means, for example, that official EDI source labels such as `Voorkennis`, `Begeleide inoefening` and `Kleine lesafsluiting` remain in their original Dutch form even though the adapter documentation and EAI interpretation are in English.

## Extensions

Local or vendor-specific data may be added only through explicitly namespaced extensions. An extension may not redefine a canonical concept. Implementations that do not understand an extension may preserve it without interpreting it.

## What the standard does not do

The EAI Standard:

- does not select a preferred didactic approach;
- does not prescribe a pedagogical theory;
- does not determine which tool or language model must be used;
- does not use a total score for "good" or "bad" AI use;
- does not bind the base standard to one age group, education level, subject, curriculum or jurisdiction;
- does not treat a produced final artifact as automatic evidence of learning;
- does not present structural conformance as evidence of educational quality or effectiveness;
- does not equate technical AI capability with human knowledge, learning, judgement or responsibility;
- does not convert scientific findings, external frameworks or legal sources into interchangeable forms of authority;
- does not provide legal advice or replace competent legal assessment;
- does not attempt to replace general AI risk, governance, security or system standards.

Level, age, subject, curriculum, jurisdiction and specific educational models are added as extensible context or source-preserving adapters.

## Scientific grounding

The evidence layer is separate from the normative standard. AI-specific claims prioritise recent research from 2025-2026. Claims are explicitly linked to sources and receive a provisional evidence-strength rating. A source does not automatically create a normative rule, and scientific alignment is not the same as direct validation of the standard itself.

Model adapters distinguish **model-definition sources** from **effectiveness evidence**. [`evidence/construct-map.yaml`](evidence/construct-map.yaml) provides the reverse view by showing which scientific claims support, constrain or merely align with an EAI rule, construct or registry. [`evidence/protection-guidance.yaml`](evidence/protection-guidance.yaml) uses those bounded claims to propose candidate protection patterns without presenting evidence as law.

## Governance and open-standard status

The original EAI Standard material is licensed under [Apache-2.0](LICENSE), subject to the scope and third-party boundaries in [LICENSE-SCOPE.md](LICENSE-SCOPE.md). See [NOTICE](NOTICE) for attribution. External educational models, publications and other third-party material retain their own applicable rights. The release is not an approved or registered sector standard.

See [`GOVERNANCE.md`](GOVERNANCE.md) and [`docs/edustandaard-readiness.md`](docs/edustandaard-readiness.md).

## Version and citation

Use the exact `standard_version` and the repository commit when referring to a release. Before 1.0, breaking changes may still occur when they are explicit and documented. See [CHANGELOG.md](CHANGELOG.md), [versioning](docs/versioning-and-identifiers.md) and [ROADMAP.md](ROADMAP.md).

</details>

---

[**Live EAI Standard portal ↗**](https://e-ai-model.github.io/EAI-standard/) · [Dictionary EN](dictionary/en.md) · [Dictionary NL](dictionary/nl.md) · [Contributing](CONTRIBUTING.md) · [Governance](GOVERNANCE.md) · [Licence](LICENSE)
