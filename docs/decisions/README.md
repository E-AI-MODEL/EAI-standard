# Decision records

Architecture decision records (ADRs) document material choices about the
standard's direction, structure or process: what was decided, why, and what it
changes. They do not carry normative semantics; canonical meaning stays in the
artifacts listed in [`standard/public-interface.yaml`](../../standard/public-interface.yaml).

A record is never rewritten after acceptance. A later decision that changes it
gets a new number and names the record it supersedes.

| ADR | Title | Status |
|---|---|---|
| [0001](0001-route-to-0.9.md) | Complete and align the standard before pilots | accepted |

## Template

```markdown
# ADR-NNNN: <title>

- Status: proposed | accepted | superseded by ADR-NNNN
- Date: YYYY-MM-DD

## Context
## Decision
## Consequences
## Alternatives considered
```
