# Teaching intent and observed execution: interoperability experiment

**Status:** non-normative proposal, 0.1.0-proposal. This is not a new EAI release,
an implementation certification, or evidence of educational effectiveness.
The published 0.5 case schema and its historical examples are unchanged.

## Problem and design decision

A 0.5 case can describe an allocation and an evidence claim. It cannot
unambiguously transmit a teacher's intended configuration to another system and
then link multiple observed human claims to the original intent. A tool could
confuse available functionality, permitted use, actual use, and evidence that
the learner performed the educationally relevant action.

The proposal separates two versioned JSON documents:

- **Intent:** goals, actor instances, human actions, source-model positions and
  explicit, local AI-operation policies. The local policy is not a normative
  EAI protection status. It neither creates legal authority nor proves that the
  chosen action belongs to the goal. Source labels are retained.
- **Return:** observations bound to the exact intent revision and digest, plus
  separately scoped evidence and claims. A reported departure from the policy
  stays visible; the original goal is not rewritten. A trace does not establish
  learning, mastery or professional judgement.

This builds on the existing EAI concepts of core learning action, microstructure,
human/AI allocation, claim-relative evidence, protection dimensions and concept
positioning. See the 0.5 standard and dictionary, and the argumentation registry.
It also follows the EAI distinction between a planned support intervention, what
a system actually does, and human re-demonstration. This experiment does not
replace those concepts or make tool roles universally good or bad.

Alternatives considered: extend every 0.5 case with configuration fields (simple
but conflates intent with retrospective evidence); export unstructured prompts
(portable syntax, unreliable semantics); separate intent and return (chosen
for this experiment so revision and actor/action references can be tested).
The proposal deliberately does not choose a mandatory phase sequence, a universal
task-density number, a particular teaching model, or a particular AI vendor.

## Executable experiment

Run from the repository root:

```sh
python proposals/intent-exchange/test_exchange.py
```

The example has a learner choosing and justifying a claim, and a teacher
evaluating drafted feedback. The learner may receive a hint after an observed
attempt; AI full performance is prohibited for that action. Draft feedback is
permitted for the teacher's action. An unimplemented simulation operation stays
unsupported rather than silently disappearing. Missing or false condition facts
yield an unresolved decision, **not** unrestricted permission.

Two consumers are coded separately: a compiled dispatch table and a per-request
rule interpreter. Their local command names differ. They exchange the same JSON
intent and return semantic outcomes. Both are deterministic synthetic handlers,
written in this repository by the same author; they are not independent third-party
implementations, real LLM calls, or observed classroom performance. A consumer's
reported fact and outcome are not independently authenticated. A mutation test
injects prohibited execution into a return and confirms that a discrepancy is
reported rather than an invented compliant result. A synthetic trace never
confirms a human learning claim.

Current version supports only one rule per action/AI-operation scope, Boolean
conditions, and one revision-linked return. Its digest uses sorted UTF-8 JSON with
compact separators and no non-finite numbers. It is an experiment, not yet an
interlanguage canonicalization or signature specification. Real deployments need
trusted condition sources, provenance and privacy rules, controlled disclosure,
runtime enforcement, and an external implementation of the protocol. Actual
evidence of handback, retention, transfer and accessibility must be developed
with practitioners rather than guessed from telemetry.

## Status of the wider assignment

| Exchange objective | Evidence here | Still needed |
| --- | --- | --- |
| U1 design to configuration | Scoped local permissions and conditional dispatch | Real configuration adapter, teacher review of intent |
| U2 portable meaning | Two distinct synthetic consumers, identical decision vector | Independently developed consumer, different stack and actual AI behaviour |
| U3 return to teacher | Revision binding, policy discrepancy and multiple action-scoped claims | Real observation provenance, handback and independent human evidence |
| U4 model independence | Local phase labels preserved and renamed without changing policy | Genuine alternative didactic model; accessibility and shared actions |
| U5 comparable research | Stable claim/action and intent references | Independently coded cases, agreement protocol, construct validity |

Stress cases: M01 partially exercised (multiple bounded actor/claim records);
M08 partially exercised (permitted versus unsupported versus observed execution);
M09 partially exercised (missing condition, no route inference);
M11 partially addressed by reference validator source-basis checks;
M12 source labels only, not authentic oral/practical evidence;
M13 synthetic evidence explicitly constrained; M14 historical cases kept and
validated. M02–M07 and M10 require substantive case development. No stress case is
declared fully satisfied by this synthetic test alone.

## Technical review changes in this branch

- CP-04/05 dispatch against supporting contracts rather than the case schema; an
  older adapter version is checked structurally, semantic compatibility left
  unknown. Source element partition integrity is checked without a pedagogical
  judgement. CP-06 has a **proposed** declaration schema; a declaration is not
  independent demonstration. CP-07 requires actual protection dimensions.
- Registry identifiers and references, local evidence and primary positions,
  duplicate identifiers, malformed URIs, and clear contradictory protection or
  control fields are checked. Published local `MS-EXAMPLE-*` IDs are a limited
  compatibility exception tied to three historical case IDs; a future contract
  should distinguish local microstructure instances from registry identifiers.
- Registry and adapter schema validation enters the repository CI. The existing
  AI interaction scope is represented by a single skill family; Archer/Hughes
  source year is a string, not a number.
- Candidate result extensions distinguish supported rules from executed checks
  and bind the receipt to an artifact digest. The receipt checker tests blocking
  diagnostic contradictions and canonical diagnostic meanings. The 0.5 receipt
  schema itself remains unchanged; canonical result contract/version migration
  and robust independent receipt verification are still open.

## Next review gate

Review the model against the complete EAI assignment, including prior EAI Formal
Syntax/learning-action work, established research on claim-relative evidence and
educational assessment, and additional external standards for provenance. Use
M01–M14 and real cross-system exchanges to decide what belongs in a small shared
contract, an optional extension, an example, or nowhere. Do not merge this draft
as a release or interpret the local checks as full profile conformance.
