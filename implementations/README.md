# Implementations

This directory is reserved for implementation guidance and references. Implementations are not normative and must not redefine the EAI Standard.

Possible implementations include:

- validators;
- APIs;
- AI systems;
- documentation websites;
- dashboards;
- spreadsheet exports;
- learning-platform integrations;
- research tooling.

## Requirements

An implementation should declare:

- supported EAI Standard version;
- supported conformance profile or profiles;
- supported canonical artifacts;
- unsupported optional semantics;
- extension namespaces it understands;
- behaviour for retained unknown information.

An implementation may choose its own user interface and internal technology. Interoperability depends on preservation of canonical meaning, not presentation.

## Rendering

Presentation is intentionally outside the normative standard. A renderer may simplify or hide fields for a user interface, but stored or exchanged canonical data should not be silently altered or discarded.

## Validation

Validators should return structured conformance results using `schemas/conformance-result.schema.json` and the diagnostic codes in `standard/diagnostics.yaml`.

Available implementations:

- [`reference-validator/`](reference-validator/README.md): automatic reference checks and canonical result coverage.
- [`independent-node/`](independent-node/README.md): separately authored deterministic checks for CP-01–04, CP-07 and CP-08.
- [`rest-api/`](rest-api/README.md): source-bound REST transport for the reference validator; not an independent implementation.
- [`authoring-assistant/`](authoring-assistant/assistant-prompt.md): draft system prompt for an assistant that helps a teacher write an EAI Light (CP-01) case; it diagnoses and structures, it does not fill in educational judgements.

See the [0.6 interoperability report](../docs/independent-conformance-0.6.md) for what was compared and what remains outside the evidence.
