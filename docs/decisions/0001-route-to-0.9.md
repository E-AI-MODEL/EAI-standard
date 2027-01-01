# ADR-0001: Complete and align the standard before pilots

- Status: accepted
- Date: 2027-01-01

## Context

After 0.6.0 the roadmap moved directly to pilots (0.7), architecture
positioning (0.8) and open maintenance (0.9). A measurement of the repository
([`scripts/route_status.py`](../../scripts/route_status.py)) and a comparison
with the current EAI book, *De ruimte om te leren* (Hans Visser, v37), showed
work that should be finished before outside parties test the standard:

- 24 of 38 rules and 21 of 34 diagnostic codes are targeted by no test case;
- 41 of 137 skills have no microstructure decomposition and 59 are partial;
- 15 of 30 EAI-specific dictionary terms are not linked to any canonical artifact;
- the positive decision criteria cover 10 of 26 AI actions;
- three ideas from the book have no canonical place: a configured boundary with
  a test set (Education in the Loop as design), support that gives access
  versus support that performs the learning action, and work that returns
  unintentionally instead of through planned handback.

The book treats the earlier E_AI and GAMMA scores and formulas as design
history, not as validated measurement. The standard's prohibition of an
aggregate conformance score is therefore consistent with the current EAI
position, and the book, not the GAMMA model, is the reference for alignment.

A pilot run on an incomplete or internally inconsistent standard produces
feedback about gaps that are already known.

## Decision

1. **0.6.x: complete what exists, without new semantics.** Every rule and
   diagnostic code has a test case or a recorded reason why automatic testing
   is not possible; the dictionary links every EAI-specific term; registry
   depth is raised, starting with learner and AI-interaction skills.
2. **0.7: align with the book and make the known gaps canonical.** A compact
   alignment map with the book as reference; the three missing ideas become
   canonical with migration guidance; EAI Light becomes part of the
   conformance profiles; positive decision criteria cover all AI actions.
3. **0.8: applicability, pilots and architecture.** One dominant use case
   (the department agreement, book chapter 6), pilots with a test day,
   maturity labels per artifact, and ROSA positioning. This merges the former
   0.7 and 0.8.
4. **0.9: open maintenance,** unchanged.

Progress is tracked in one checklist, [`docs/route-to-0.9.md`](../route-to-0.9.md).
An item is ticked only in the pull request that completes it, with the
measurement or evidence in that pull request.

## Consequences

- The roadmap headings for 0.7 and 0.8 change; 0.9, 0.10 and 1.0 keep their
  content.
- Pilots start later, but test a standard whose known gaps are closed.
- Measurable items can be checked by anyone with one command.
- Items that depend on other people (pilots, reviewers, maintainers) stay in
  0.8 and 0.9 and are not presented as repository work.

## Alternatives considered

- **Keep the order and start pilots now.** Faster outside contact, but pilots
  would first rediscover the measured gaps.
- **Align with the GAMMA model.** Rejected: the book marks its scores and
  formulas as design history.
- **Track progress only in the roadmap.** Rejected: the roadmap describes
  intent; it has no done criteria and cannot be ticked off item by item.
