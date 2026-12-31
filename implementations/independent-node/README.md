# Independent Node conformance implementation

This project implements the public EAI Standard contract separately in JavaScript (Node 22, Ajv Draft 2020-12 and YAML). It is not a wrapper around the reference implementation and never imports it. It is not a normative source, an educational evaluator, an implementation of CP-06, or evidence of independent institutional adoption.

The implementation reads the version from the canonical public interface, uses all declared schemas locally (no schema requests), loads identifier vocabularies and supporting registries from that standard checkout, and rejects input whose declared version is incompatible. The `compare.mjs` tool calls the documented reference CLI as a separate process, not its internal tables or source.

Supported profile scope: CP-01, CP-02, CP-03, CP-04, CP-07 (case-embedded or standalone) and CP-08 for the deterministic parts. CP-05 registry-item exchange and CP-06 implementation declaration are deliberately unsupported. A passing result means only that the automated checks reported no blocking diagnostic. Substantive interpretation, authority/evidence adequacy and human-review rules remain undecided; no result proves whether a learner has learned or a protection basis applies in law. The decision view does not show full-profile approval.

## Run

From this directory, with a pinned checkout of the standard:

```sh
npm install --ignore-scripts --no-audit --no-fund
npm test
node cli.mjs ../../examples/edi-2.0/guided-practice-valid.yaml --profile CP-02 --summary
# For independent comparison only, install the reference CLI's published dependencies:
python3 -m pip install -r ../../scripts/requirements.txt
npm run compare > comparison.json
```

The `--root` option in the CLI selects a different standard checkout. The fixture and comparison tools take an optional checkout path as their first argument. The comparison reports source commit, canonical JSON input hashes, both outcomes, diagnostic sets, rule and requirement decisions, lossless input/result exchange, uncertainty and review status, all differences and explicit trial assertions. A 0.5.1-candidate trial records differences; the final 0.6.0 comparison must fail the gate if the compared scopes/results or trial assertions do not agree.

## Interpretation notes and known 0.5.1 gaps

- Under the identifier policy, an unresolved value in the reserved canonical identifier space is rejected, including a microstructure ID absent from the supporting registry. Existing illustrative example IDs (e.g. MS-EXAMPLE-REASON) may therefore disagree with older implementations that allowed them. Do not waive this as an implementation-specific magic ID. Record the conflict and resolve the artifact/contract explicitly.
- The source 0.5.1 reference does not yet have a canonical coverage field or generic schema diagnostic. We use our own URI diagnostic namespace for generic schema/version failures and carry the draft scope in our extension. The canonical 0.6 fields and D034 are used only when declared by the 0.6 checkout.
- Embedded protection assessments use CP-07-specific requirements only when CP-07 is selected. An ordinary CP-01 case can include a delegable protection dimension without a basis; CP-07 must block that same assessment without a basis or rationale. The CP-01 result must not claim to have evaluated R029's protection-specific requirement.
- A schema-valid artifact may still contain non-conformant references or represented contradictions. We check only the explicit contradiction of scientific evidence as legally binding, not the substantive applicability of a legal source.
- Only explicit structured unknown markers and absent prerequisites affect information state. Missing review on a hybrid rule is separately recorded in the scope.
- JSON-compatible YAML content is exchanged losslessly in meaning, not comments, line order or byte format. Unknown fields in extension data survive import/export. In each explicit trial, both validator CLIs receive the same input in JSON and then in the independent tool's YAML export. Full trial inputs and result envelopes, both input hashes and cross-encoding outcome stability are retained in the receipt. The reference CLI does not offer artifact export; no claim is made that it exported the input.
- No production API or external service is contacted by the CLI.

## Build and evidence

This is a release-development implementation. Do not claim fixture agreement or readiness on the basis of its source alone. The fixture runner executes the published base+mutation cases (including their exact expected code sets), and the independent comparison runs both CLIs and exercises the three trial scenarios in the evaluation-scope proposal, reporting every discrepancy. CI runs both when the files or standard change. Compare generated receipts, not only the workflow status.

The frozen pre-release comparison is retained in [BASELINE-0.5.1.md](BASELINE-0.5.1.md) and its machine-readable summary. The 0.6.0 comparison reruns against the canonical release branch rather than treating those earlier, non-agreeing results as a release receipt.
