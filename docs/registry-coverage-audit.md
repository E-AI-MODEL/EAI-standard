# Registry coverage audit

The skill inventory is broader than its current decomposition into human
operations. A named skill is not evidence that all relevant human/AI allocations
can already be exchanged at operation level.

## Sources and lifecycle

- `registries/coverage/skill-microstructure-coverage.yaml` is the unchanged initial audit.
- `registries/coverage/resolution-log.yaml` records accepted corrections and remaining work.
- `registries/coverage/skill-status.yaml` accounts for every current skill.
- `registries/coverage/current-status.yaml` reports the checked current totals.

The older audit retains its original standard version. Live views declare the
current candidate. Artifact revisions are independent from standard versions.

## Current coverage

| Skill inventory | Skills | Deep candidate coverage | Partial | No sufficient decomposition |
|---|---:|---:|---:|---:|
| Teacher/professional | 57 | 38 | 19 | 0 |
| Learner | 56 | 33 | 23 | 0 |
| Cross-cutting AI interaction | 24 | 0 | 23 | 1 |

Sixteen microstructure registries contain 215 operations. The 23 operations
added in COV-RES-003 address four documented allocation/evidence gaps:
assessment judgement, reasoning/problem solving, task design and
inquiry/source evaluation. The 43 operations added in COV-RES-004 cover the
twenty learner skills that had no decomposition: orientation and knowledge
building, creation and production, and social interaction and collaboration.

COV-RES-004 reuses earlier EAI material instead of inventing new operations.
Operation names adapt the micro-skills listed per core action in
`office-prompt-architect-eai` and the learner core learning actions,
microdescriptors and AI takeover risks of the E_AI 5.6 task-density matrix in
`eai-model-5-serie`. Micro-skills that concern project organisation rather
than a learner operation, and all scores, score bands and task-density norms,
were left out. Subject-specific microsteps, such as the curriculum nodes in
`eai-classroom` and `education-knowledge-framework`, belong in context profiles
or case-local operations rather than in these general registries.

COV-RES-006 decomposes the AI-interaction skills. The learner AI-interaction
registry adds 15 operations that concern AI participation itself: directing
the AI, checking and correcting its output, and making its contribution
traceable. They adapt the learner observations and fixes of the EAI Rubrics
12.3 master set (epistemic reliability, technological integration and
visibility, bias correction, task density, co-regulation and learning
continuity) and the justification mapping, AI-free zones and comparison
strategies in section 12.3 of the EAI promptbook. Rubric bands and scores were
left out. Three teacher operations in the task and evidence design registry
cover AI-free steps, the distribution of thinking actions between learner and
AI, and assessment claims after AI participation. Checking sources, telling
confidence from evidence and reperforming without AI are reused from existing
registries. AIS-011 (what information may be given to an AI system) stays
`none`: the EAI sources treat privacy as a system guardrail, not as a human
operation.

COV-RES-007 lifts the three learner registries from COV-RES-004 to deep. Every
operation now carries evidence types, the registries have construct-map entries,
and each has a conformant and a non-conformant worked example in
`examples/knowledge-building/`, `examples/creation/` and
`examples/collaboration/`. Four operations close the remaining gaps in
observable examples: a main question (MS-LKB-20) and a summary (MS-LKB-21) from
the micro-skills "Hoofdvraag formuleren" and "Samenvatten", responding to the
point another person made (MS-LSC-13) from the E_AI 5.6 microdescriptor
"reageert op idee van ander", and choosing wording for purpose and audience
(MS-LCP-13). The EAI promptbook treats formulating as a secondary action that
AI may largely take over in many tasks; MS-LCP-13 exists so that a case can
record when wording is the target and must stay with the learner. All twenty
skills in these registries meet the deep-coverage contract.

COV-RES-008 adds a teacher registry for instruction and modelling. Its sources
are read against the standard rather than copied. The EAI promptbook
decomposes the teacher's core action in an instruction phase into activating,
visualising and checking understanding. Activating is kept, but tied to the
thinking the goal requires rather than to curiosity alone. Visualising is tied
to the feature learners find difficult, as in worksheet 8 of the trainer
manual, and an operation is added for stating where an analogy or model
misleads, because a representation also carries features that do not match.
Checking understanding reuses the diagnostic operations. The promptbook's
division of work for its example (AI generates options, the teacher selects)
is treated as a description of that case, not as a rule. Wait time is not
decomposed because no EAI source describes it. TSK-020 to TSK-024 and TSK-026
meet the deep-coverage contract; TSK-025 stays partial.

COV-RES-009 decomposes the last teacher skills without operations and the
partial ones without item-level links. A new registry covers comparing
options, reflecting on one's own process and adapting later practice. Its
main source, worksheet 17 of the trainer manual, asks what went well, what
was difficult, who did the thinking and what the next iteration is. "Who did
the thinking" becomes part of reconstructing decision points; "what went
well" stays a starting question, because it does not separate reflection
from description. The manual's request for rules "for every prompt from now
on" is not copied: a change is tied to the kind of case it is meant for. New
operations in existing registries cover eliciting prior knowledge, design
constraints, anticipating misconceptions, prompting planning and
monitoring, stating and grounding a boundary, and stating and checking a
goal. All 57 teacher skills now have operations; 38 meet the deep-coverage
contract.

New links are partial. They are not promoted to deep coverage merely because a
file or link exists. The earlier deep judgements were checked against the
deep-coverage contract in COV-RES-005; all 37 meet it after six missing
operations were added. Deep remains a candidate development status, not
empirical construct validation. The new registries explicitly state that their
boundaries need independent and contextual testing.

The per-skill view lists every operation linked to the skill at item level
and is checked against the operations' `contributes_to` relations. An empty
list means that no operation is linked at item level; earlier bundle-level
coverage and its basis remain in the initial audit and resolution log.

## Deep-coverage contract

Deep used to be a judgement that the registry covered a skill "directly and
substantially". Since COV-RES-005 it is a checked status. The contract follows
the EAI analysis method from the promptbook and trainer materials: inventory
the actions, select the core action, decompose it into micro-skills and state
for each how it shows in behaviour or work.

| Criterion | A deep skill meets it when |
|---|---|
| D1 complete | every observable example of the skill is covered by at least one operation that contributes to it, recorded as `observable_coverage` in `skill-status.yaml` |
| D2 usable | every operation named in D1 states an AI takeover risk, an observable signal, a diagnostic prompt, a remediation hint and at least one canonical evidence type |
| D3 positioned | the registry of every operation named in D1 has an entry in `evidence/construct-map.yaml` |
| D4 exemplified | the registry of every operation named in D1 is used by at least one conformant and one non-conformant case in `tests/conformance/*-cases.yaml` |

`scripts/deep_contract.py --require` runs in CI and fails when a deep skill
misses a criterion. Meeting the contract means the decomposition is complete
and usable; it is still a candidate status, not empirical construct
validation. Partial skills are not held to the contract.

## Selection rule

Add or reuse a smaller operation where it distinguishes materially different
human/AI execution, support, evidence, handback, remediation or regulation.
Do not create a separate decomposition merely to make inventories equally full.
Argumentation is not a substitute for all reasoning. A generic choice operation
is not treated as ethical reasoning. AI-interaction skills reuse human operations
where possible rather than acquiring a parallel tree by default.

The initial priorities remain relevant for review. The added domains have
candidate operations, not a claim of exhaustive coverage. Teacher
instruction/modelling and professional reflection were decomposed in
COV-RES-008 and COV-RES-009. The cross-cutting AI-interaction skills keep their
partial status, and AIS-011 stays uncovered, until an actual mapping supports
an update.

## Executable consistency checks

`scripts/validate.py` validates complete registry envelopes and item schemas.
`scripts/check_harmonization.py` checks identifier uniqueness, skill families,
operation groups, explicit relations, evidence-type references, all per-skill
coverage entries and summary counts. It also requires an item-level
`contributes_to` relation for every operation, derives `microstructure_refs`
from those relations, rejects labels that are not verb + object and checks
`observable_coverage` entries. `scripts/deep_contract.py` checks the
deep-coverage contract. The historical snapshot pins and the unchanged initial
audit are checked as before.

Those checks detect inconsistent representation. They do not decide whether a
decomposition is educationally sufficient or empirically validated.
