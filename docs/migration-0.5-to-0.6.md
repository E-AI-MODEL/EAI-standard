# Migration from 0.5.1 to 0.6.0

Version 0.6 adds executable, source-qualified conformance scope. It does not redefine
EAI educational meanings, dimensions, scales, protected actions, evidence claims
or an intervention's effectiveness. The historical 0.4.0, 0.5.0 and 0.5.1 candidate
sources keep their pinned versioned schemas.

## Result contract

- Change the declared standard version to `0.6.0` only after migrating the artifact.
  Do not silently substitute the working schema for a pinned older version.
- Read canonical `evaluation_scope` beside `conformance` and `information_state`.
  It identifies the decision coverage, not educational adequacy.
- `completed: false` gives the stopping stage; every rule and standalone profile
  requirement is then undecided with `evaluation_stopped`. A completed run can
  still contain open substantive judgements. Every version-bound rule and
  standalone requirement is represented exactly once.
- CP-06 requires the scope field; other profiles require it for a positive result
  whenever a relevant or potentially relevant requirement remains undecided. The
  reference implementation emits it on all results.
- Generic schema failures use `EAI-D034` where no specific EAI diagnostic applies.
- The previous namespaced reference-validator receipt remains an optional
  compatibility extension. The canonical scope field takes precedence; a receipt
  with contradictory duplicate scope is invalid for that implementation.

Schema consumers must use the 0.6 result schema, including the relative
`evaluation-scope.schema.json` reference. The 0.5 result schema cannot interpret
these additional fields and must not validate them as 0.5.

## Case-local IDs

A constituent operation may be local to a case without claiming canonical registry
meaning. Prefix it with `LOCAL-MS-`; its label carries the case-specific meaning
and it must not appear as a reusable registry reference. The reserved `MS-`
prefix continues to require resolution. Three historical illustrative cases
used unregistered identifiers; their current versions now use
`LOCAL-MS-EXAMPLE-ADJUST-SUPPORT` or `LOCAL-MS-EXAMPLE-REASON` with unchanged
observations, actions, labels, allocation, evidence and remediation. The
historical versions are not edited. This is an identifier migration, not a
new microstructure taxonomy.

## CP-05, CP-06 and CP-07

The unchanged skill and remediation item schemas are now listed alongside the microstructure item schema in the canonical manifest for CP-05. The complete registry-container schema remains a supporting contract; registry content is not promoted to canonical semantics.

The [implementation declaration schema](../schemas/implementation-declaration.schema.json)
adds the explicit declaration `evaluation_scope_reported: true`, while the
receipt reports which claims it can actually verify. The declared capability
to produce structured diagnostics and protection assessments still needs
independent evidence. CP-07 can evaluate a standalone protection assessment or
an embedded case assessment. Neither representation resolves substantive legal,
professional or educational applicability without appropriate review.

## Verification

Run the machine fixtures, reference-validator self tests, repository harmonization
and the independent conformance comparison on the same pinned source, recording the
input hash, version, selected profile, observable diagnostic differences and
scope. A REST wrapper using the same reference validator is not an independent
implementation.
