# Candidate reference validator

Status: **candidate, not authoritative.** Implementation version
`0.3.0`, implementing EAI Standard `0.6.0`.

The validator executes the machine-checkable parts of the
[validator contract](../../docs/validator-core-contract.md). It is non-normative
software. It does not decide educational adequacy, certify an implementation or
establish learner mastery.

## Usage

```sh
pip install -r scripts/requirements.txt
python implementations/reference-validator/eai_validator.py examples/edi-2.0/guided-practice-valid.yaml --profile CP-01
python implementations/reference-validator/run_fixtures.py
python implementations/reference-validator/self_tests.py
python scripts/check_harmonization.py
```

The default JSON output validates against the current conformance-result schema.
Exit 0 means no blocking automatic finding; exit 1 means a blocking finding.
`run_fixtures.py` checks the 17 machine-rule fixtures and their release matrix.
`self_tests.py` checks regression behaviour. CI also executes the harmonization
checks, historical migration checks and repository validation.

## Reading a passing result

```sh
python implementations/reference-validator/eai_validator.py examples/protection/ai-product-mastery-invalid.yaml --profile CP-03 --summary --require-full-review
```

This example can pass the automatic checks while leaving substantive findings
undecided. With `--require-full-review` the command exits 2 for an automatic pass
that does not establish full review. Blocking findings retain exit 1.

The namespaced extension reports:

- `artifact_sha256`, binding the result to the supplied artifact;
- `checks_executed` and `machine_rules_evaluated`;
- `machine_checks_completed`, distinct from `full_profile_evaluated: false`;
- `stopped_at`, identifying early termination;
- `evaluation_scope`, accounting for each canonical rule exactly once as decided
  or undecided, with reasons for open judgements.

An evaluated structural part does not close an entire hybrid rule. A stopped
evaluation reports all rules undecided. Standalone supporting artifacts do not
borrow the case's rule coverage; unresolved applicability remains explicit.
The older `evaluation_completed` flag remains for extension compatibility and
must not be treated as full-profile approval.

Canonical scope reporting and generic diagnostic `EAI-D034` remain the existing
[0.6 proposal](../../proposals/0.6-evaluation-scope/). This maintenance round uses
the implementation namespace and does not create a competing canonical field.

## Executed checks

| Area | Behaviour |
|---|---|
| Version and schema | Load the canonical manifest; reject an unsupported case version and malformed structure |
| Identifiers | Resolve AI actions, evidence types, protection requirements, concept positions, skills, microstructures and remediation IDs |
| Local references | Resolve process-position and evidence references; reject duplicate IDs and conflicting allocation markers |
| Source authority | Reject explicit scientific-evidence/binding-law conflicts and check typed protection bases |
| Human control | Preserve empty control information as uncertainty and detect explicit contradictory control declarations |
| Allocation detail | Under CP-02/03/08, require operations or a scoped explanation that decomposition is unnecessary before reporting complete information |
| Evidence gaps | Under CP-03, missing observations for a claim require explicit uncertainty or yield incomplete information |
| Unknown values | Preserve declared unknowns, null concept positions/action kinds and unresolved decomposition declarations |
| CP-04 | Check the adapter schema, source partition and declared standard version |
| CP-05 | Dispatch to the appropriate strict registry-item schema |
| CP-06 | Check the proposed declaration contract and retain that the declaration is unverified |

The case representation retains three explicitly scoped legacy illustrative
microstructure IDs. Those exceptions are visible in `check_identifiers`; they do
not allow arbitrary unresolved registry IDs. Complete registry files are checked
by `scripts/validate.py`, including their envelopes. The harmonization check
additionally checks families, groups, relations, versions and coverage counts.

## Boundaries still requiring work

- Free-text context, decomposition rationales and explicit unknowns need
  substantive review. Supplying an unknown is not proof that a stronger claim
  has been adequately qualified.
- The canonical result contract still needs the 0.6 applicability/profile work
  before shared evaluation scope can be adopted. Generic schema errors retain
  the namespaced `EAI-D034` code.
- A case's protection-basis representation is checked, but applicability of law,
  scientific support and professional judgements are not established by that check.
- The proposal-level CP-06 declaration does not demonstrate the declared capability.
- The remaining human/hybrid expectations in the worked cases are not all
  automatic decisions. Some older uncertainty expectations omit `EAI-D020`;
  the implementation consistently emits it for explicit unknown markers.
- Independent implementation comparison and empirical validation of the registry
  distinctions remain open. Internal fixtures and the intent-exchange experiment
  do not satisfy the 0.6 independent implementation gate.

See [migration guidance](../../docs/migration-0.5-to-0.5.1.md) for contract changes
and preservation of the released 0.5 snapshot.

## 0.6 coverage

The reference result reports canonical `evaluation_scope` at the top level and mirrors it in its existing extension for migration. Validation of a declaration does not demonstrate declared implementation capability. `conformant` never means educational approval or full human-review completion. Historical contracts remain version-specific.
