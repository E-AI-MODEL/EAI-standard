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
| Teacher/professional | 57 | 24 | 25 | 8 |
| Learner | 56 | 13 | 43 | 0 |
| Cross-cutting AI interaction | 24 | 0 | 11 | 13 |

Thirteen microstructure registries contain 159 operations. The 23 operations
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

New links are partial. They are not promoted to deep coverage merely because a
file or link exists. Earlier deep judgements remain candidate development
judgements, not empirical construct validation. The new registries explicitly
state that their boundaries need independent and contextual testing.

The per-skill view lists new item-level links. An empty list means no new
item-level mapping was introduced in this round; earlier bundle-level coverage
and its basis remain in the initial audit and resolution log.

## Selection rule

Add or reuse a smaller operation where it distinguishes materially different
human/AI execution, support, evidence, handback, remediation or regulation.
Do not create a separate decomposition merely to make inventories equally full.
Argumentation is not a substitute for all reasoning. A generic choice operation
is not treated as ethical reasoning. AI-interaction skills reuse human operations
where possible rather than acquiring a parallel tree by default.

The initial priorities remain relevant for review. The added domains have
candidate operations, not a claim of exhaustive coverage. Teacher
instruction/modelling, professional reflection and the cross-cutting
AI-interaction skills retain their existing partial or uncovered status unless
an actual mapping supports an update.

## Executable consistency checks

`scripts/validate.py` validates complete registry envelopes and item schemas.
`scripts/check_harmonization.py` checks identifier uniqueness, skill families,
operation groups, explicit relations, evidence-type references, all per-skill
coverage entries and summary counts. It also checks the historical snapshot pins
and the unchanged initial audit.

Those checks detect inconsistent representation. They do not decide whether a
decomposition is educationally sufficient or empirically validated.
