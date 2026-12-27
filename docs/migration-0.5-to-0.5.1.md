# Migrating from 0.5.0 to 0.5.1 candidate

The working candidate is `0.5.1-candidate`. This pre-0.6 maintenance candidate
keeps the existing EAI concepts, rule identifiers and meanings. It tightens
representation and reporting contracts. It is not the 0.6 interoperability release.

## Released material stays fixed

The `0.5.0-candidate` pin remains
`316b54f1798431ef14cd406fe6c84701fa00da63`. The `0.4.0-candidate` pin is also
unchanged. Published versioned schema views are generated from those original
commits. Existing Git tags are not moved. The original registry coverage audit
is retained unchanged as a historical baseline.

Use the versioned schema URLs for historical documents. The unversioned schema
URLs follow the working candidate, as before. No 0.5.1 pin or release is created
by this change.

## Contract changes

| Artifact | 0.5.1 action | Compatibility effect |
|---|---|---|
| Case | Set `standard_version` to `0.5.1-candidate` | The current schema rejects a 0.5.0 version label; use its historical schema instead |
| Case allocation | Supply operations, or a scoped `decomposition` declaration | CP-01 may stay broad; CP-02/03/08 no longer report missing allocation detail as complete without a rationale |
| Result | Preserve the existing envelope; read the validator extension's explicit coverage | Do not infer review coverage from `conformance`; canonical coverage remains the existing 0.6 proposal |
| Skill/intervention | Move custom fields into `extensions` | Unknown direct fields and misspellings are rejected |
| Registry file | Replace top-level `version` with `artifact_version`, add current `standard_version` | Artifact revisions remain separate from standard versions |
| Microstructure file | Use `registry_focus`, index registry ID and explicit human actor | Earlier focus IDs are retained as `legacy_id`; existing operation IDs are unchanged |
| Complete registry | Validate against `schemas/registry.schema.json` | Container metadata, families and groups are checked as well as items |

These are intentional, documented candidate contract changes before 1.0.
They tighten previously permissive data acceptance without changing the meaning
of an existing EAI identifier. Do not silently relabel arbitrary historical
documents. The repository examples were checked: their sole case-content change
is the standard version. Historical proposals and source-map partitions retain
their own lifecycle and version declarations.

## Missing values

| Representation | Meaning |
|---|---|
| Omitted optional field | No assertion supplied in that field |
| `null` | An explicit absence or unresolved value only as documented for that field; never automatically false or zero |
| Empty evidence list | No evidence items supplied, not proof that no evidence exists |
| Empty `unknowns` list | No unknowns reported, not proof that everything is known |
| Empty human-control object | No control information supplied; the validator reports uncertainty |
| `decomposition.status: provided` | At least one operation must be supplied |
| `decomposition.status: not_needed` | A scoped rationale explains why no smaller operation is needed; its adequacy remains review-dependent |
| `decomposition.status: unknown` | Whether or how decomposition is needed remains unresolved |
| `decomposition.status: not_assessed` | That question has not been assessed |

`decomposition` always carries a non-empty `rationale`. It does not force every
skill to have a separate tree. The validator checks representation, not whether
the rationale is educationally sufficient.

CP-03 without observations for a non-`none` claim reports incomplete information
unless material uncertainty is explicitly recorded. An explicit unknown can
preserve a bounded representation; it cannot establish mastery. The validator
does not determine whether an unknown's free-text reason adequately qualifies a
claim. That remains substantive review work.

## Reading a result

The reference validator's namespaced extension retains `machine_checks_completed`
and `full_profile_evaluated: false`. It now also supplies an `evaluation_scope`
object with `completed`, `stopped_at`, `rules_decided` and `rules_not_decided`.
The latter gives a reason for each undecided rule. The two lists account for all
canonical rules exactly once. Structural portions of hybrid rules are never
reported as a complete decision on that rule. A stopped evaluation leaves all
rules undecided; artifact applicability remains explicitly undetermined where
the implementation cannot establish it.

This remains implementation-specific reporting, aligned with the existing
[0.6 proposal](../proposals/0.6-evaluation-scope/). It does not canonise that
proposal, its diagnostic `EAI-D034`, or an artifact/profile applicability map.
The canonical result envelope changes only its standard-version label and field
descriptions. A passing automatic result remains insufficient for full-profile
approval; use `--require-full-review` at such a gate.

## Coverage and remaining work

`registries/coverage/skill-status.yaml` accounts for every current skill.
The 23 added candidate operations address assessment, problem solving, task
design and source evaluation. New links are marked partial; no skill is promoted
to deep coverage merely because a new file exists. Existing operations are
reused where applicable. These additions do not claim empirical validation.

The 0.6 gate still requires compatible results from independent implementations.
The intent-exchange proposal's two consumers are a bounded experiment from the
same project, not evidence that the full gate has been met.

## Checks

```sh
python scripts/validate.py
python scripts/check_migration_0_5.py
python scripts/check_harmonization.py
python implementations/reference-validator/run_fixtures.py
python implementations/reference-validator/self_tests.py
python proposals/intent-exchange/test_exchange.py
python scripts/render_dictionary.py --check
python scripts/build_schema_site.py
python scripts/test_portal.py
```

The migration and publication checks need the original pinned Git objects and
full repository history in CI. The older 0.4-to-0.5 check now compares those two
frozen sources, rather than assuming that the working tree is still 0.5.0.
