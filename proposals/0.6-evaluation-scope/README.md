# Proposal: evaluation scope in conformance results

Status: **open proposal for maintainer decision.** Non-canonical. Nothing in this directory changes the 0.5 candidate public interface.

Target: 0.6.x (executable conformance and reference implementation).

## Problem

A conformance result has two dimensions: `conformance` and `information_state` (`docs/conformance.md`). Neither says **which rules were actually decided**.

The validator core contract requires a validator to evaluate `machine` rules, evaluate only the deterministic part of `hybrid` rules, and leave `human_review` judgements to supplied review input (`docs/validator-core-contract.md`, steps 5 to 7). A validator that follows the contract correctly therefore returns `conformant` for a case whose only problems lie in hybrid or human-review rules.

The candidate reference validator shows this on the canonical example cases. For five of the eleven cases in `tests/conformance/*-cases.yaml`, the expected result is `non_conformant` because of hybrid diagnostics (`EAI-D007`, `EAI-D008`, `EAI-D010`, `EAI-D024`). The validator returns `conformant`, which is correct for its scope, but the result object cannot say so:

| Case | Expected | Machine-only result |
|---|---|---|
| `edi-2.0/small-closure-ai-takeover` | non_conformant (D007, D008, D010) | conformant |
| `pedagogical/ai-mediated-judgement-invalid` | non_conformant (D007, D009, D010) | conformant |
| `protection/science-as-law-invalid` | non_conformant (D024) | conformant |
| `protection/ai-product-mastery-invalid` | non_conformant (D007, D008, D010) | conformant |
| `self-regulation/ai-routes-learner-invalid` | non_conformant (D007, D010) | conformant |

These runs use CP-07 for each example, as the candidate’s example regression does. They demonstrate the gap in the machine-only result, not that every example’s substantive check belongs to CP-07.

A consumer that reads only `conformance` can mistake a machine-only `conformant` for a full verdict. That contradicts the boundary the standard draws: a validator "MUST NOT manufacture the substantive judgement" (`standard/rule-executability.yaml`), but the result format currently gives no way to report that a judgement was left open.

A second, smaller gap: there is no canonical diagnostic for a schema failure that belongs to no specific rule (for example an unknown `claim_type` value). Implementations must invent a local code.

## Use cases

- **Learning platform importing cases.** It must know whether `conformant` means "fully checked" or "structurally sound, review pending" before showing a case to teachers as validated.
- **Two independent validators (0.6 exit condition).** Their results can only be compared if both state which rules they decided. Otherwise one validator that decides fewer rules looks more lenient rather than narrower.
- **Teacher/professional review workflow.** A reviewer needs the list of rules that still need human review, instead of re-reading the whole case.
- **Learner cases.** Rules about learner evidence and handback (`EAI-R007`, `EAI-R010`) are hybrid. A learner record marked `conformant` without review must not be read as "the learner's evidence was checked".

## Proposed change

### 1. Explicit `evaluation_scope` on new results

Use the [draft coverage schema](evaluation-scope.schema.json). Each rule identifier has exactly one outcome. The map prevents separate decided and undecided lists from giving the same rule both outcomes. Parsers must reject duplicate keys in the raw JSON before validation.

- `partial`: some review remains open, or full profile coverage cannot be established.
- `full`: every applicable requirement of the selected profile has been evaluated. This is a coverage statement, not a passing verdict.
- `stopped`: automatic evaluation stopped at the reported stage. No rule is reported as decided.

Proposed interpretation:

- New 0.6 producers MUST state coverage. A consumer reading an older result with no recognised coverage must treat coverage as unknown and must not show full-profile approval.
- An implementation MUST NOT mark a hybrid rule decided when it has checked only the deterministic part.
- A producer MUST NOT report full coverage from a list of decided rules alone. It must establish coverage against the selected profile, including applicable inherited and non-rule requirements. The draft schema detects contradictions in the declared shape; it cannot establish applicability or completeness. Until that mapping is established, the machine-only candidate reports partial coverage.
- `evaluation_scope` does not replace `conformance` or `information_state`. In particular, `information_state: complete` does not mean review is complete.

### 2. Canonical diagnostic for a generic schema failure

Add to `standard/diagnostics.yaml`:

```yaml
- code: EAI-D034
  severity: error
  effect: non_conformance
  label: schema_invalid
  message: The artifact does not validate against its canonical schema, and no more specific canonical diagnostic applies.
  related_rule: null
```

`related_rule: null` follows the existing pattern of `EAI-D015` and `EAI-D019`. Validators SHOULD prefer a rule-specific diagnostic when one applies.

## Example before and after

Before (0.5, machine-only validation of `protection/science-as-law-invalid`):

```json
{
  "profile": "CP-07",
  "standard_version": "0.5.0-candidate",
  "conformance": "conformant",
  "information_state": "complete",
  "diagnostics": []
}
```

After:

```json
{
  "profile": "CP-07",
  "standard_version": "0.6.0-candidate",
  "conformance": "conformant",
  "information_state": "complete",
  "diagnostics": [],
  "evaluation_scope": {
    "coverage": "partial",
    "rules": {
      "EAI-R020": "decided",
      "EAI-R027": "decided",
      "EAI-R028": "decided",
      "EAI-R029": "decided",
      "EAI-R034": "decided",
      "EAI-R030": "hybrid_judgement_not_supplied",
      "EAI-R031": "hybrid_judgement_not_supplied"
    }
  }
}
```

The rule map is shortened for the example. It shows why the result cannot be read as approval of the case's legal-source judgement (`EAI-R030`, diagnostic `EAI-D024`).


## Compatibility

- **Producers:** 0.5 results stay valid against their original versioned schema. A 0.6 producer emits coverage; it must not relabel an older result without reviewing its actual coverage.
- **Consumers:** a consumer that validates results against the 0.5 schema rejects a result containing `evaluation_scope`, because the result schema sets `additionalProperties: false`. This requires a schema update and version negotiation; old consumers must keep validating 0.5 results against the pinned 0.5 schema. Maintainers must decide the release and migration treatment under `GOVERNANCE.md`.
- **Validators:** the candidate reference validator already reports the same information in an extension (`implementations/reference-validator/`). The reference implementation exposes automatic-check completion separately from full-profile review in its 0.5 extension; an adopted 0.6 contract would replace the implementation-specific coverage exchange.
- **Adapters, registries, case schema:** unaffected.

## Alternatives considered

1. **A third conformance value** (`not_determined` or `conditionally_conformant`). Rejected: it merges coverage into the conformance verdict and breaks every consumer that switches on two values.
2. **One `uncertainty` diagnostic per undecided rule.** Rejected: it would make every machine-only result `contains_unknowns`, conflating missing review with missing case information, which `information_state` is defined to keep apart.
3. **A boolean `fully_evaluated`.** Simpler, but a reviewer then still has to work out which rules are open. Rejected in favour of listing them.
4. **Keep it in implementation extensions.** Works for one implementation, but two independent validators would not report coverage the same way, which defeats the 0.6 exit condition.

## Open points for the decision

- How should the standard express applicability and profile requirements that do not map one-to-one onto rule IDs? No canonical mapping exists yet. A `full` result must not be inferred before that question is settled.
- Is `EAI-D034` the right identifier, or should generic schema failure be expressed without a code?

## Related findings from the reference validator

Recorded in `implementations/reference-validator/README.md` and not part of this proposal: whether registry identifiers must resolve under `EAI-R020`, missing rules for dangling internal references, inconsistent use of `EAI-D020` in four example expectations, and whether `conditional` protection needs a basis under CP-07.
