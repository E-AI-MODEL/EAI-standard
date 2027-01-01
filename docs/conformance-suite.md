# Conformance suite

The EAI conformance suite is the executable expression of already-published semantics. It is not the source from which semantics are inferred.

## Purpose

The suite should allow independent implementations to determine whether they interpret the same EAI release in compatible ways.

A conformance test case should specify the canonical `CP-*` profile, `standard_version`, input artefact, expected `conformance`, expected `information_state`, expected material diagnostics and the canonical rule being tested.

## Required test families

The broader suite should cover at least:

1. required structural fields and canonical identifier references;
2. preservation of explicit unknowns;
3. multiple process positions and explicit core-action process anchors;
4. human and AI execution separation;
5. microstructure decomposition where allocation differs materially;
6. structured human evidence and claim-evidence fit;
7. supported performance versus independent mastery;
8. retention versus transfer;
9. handback and re-demonstration;
10. remediation followed by new evidence;
11. teacher/professional and learner actions in the same case;
12. structured human control, including nominal versus effective intervention authority;
13. source-preserving adapter behaviour and retained unmapped source elements;
14. context overlays that refine without redefining;
15. namespaced extensions;
16. detection/classification versus professional diagnosis;
17. pedagogical and relational judgement cases;
18. optional semantics retained without private reinterpretation;
19. conformance with material unknown information;
20. non-conformance caused by coercing unknowns into stronger claims;
21. dimension-specific protection assessment;
22. legal, scientific, framework and institutional protection bases remaining distinct;
23. protection authority overstatement and unresolved applicability;
24. machine, hybrid and human-review validator boundaries.

These families include hybrid and human-review semantics. Coverage does not make those judgements machine-authoritative.

## Rule coverage matrix

`tests/conformance/machine-rule-matrix.yaml` is the coverage contract for complete rules classified as `machine` in `standard/rule-executability.yaml`.

The specification-side matrix is currently green. Every machine rule has deterministic positive and negative coverage in `tests/conformance/machine-rule-fixtures.yaml`; no machine rule has a pending required fixture.

The fixtures use one minimal conformant base case plus explicit JSON-Pointer mutations. This allows independent validators to reproduce the exact test input rather than infer it from prose.

During fixture hardening, rules for which only a structural fragment was deterministic were reclassified as `hybrid`. A green matrix must never be achieved by pretending that contextual educational, legal or evidential judgement is machine-decidable.

## Review-rule fixtures

[`tests/conformance/review-rule-fixtures.yaml`](../tests/conformance/review-rule-fixtures.yaml) covers the `hybrid` and `human_review` rules that the machine matrix leaves out. It reuses the machine-fixture base case and mutation contract. Each fixture records two expectations:

- `expected_review`: the result a reviewer applying the complete rule must reach, with the rule's canonical diagnostic;
- `expected_automatic`: what an automatic validator may report. For most fixtures the case stays automatically conformant and the rule must be reported as not decided. A validator that emits the review diagnostic on its own authority fails the fixture.

Where a case cannot express a rule (adapters, overlays, claims about results, the order of design reasoning), the file's `not_case_testable` section records why and where the rule is tested or reviewed instead.

[`run_review_fixtures.py`](../implementations/reference-validator/run_review_fixtures.py) checks the review expectations against the canon and the automatic expectations against the reference validator. [`route_status.py --require-test-coverage`](../scripts/route_status.py) fails CI when a rule or diagnostic code has neither a test case nor a recorded reason.

The review expectations are fixed interpretations for review and training. They are not executed as automatic verdicts.

## Expected-result rule

Tests should assert the smallest diagnostic set needed to establish the expected result. Validators should not be rewarded for emitting several diagnostics that merely restate the same semantic failure.

Additional non-blocking diagnostics may be permitted when independently true and when they do not change the expected conformance result.

A retained unmapped source element under `CP-04` may produce informational diagnostic `EAI-D015`; that diagnostic is not a conformance failure and does not by itself make the information state incomplete or unknown.

## Reference validator

A reference validator should validate canonical schemas, resolve references, evaluate machine rules, evaluate only the deterministic portion of hybrid rules, surface required human review, emit canonical diagnostics, preserve unresolved information and return conformance and information state separately.

It must not calculate a total EAI quality score, decide educational effectiveness, infer missing evidence, treat an unknown as failed or safe, or turn an example, adapter, scientific claim, legal overlay, LLM judgement or implementation heuristic into a new normative rule.

See [the validator contract](validator-core-contract.md) for the implementation
boundary. CI also runs
[`check_harmonization.py`](../scripts/check_harmonization.py): it checks complete
registry consistency, per-skill coverage, current migration and preservation of
the released snapshots, and [`deep_contract.py`](../scripts/deep_contract.py):
it checks that every skill marked deep has a complete and usable decomposition
that is used in worked examples. These checks complement the machine fixtures;
they do not turn candidate coverage into empirical validation.

## Release gate

The specification-side fixture gate is satisfied: the machine-rule matrix contains no required `pending` entries.

The reference validator runs the complete machine-rule fixture matrix in [CI](../.github/workflows/validate.yml). Its [fixture runner](../implementations/reference-validator/run_fixtures.py) checks schema validity, conformance, information state and diagnostics against the expected results. CI also runs the validator's regression tests. A passing run shows that this implementation agrees with the published machine fixtures for that commit.

This does not show that the full profile was reviewed. A passing automatic result does not decide the remaining parts of hybrid rules or any rules reserved for human review. See [Reading a passing result](../implementations/reference-validator/README.md#reading-a-passing-result).

The 0.6 interoperability gate is separate: two independent implementations must represent the same cases and obtain compatible results against the published suite. The reference validator's CI run alone does not satisfy that gate. The [0.6 interoperability report](independent-conformance-0.6.md) records the separate implementation and the exact shared tested scope.

A release should be blocked if a change to canonical semantics causes an unexplained change in expected conformance behaviour. Intentional breaking candidate changes before 1.0 must update expected fixtures, migration guidance and `CHANGELOG.md` together.
