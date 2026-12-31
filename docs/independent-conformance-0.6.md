# EAI Standard 0.6.0 — implementation comparison

This engineering trial compares two separately written implementations of the same versioned standard. The Python reference validator and the [Node implementation](../implementations/independent-node/) do not share validation code. The Node implementation was developed from the public specification, schemas and published fixture descriptions without opening or importing the reference validator's source. Its comparison tool invokes the documented reference CLI as a separate process.

## Tested boundary

| Coverage | Result |
| --- | --- |
| Canonical machine-rule fixtures | 17 of 17 independent results match the fixture expectations. |
| Shared comparative inputs | 28 fixture and worked-case inputs, plus four exchange evaluations covering three boundary scenarios. |
| Compared results | Both implementations preserve the input, emit compatible automatic conformance/information states and rule/requirement scopes, and emit compatible canonical diagnostic effects. |
| Exchange | JSON and independently exported YAML were ingested by both tools; all six explicit trial assertions passed, including roundtrip stability. |
| Profiles | Deterministic portions of CP-01, CP-02, CP-03, CP-04, CP-07 and CP-08 only. |
| Explicit exclusions | CP-05 registry-item and CP-06 implementation declaration are not implemented independently. The reference/REST routes can transport their supported automatic checks but do not constitute a second implementation for those profiles. |

An optional informational `EAI-D015` for retained unmapped elements under CP-04 is emitted by the Node tool, not by the reference validator. This difference is permitted by the stated conformance suite; it is retained in the comparison. Actual diagnostic severity and effects are checked against the pinned registry and both result schemas. Paths are recorded because representations and precision may differ; matching codes alone do not establish location parity. No subjective or human-review judgement is treated as an automatic decision.

## Evidence and reproduction

The historical [0.5.1 comparison](../implementations/independent-node/BASELINE-0.5.1.md) recorded material implementation differences. Those conflicts were addressed through the explicit 0.6 versioned local-ID policy and material-unknown boundary rather than weakening fixture expectations. The 0.6 development comparison ran as [GitHub Actions 53030627854](https://github.com/E-AI-MODEL/EAI-standard/actions/runs/53030627854), checkout `6fef375fe6c11e3ff1dbe4f7f6985d091fdd3823`; the recorded [receipt artifact](https://github.com/E-AI-MODEL/EAI-standard/actions/runs/53030627854/artifacts/18357251728) has ZIP SHA-256 `7e1bf88f6d1a91b73d742c788ca2a98ae5788a488a5bfe421ac1303eea322ab4`. The artifact contains both outcomes, actual input hashes, test and exchange results and the dependency lock. It is an intermediate receipt; final release CI repeats the comparison on the integrated revision and checks diagnostic metadata with negative mutations.

From the pinned 0.6.0 source:

```sh
python -m pip install -r scripts/requirements.txt
cd implementations/independent-node
npm ci --ignore-scripts --no-audit --no-fund
npm run test:diagnostic-contract
npm test > machine-result.json
npm run compare > comparison-result.json
node summarize.mjs comparison-result.json
```

The comparison exits non-zero for a material difference or failed trial assertion. The publication workflow requires these checks in addition to the repository, portal and REST tests, before any tag is created. The generated full receipts are available as CI artifacts; the commands and fixtures remain in the release source.

## REST API

The [REST API](../implementations/rest-api/README.md) is a source-bound access layer for the reference validator. It returns the complete, version-matched canonical result. Its structural JSON Schema route and profile evaluation route answer different questions. HTTP success is not a conformance judgement, and automatic conformance is not full human review. The API can be run locally; the repository and schema portal do not imply that a public API endpoint is hosted.

## What the comparison does not establish

The trial is an internal engineering comparison, not independent institutional adoption, empirical evidence of education effectiveness, a legal decision, certification, or a full CP-06 conformance claim. Actual human-substantive review remains separate. These checks do not claim that every possible input or every profile has been independently tested. Further implementations and practical pilots remain part of the roadmap towards 1.0.
