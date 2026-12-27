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
| Learner | 56 | 13 | 23 | 20 |
| Cross-cutting AI interaction | 24 | 0 | 11 | 13 |

Ten microstructure registries contain 116 operations. The 23 added operations
address four documented allocation/evidence gaps: assessment judgement,
reasoning/problem solving, task design and inquiry/source evaluation.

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

The initial priorities remain relevant for review. The four added domains have
candidate operations, not a claim of exhaustive coverage. Instruction/modelling,
knowledge building, creation, collaboration and professional reflection retain
their existing partial or uncovered status unless an actual mapping supports an
update.

## Executable consistency checks

`scripts/validate.py` validates complete registry envelopes and item schemas.
`scripts/check_harmonization.py` checks identifier uniqueness, skill families,
operation groups, explicit relations, evidence-type references, all per-skill
coverage entries and summary counts. It also checks the historical snapshot pins
and the unchanged initial audit.

Those checks detect inconsistent representation. They do not decide whether a
decomposition is educationally sufficient or empirically validated.
