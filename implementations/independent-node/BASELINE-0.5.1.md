# Frozen 0.5.1-candidate independent comparison

This is an actual baseline comparison executed before the 0.6 contract was canonised. It does **not** establish the 0.6 exit gate.

- Standard baseline main: `426858b008ab03f8c51ef0199e2052f2ea15a9dc`
- Independent implementation head: `6e474af48f9cd53d386fa274c875cbb867ea2239`
- PR synthetic merge checkout (reported by the runner): `d620162d31a4745e72e27d5f402b8263d4e7ef93`
- [CI run 53029602586](https://github.com/E-AI-MODEL/EAI-standard/actions/runs/53029602586), job `164202517692`, completed successfully on 31 December 2026.
- Artifact ID `18355553180` ([GitHub Actions receipt](https://github.com/E-AI-MODEL/EAI-standard/actions/runs/53029602586/artifacts/18355553180)); reported ZIP digest `sha256:15195d20d22151b2d55d4ee34bfc8e2875664b4fd749bac5718d4df9dbef99f4`, 29,206 bytes. Contains machine-result.json, comparison-result.json, and dependency lock generated in CI; retained by GitHub until 31 March 2027.
- [Log-derived structured summary](BASELINE-0.5.1-summary.json) records the observed console output; the full raw per-case receipts are in the artifact. The ZIP was obtained using the connector, but a separate local byte/hash verification could not run.

## Results

The independently authored Node validator matched all **17/17** published machine fixture expectations exactly (schema result, conformance, information state and diagnostic set). The comparison ran **28** materialized machine/worked-case inputs and **4** exchange calls for the three proposed scenarios. Input and output serialization roundtrips completed without loss of JSON-compatible data. The old reference CLI did not expose a direct schema-valid flag in its receipt.

Agreement was **false** on the 0.5.1 contract: the reference scope was non-canonical and differed from the draft applicability model used by the independent implementation. Two reserved-but-unregistered example microstructure IDs produced a material identifier disagreement. Optional control capability fields explicitly set to null in the worked valid self-regulation case were treated differently (unknown versus complete). The EDI adapter emitted a permitted informational EAI-D015 only on the independent side. The three boundary scenarios tested as follows:

| Trial assertion | Observed |
|---|---|
| Adapter R027 not decided and outside applicability | false |
| CP-01 does not close R029 | false |
| CP-07 blocks missing delegable basis/rationale | true |
| Review-boundary result never promoted to approval | true |
| Review-boundary automatic pass | false |

The result motivated explicit local case microstructure identifiers, canonical rule/profile scope, bounded null semantics, and a comparison that retains but distinguishes the documented optional EAI-D015 information notice. It does not justify removing or rewriting fixtures to force agreement, or treating the same implementation's own green tests as proof of interoperability. The final 0.6 run must use the final, pinned contract and report actual compatible outcomes, including these scenarios.
