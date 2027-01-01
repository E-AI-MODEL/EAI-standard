# Route to 0.9

Working checklist for the route decided in [ADR-0001](decisions/0001-route-to-0.9.md).
The [roadmap](../ROADMAP.md) states goals and exit conditions per version; this
file tracks the concrete work.

**How to use it.** Tick an item only in the pull request that completes it,
and link that pull request behind the item. For measured items, run
`python scripts/route_status.py` and quote the figures in the pull request.
Add new items at the end of the right section; do not delete ticked items.

Baseline, measured on 2027-01-01 at 0.6.0:

| Indicator | Open |
|---|---|
| Rules without a test case | 24 of 38 |
| Diagnostic codes without a test case | 21 of 34 |
| Skills without microstructures | 41 of 137 (partial 59, deep 37) |
| EAI-specific terms without a standard link | 15 of 30 |
| AI actions without a positive criterion | 16 of 26 |

## 0.6.x: complete what exists

No new semantics. Each item is done when its indicator reaches the stated value.

- [x] **Test coverage per rule.** Every rule is targeted by at least one test case (a machine fixture for the rule, or a case that expects one of its diagnostics), or `tests/` records why automatic testing is not possible (human review). Indicator: rules without a test case = 0. (E-AI-MODEL/EAI-standard#36)
- [x] **Test coverage per diagnostic code.** Same standard for every diagnostic code. Indicator: diagnostic codes without a test case = 0. (E-AI-MODEL/EAI-standard#36)
- [x] **CI guard for coverage.** CI fails when a new rule or diagnostic code lacks a test case or a recorded reason. (E-AI-MODEL/EAI-standard#36)
- [ ] **Dictionary links.** Every EAI-specific term links to a canonical definition, identifier, rule or profile, or is marked as deliberately descriptive. Indicator: terms without a standard link = 0. Progress: 10 terms linked within the current schema (E-AI-MODEL/EAI-standard#37); 5 remain (`answer_machine_era`, `closure_bias`, `illusion_of_completeness`, `sycophantic_completion`, `truth_apathy`). They have no counterpart in the standard and wait for a `descriptive` field, which needs the next schema version.
- [ ] **Dictionary link kinds.** `eai_refs` can point to rules, diagnostics and profiles, not only definitions and identifiers. Needs the next schema version: `dictionary/dictionary.schema.json` is pinned in the 0.6.0 snapshot and `build_schema_site.py` rejects in-place changes. Add the `descriptive` field in the same change and add `--require-dictionary-links` to CI once the indicator is 0.
- [x] **Learner skills.** The 20 learner skills without microstructures have at least partial decomposition. Three registries with 43 candidate operations adapted from earlier EAI core-action and micro-skill descriptions (COV-RES-004); skills without microstructures 41 → 21 of 137, all remaining ones teacher or AI-interaction skills. (E-AI-MODEL/EAI-standard#38)
- [ ] **AI-interaction skills.** The 13 AI-interaction skills without microstructures have at least partial decomposition; at least one is deep. Progress: 23 of 24 are partial after COV-RES-006 (E-AI-MODEL/EAI-standard#41); AIS-011 awaits a source and none is deep yet.
- [ ] **Dutch adapter variants.** Decide whether ADI/IGDI get adapters, and record the decision.
- [ ] **Philosophy sources.** Replace the note in [`philosophy.md`](philosophy.md) with citations, or remove the lineage paragraph.
- [x] **Deep-coverage contract.** Deep is a checked status: every deep skill has a complete, usable, positioned and exemplified decomposition (`scripts/deep_contract.py --require` in CI), and every operation is linked to a skill at item level. Indicator: deep skills not meeting the contract = 0 of 37. (E-AI-MODEL/EAI-standard#39) After COV-RES-007 (E-AI-MODEL/EAI-standard#42): 0 of 57. After COV-RES-008 (E-AI-MODEL/EAI-standard#43): 0 of 63. After COV-RES-009 (E-AI-MODEL/EAI-standard#44): 0 of 71.
- [x] **Teacher skills.** The teacher skills without microstructures have at least partial decomposition. Not in the baseline list: [ADR-0001](decisions/0001-route-to-0.9.md) starts registry depth with learner and AI-interaction skills, and this item records the teacher work that followed. Instruction and modelling registry (COV-RES-008, E-AI-MODEL/EAI-standard#43) and professional reflection registry with new operations in four teacher registries (COV-RES-009, E-AI-MODEL/EAI-standard#44). Teacher skills without microstructures 7 → 0 of 57; 38 deep.

## 0.7: align with the book and close the known gaps

Reference: *De ruimte om te leren* (Hans Visser, v37). Canonical changes need migration guidance.

- [ ] **Alignment map.** One row per core idea of the book: where it sits in the standard and the kind of relation (direct, translated, partial, gap, deliberately outside). CI checks that every referenced artifact exists.
- [ ] **Terminology.** Definitions in the dictionary and the book agree (for example "inhoudelijke" versus "cognitieve" handeling in task density), or the difference is explained.
- [ ] **Configured boundary with test set.** Canonical contract for what an AI function may receive and do in a process position, whether the learning goal is fixed and who may change it, and a test set with expected and observed outcomes per model version. Starting point: [`proposals/intent-exchange/`](../proposals/intent-exchange/).
- [ ] **Access support versus performing support.** Canonical distinction between support that gives access to the task and support that performs the learning action, including its effect on evidence claims.
- [ ] **Returned work.** Canonical distinction between planned handback or control and work that returns because an AI result fails.
- [ ] **EAI Light in the profiles.** The CP-01 entry route from [`eai-light/`](eai-light/README.md) becomes part of the conformance profiles, not only documentation.
- [ ] **Positive decision criteria.** A criterion for every AI action, reviewed by teachers or educational researchers. Indicator: AI actions without a positive criterion = 0.
- [ ] **Context overlay contract.** Decide whether [`proposals/context-overlay/`](../proposals/context-overlay/) becomes canonical.
- [ ] **Book references.** The book's next version cites the current standard version.

## 0.8: applicability, pilots and architecture

These items depend on people and organisations outside the repository.

- [ ] **Dominant use case.** The department agreement (book chapter 6) worked out end to end: template, assistant and one portal route.
- [ ] **Maturity labels.** Every artifact carries a maturity label (draft, tested, in use) with a definition of each label.
- [ ] **Test day.** At least one session with a teacher-education programme or school and one supplier; results published.
- [ ] **Pilots.** Pilots in more than one organisation, with 20 to 40 real cases and published interpretation problems.
- [ ] **Implementation reports.** At least one report from an implementer outside the project.
- [ ] **Feedback history.** Public issues show how pilot feedback changed the standard.
- [ ] **ROSA positioning.** First ROSA crosswalk and overlap analysis with existing standards.

## 0.9: open maintenance

- [ ] **Maintainers.** Maintainer and reviewer structure with more than one party.
- [ ] **Change procedure.** Public change procedure, lifecycle, deprecation, release and compatibility policy.
- [ ] **Participation.** Documented stakeholder participation and decision records for material normative changes.

## Already done

- [x] Design position and stated gaps: [`philosophy.md`](philosophy.md) (E-AI-MODEL/EAI-standard#33).
- [x] EAI Light entry route as non-normative guidance: [`eai-light/`](eai-light/README.md) (E-AI-MODEL/EAI-standard#33).
- [x] Draft positive decision criteria for AIA-02 to AIA-11: [`proposals/positive-decision-criteria/`](../proposals/positive-decision-criteria/README.md) (E-AI-MODEL/EAI-standard#33).
- [x] Implementation guide: [`implementation-guide.md`](implementation-guide.md) (E-AI-MODEL/EAI-standard#25).
- [x] Context overlay contract as proposal: [`proposals/context-overlay/`](../proposals/context-overlay/) (E-AI-MODEL/EAI-standard#24).
