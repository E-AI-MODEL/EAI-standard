# EAI Light — the CP-01 entry route

**Status: non-normative implementation guidance for EAI Standard 0.6.0.** This document proposes an official, visible entry route into the EAI Standard. It changes no canonical artifact; it only packages what the conformance profiles already allow (CP-01 at broad action level).

## The problem this solves

A full EAI case is powerful but heavy: concept meanings, microstructures, evidence items, control assessments, unknowns. That depth is right for audit and conformance (CP-03 and up) — and wrong as a first encounter. The standard already contains a low-threshold path (CP-01 without mandatory decomposition), but nothing tells a school *that* path exists or where to start.

**EAI Light is not a simplification of the standard. It is CP-01, presented as a complete first level.**

## The promise

A teacher can produce a valid, machine-checkable EAI case in about five minutes, answering six questions:

1. **Situation** — what concretely happened? (context)
2. **Goal** — what should the human be doing here, and why does it matter? (goal)
3. **Where** — at what point in which process or model? (process position)
4. **Core action** — which human action must stay genuinely human here? (core action, broad level)
5. **AI action and human share** — what does AI actually do (one or more AIA codes), and how much of the relevant operation does the human still perform? (`human_execution`; leave `unknown` until this is known)
6. **Claim** — if anyone claims the learner/staff member mastered something: which claim type, and is there evidence for *that* claim? (claim_type; default `none`)

Everything else stays out. The result is schema-valid, runs through the reference validator under CP-01, and can later be grown into a deeper case **without rewriting**: the six fields remain exactly where they are.

## Minimal template

See [`minimal-case-template.yaml`](minimal-case-template.yaml) (annotated) and [`minimal-case-example.yaml`](minimal-case-example.yaml) (worked example, schema-valid, validated against `schemas/case.schema.json`).

## Growth path

| Level | Profile | What is added to the same case |
|---|---|---|
| EAI Light | CP-01 | the six questions above |
| Allocation | CP-02 | microstructure decomposition or a scoped reason for omitting it, separate human execution, canonical AI actions |
| Evidence | CP-03 | explicit claim type, claim-matched evidence items, handback where required |
| Protection and meaning | CP-07, CP-08 | dimension-specific protection assessment; concept meanings and learner-specific action kind |

CP-04 (model adapters) and CP-05 (registry items) are other artifact types, not deeper levels of a case. CP-06 is an implementation claim that requires all profiles.

Rule of thumb: go one level deeper exactly when human and AI execution differ *within* the core action, or when a claim is being made about retention, transfer or independent mastery (EAI-R007/R008 then force evidence matching).

## What EAI Light does not allow

- It does not license conclusions. `claim_type: none` means no performance claim is recorded, not that none could be made.
- It does not permit describing AI output as human performance (EAI-R005 applies at every level).
- It is not certification, compliance or a quality label — consistent with the pre-1.0 status of the standard.
