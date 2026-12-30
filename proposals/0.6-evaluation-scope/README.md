# Proposal: evaluation scope in conformance results

Status: **proposal for 0.6; not yet canonical.** Non-canonical. Nothing in this directory changes the 0.5 candidate public interface. An external review recommended adoption with three conditions; see [review summary](review-2026-11-27.md) and the [27 November decisions](#decisions-27-november-2026). The [applicability and profile section](#applicability-and-profile-scope) refines those decisions before canonisation.

Target: 0.6.x (executable conformance and reference implementation).

## Problem

A conformance result has two dimensions: `conformance` and `information_state` (`docs/conformance.md`). Neither says **which rules were actually decided**.

The validator core contract requires a validator to evaluate `machine` rules, evaluate only the deterministic part of `hybrid` rules, and leave `human_review` judgements to supplied review input (`docs/validator-core-contract.md`, steps 5 to 7). A validator that follows the contract correctly therefore returns `conformant` for a case whose only problems lie in hybrid or human-review rules.

The candidate reference validator shows this on the canonical example cases. For example, the cases below expect `non_conformant` because of hybrid diagnostics. The reference validator reports a pass for its automatic checks; its 0.5 implementation extension explains the limit, but the canonical result has no coverage field:

| Case | Expected | Machine-only result |
|---|---|---|
| `edi-2.0/small-closure-ai-takeover` | non_conformant (D007, D008, D010) | conformant |
| `pedagogical/ai-mediated-judgement-invalid` | non_conformant (D007, D009, D010) | conformant |
| `protection/science-as-law-invalid` | non_conformant (D024) | conformant |
| `protection/ai-product-mastery-invalid` | non_conformant (D007, D008, D010) | conformant |

A consumer that reads only `conformance` can mistake a machine-only `conformant` for a full verdict. That contradicts the boundary the standard draws: a validator "MUST NOT manufacture the substantive judgement" (`standard/rule-executability.yaml`), but the result format currently gives no way to report that a judgement was left open.

A second, smaller gap: there is no canonical diagnostic for a schema failure that belongs to no specific rule (for example an unknown `claim_type` value). Implementations must invent a local code.

## Use cases

- **Learning platform importing cases.** It must know whether `conformant` means "fully checked" or "structurally sound, review pending" before showing a case to teachers as validated.
- **Two independent validators (0.6 exit condition).** Their results can only be compared if both state which rules they decided. Otherwise one validator that decides fewer rules looks more lenient rather than narrower.
- **Teacher/professional review workflow.** A reviewer needs the list of rules that still need human review, instead of re-reading the whole case.
- **Learner cases.** Rules about learner evidence and handback (`EAI-R007`, `EAI-R010`) are hybrid. A learner record marked `conformant` without review must not be read as "the learner's evidence was checked".

## Proposed change

### 1. Report `evaluation_scope` on the conformance result

Add an optional object to `schemas/conformance-result.schema.json`:

```json
"evaluation_scope": {
  "type": "object",
  "required": ["completed", "rules_decided", "rules_not_decided"],
  "properties": {
    "completed": {"type": "boolean"},
    "stopped_at": {"enum": ["standard_version", "schema_validation", null]},
    "rules_decided": {
      "type": "array", "uniqueItems": true,
      "items": {"type": "string", "pattern": "^EAI-R[0-9]{3}$"}
    },
    "rules_not_decided": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["rule", "reason"],
        "properties": {
          "rule": {"type": "string", "pattern": "^EAI-R[0-9]{3}$"},
          "reason": {"enum": ["hybrid_judgement_not_supplied", "human_review_not_supplied",
                              "evaluation_stopped", "not_supported", "not_applicable",
                              "not_required_by_profile", "applicability_undetermined"]}
        },
        "additionalProperties": false
      }
    },
    "requirements_decided": {
      "type": "array", "uniqueItems": true,
      "items": {"type": "string", "pattern": "^CP-[0-9]{2}:[a-z0-9_]+$"}
    },
    "requirements_not_decided": {
      "type": "array",
      "items": {
        "type": "object",
        "required": ["requirement", "reason"],
        "properties": {
          "requirement": {"type": "string", "pattern": "^CP-[0-9]{2}:[a-z0-9_]+$"},
          "reason": {"enum": ["evaluation_stopped", "not_supported", "not_applicable",
                              "not_required_by_profile", "applicability_undetermined"]}
        },
        "additionalProperties": false
      }
    }
  },
  "additionalProperties": false
}
```

`requirements_decided` and `requirements_not_decided` cover only profile requirements that check no rule (for example CP-06 `structured_diagnostics`). Every other profile requirement is reported through the rule it checks.

Proposed normative text for `standard/conformance-profiles.yaml` (`result_model`):

- Every CP-06 result MUST include `evaluation_scope`. A `conformant` result for any other profile MUST include it when a requirement of that profile remains undecided or its applicability cannot be established. If it is not known whether an undecided rule is required, the result MUST include the field. A consumer MUST NOT treat such a pass as full-profile approval.
- `completed` describes whether the validation run reached the end of its checks without stopping early. It does not mean all rules were decided. A completed run can still leave professional judgements open.
- When `evaluation_scope` is present, `rules_decided` and the rules in `rules_not_decided` MUST together list every rule in `standard/rule-executability.yaml` for the declared standard version, each exactly once.
- When `evaluation_scope` is present, `requirements_decided` and the requirements in `requirements_not_decided` MUST together list every profile requirement that checks no rule, each exactly once.
- A validator MUST NOT list a rule under `rules_decided` when it evaluated only the deterministic part of a hybrid rule.
- Classify each rule using the [scope rules below](#applicability-and-profile-scope). A rule, or a separately scoped requirement within it, cannot be called decided simply because the validator supports it or performed a structural check.
- `evaluation_scope` does not change `conformance` or `information_state`. It states their coverage.

Proposed addition to CP-06 (`full_interoperability`) in `standard/conformance-profiles.yaml`:

```yaml
requires:
  - evaluation_scope_reported
```

The schema can enforce presence for CP-06. For other positive results, coverage also needs a conformance check against the versioned rule and profile definitions; an absent field alone cannot show whether a requirement was left open.

### 2. Canonical diagnostic for a generic schema failure

Add to `standard/diagnostics.yaml`:

```yaml
- code: EAI-D034
  severity: error
  effect: non_conformance
  label: schema_invalid
  message: The artifact does not validate against its canonical schema, and no more specific canonical diagnostic applies.
```

Like `EAI-D015` and `EAI-D019`, the entry omits `related_rule`; the diagnostic schema also allows an explicit `null`. Validators SHOULD prefer a rule-specific diagnostic when one applies.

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
    "completed": true,
    "stopped_at": null,
    "rules_decided": ["EAI-R020", "EAI-R027", "EAI-R028", "EAI-R029", "EAI-R034"],
    "rules_not_decided": [
      {"rule": "EAI-R030", "reason": "hybrid_judgement_not_supplied"},
      {"rule": "EAI-R031", "reason": "hybrid_judgement_not_supplied"}
    ]
  }
}
```

This example shows only part of the list. A complete report accounts for every rule of the declared version exactly once. The reader now sees that source-authority overstatement (`EAI-R030`, diagnostic `EAI-D024`) was not decided, which is exactly the problem in this case.

## Compatibility

- **Producers:** the field is conditionally required in 0.6. The published 0.5 contract stays unchanged.
- **Consumers:** a consumer that validates results against the 0.5 schema rejects a result containing `evaluation_scope`, because the result schema sets `additionalProperties: false`. This is a minor-version addition in the sense of `GOVERNANCE.md` (optional field), but consumers must update their schema copy. The 0.5 result schema also fixes `standard_version` to `0.5.0-candidate`, so a strict consumer must update for any 0.6 result, with or without this field. Version-pinned schema publication already supports this.
- **Coverage:** producers must report scope for CP-06 and for positive results that leave a relevant requirement open, including unresolved applicability.
- **Validators:** the candidate reference validator already reports the same information in an extension (`implementations/reference-validator/`). It would move from the extension to the canonical field.
- **Adapters, registries, case schema:** unaffected.

## Migration and communication

On canonisation, the 0.6 release should:

1. State in the CHANGELOG entry and the GitHub release notes that consumers validating results against the 0.5 result schema must switch to the 0.6 schema (published under `releases/0.6.0-candidate/`).
2. Add `docs/migration-0.5-to-0.6.md` with the field, the coverage rule, the CP-06 requirement, `EAI-D034`, and a before-and-after result.
3. Add non-normative implementer guidance to `docs/conformance.md`: when the field is required (every CP-06 result and any positive result with applicable or potentially applicable requirements left open), how to fill `reason`, and that the field reports coverage, not quality.
4. Move the candidate reference validator from its extension to the canonical field, and use `EAI-D034` instead of its local `refval:schema_invalid`.

## Alternatives considered

1. **A third conformance value** (`not_determined` or `conditionally_conformant`). Rejected: it merges coverage into the conformance verdict and breaks every consumer that switches on two values.
2. **One `uncertainty` diagnostic per undecided rule.** Rejected: it would make every machine-only result `contains_unknowns`, conflating missing review with missing case information, which `information_state` is defined to keep apart.
3. **A boolean `fully_evaluated`.** Simpler, but a reviewer then still has to work out which rules are open. Rejected in favour of listing them.
4. **Keep it in implementation extensions.** Works for one implementation, but two independent validators would not report coverage the same way, which defeats the 0.6 exit condition.

## Decisions (27 November 2026)

The table records the original decisions after external review. The proposed refinement below retains the exhaustive rule list and extends when reporting is required.

| Open point | Decision | Reason |
|---|---|---|
| Limit the lists to rules relevant to the profile? | No. The two lists together cover **all** canonical rules. | No rule-to-profile mapping exists; an ad hoc one would be a second truth next to the profile definitions. A full list is simple and comparable across validators. A mapping can be proposed separately later. |
| May a profile require `evaluation_scope`? | Yes, **CP-06 only**. SHOULD for all other profiles. | An implementation that claims full interoperability must report its coverage; an optional field nobody fills would not solve the problem. |
| Code for a generic schema failure? | **`EAI-D034`** (`schema_invalid`), `related_rule` omitted. | Results stay comparable; implementations no longer need local codes. |

## Applicability and profile scope

An implementation should first determine whether a rule applies to the artifact, then whether the selected profile requires it, then report what was actually checked. Do not let each validator invent its own mapping.

| Situation | Report | Example |
|---|---|---|
| The rule is outside the artifact type. | `not_applicable` | `EAI-R027` concerns the anchors of a case, not a standalone CP-04 adapter. |
| The rule or a separately scoped part applies to the artifact but the chosen profile does not require that check, and the check was not done. | `not_required_by_profile` | Under CP-01 the validator does not have to decide CP-07's rationale-or-basis condition for a delegable protection dimension. This does not imply that every part of `EAI-R029` was skipped. |
| The selected profile requires a judgement, but review input is missing. | `hybrid_judgement_not_supplied` or `human_review_not_supplied` | Under CP-03 a structural pass does not decide whether the evidence shows independent mastery. |
| Available information is insufficient to determine applicability. | `applicability_undetermined` | Do not call a rule irrelevant simply because the facts needed to decide applicability are missing. |

A rule that no profile requirement checks is **profile-independent**: it applies wherever its artifact type and condition apply, under every profile, and is reported by its executability class (`rules_decided`, `hybrid_judgement_not_supplied` or `human_review_not_supplied`). It is never `not_required_by_profile`. This keeps CP-06 meaningful: a rule that no profile names cannot fall outside every profile.

For a rule with several checks, `rules_decided` means all checks required for that rule by the selected profile have been decided. A check outside the selected profile does not prevent that. If an in-profile check remains open, report the rule under `rules_not_decided`; a structural check alone cannot close a hybrid rule. Use `not_required_by_profile` for the whole-rule entry only if no check of that rule is required by the selected profile and the rule was not decided. A rule blocked by early termination or missing implementation support is not thereby irrelevant.

**Before canonisation:** the versioned rule and profile definitions must establish artifact applicability and any profile-specific checks. Prefer annotating the authoritative definitions over maintaining a separate, manually synchronised matrix. The 0.6 result contract must test exact-once rule coverage and reject mutually inconsistent status combinations. The present document does not supply or freeze a complete applicability mapping.

## Draft applicability annotation

[`applicability-draft.yaml`](applicability-draft.yaml) annotates all 38 rules with the artifact types they apply to, an optional condition, and the profile requirements that check them. It is a test of the approach above, not a mapping to freeze: nothing in it is canonical. [`check_applicability_draft.py`](check_applicability_draft.py) fails when a rule is missing or duplicated, or when an artifact type or profile requirement does not exist, and runs in CI.

The first version of the draft showed three gaps. The draft now records a proposed resolution for each; the checker fails if one of them stops holding:

1. **14 rules were checked by no profile requirement** (`EAI-R006`, `R009`, `R011`, `R013`, `R015`, `R016`, `R017`, `R018`, `R019`, `R023`, `R024`, `R025`, `R026`, `R038`). Resolution: they are profile-independent, as defined [above](#applicability-and-profile-scope). Without this, they would be `not_required_by_profile` under every profile, including CP-06.
2. **6 profile requirements checked no rule** (CP-05 `human_readable_label` and `definition_or_description`; CP-06 `structured_diagnostics`, `declared_standard_version`, `declared_unsupported_optional_semantics` and `protection_assessment_schema_support`). Resolution: `evaluation_scope` reports them in `requirements_decided` / `requirements_not_decided`. The draft lists them under `profile_requirements_without_rule`, and the checker fails if any profile requirement is covered neither by a rule nor by that list.
3. **Two artifact types had no contract.** Resolution for `implementation`: use the candidate implementation declaration from [`intent-exchange`](../intent-exchange/implementation-declaration.schema.json), which has a field for each CP-06 requirement above; the checker verifies those fields exist. `EAI-R016`, `R023` and `R026` then apply to an implementation declaration but still need review input, because the declaration has no field for their substance. For `context_overlay`, the [context-overlay proposal](../context-overlay/README.md) adds a candidate contract; the existing EU overlay fits it without content changes. `EAI-R015` then applies to an overlay and stays hybrid.

Result: all 38 rules annotate clearly. The remaining decisions are the open points of the two candidate contracts, not applicability.

The draft treats a protection assessment embedded in a case as a `protection_assessment`: `EAI-R029` to `R031` apply to the case through the embedded assessment, and are `not_applicable` for a case without one.

## Independent exchange trial

Use the same pinned candidate and exchange the original input plus the result between the reference implementation and a separately built tool. No real student work, account or personal data is needed.

1. **Artifact boundary:** use the repository's EDI 2.0 adapter under CP-04. Record why structural and schema validation of the adapter cannot count as a decision under the case-only anchor rule `EAI-R027`.
2. **Profile boundary:** use a synthetic case with a delegable protection dimension, once in CP-01 and once in CP-07. With the rationale and basis omitted, the CP-07-specific check must block where it applies. CP-01 must not claim to have performed it. Compare that specific check, not a blanket classification of `EAI-R029`.
3. **Review boundary:** run `examples/protection/ai-product-mastery-invalid.yaml` under CP-03. Record the automated pass and leave independent mastery and handback open. Transfer the result to the second tool and confirm it does not display full-profile approval.

For the third case, the two tools must preserve the goal, actor, process position, core action, AI contribution, evidence type and any required re-demonstration. Compare meaning after import and export, not byte order. Record the tool/version, input hash, profile, decision coverage and each difference. Successful internal tests are not evidence of an independent trial.

For a Dutch sector-intake example, [ROSA's Uitvoering domain](https://rosa.wikixl.nl/index.php/Id-21a8d2bcf7c846b88c4144babcaf87d7) gives two possible placements: **Gebruiken leermiddel** for the supported task and **Monitoren voortgang leerproces** when a teacher interprets the resulting evidence. These are working positions, not a ROSA review.

## Related findings from the reference validator

Recorded in `implementations/reference-validator/README.md` and not part of this proposal: whether registry identifiers must resolve under `EAI-R020`, missing rules for dangling internal references, inconsistent use of `EAI-D020` in four example expectations, and whether `conditional` protection needs a basis under CP-07.
