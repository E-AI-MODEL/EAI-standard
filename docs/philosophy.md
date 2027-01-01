# Philosophy of the EAI Standard

**Status: non-normative position document.** This document explains and defends the design philosophy behind the EAI Standard. It does not add, change or override any canonical artifact; on any conflict, the artifacts listed in [`standard/public-interface.yaml`](../standard/public-interface.yaml) prevail (see [GOVERNANCE.md](../GOVERNANCE.md)).

This document exists because the philosophy behind the standard has so far been implicit. A standard whose semantics are contested only case by case cannot be reviewed as a whole. This document makes the position reviewable — including by its critics.

## 1. The central commitment: human action is the unit of analysis

The EAI Standard describes **human action in AI-supported educational situations**. It does not describe AI systems, and it does not grade them. This choice is deliberate and has a philosophical basis:

- Learning, professional judgement and pedagogical action are **first-person human constructs**. They are constituted by the person's own meaning-making, not by observable output alone.
- AI participation changes the *conditions* under which human action occurs — what is still performed, evidenced, controlled and learned — but it does not create a second kind of learning.
- Therefore any statement of the form "AI did X, therefore the learner learned / did not learn" is a category error. The standard's whole architecture (evidence-claim conditioning, EAI-R005, EAI-R008, the human-system boundary table) is machinery for detecting that error.

Closest academic lineage: the construct-validity argumentation tradition in assessment theory (a claim is only as strong as the evidence matched to that specific claim); the meaningful-human-control literature (control as decision authority + information + timing + capacity to intervene, not a rubber stamp); and anti-reductionist positions in the philosophy of education against inferring inner states from products.

*Sources for this lineage are still to be added. Until they are, these sentences describe the intended alignment; they are not citations.*

## 2. Meaning before allocation

Allocation questions ("how much did AI take over?") are only decidable after the **meanings** in the situation are positioned. The same term may denote a human construct and a technical mechanism ("memory"), and the five concept positions (POS-01…POS-05) record which domain sets the semantic boundary of each meaning. The positions are not a quality scale.

Defence against an obvious objection: *is this not bureaucracy before judgement?* No — it is the only known defence against the most common analytical failure in this field: arguing about AI takeover while the parties are using the same word for different constructs. The cost is recorded per case only where interpretation actually depends on the boundary (`concept_meanings` is optional).

## 3. Anti-anthropomorphism as a rule, not a style

Functional correspondence between a human action and a system function does not imply construct equivalence ([human-system-boundary.yaml](../system-profiles/human-system-boundary.yaml)). A system that retrieves stored messages does not "remember"; a system that scores does not "judge"; a system that completes tasks has not "learned". The standard encodes this as a checkable table rather than as prose, because anti-anthropomorphism stated as style is invisible to machines and to reviewers under time pressure.

## 4. Uncertainty is a first-class result

The standard is built so that not-knowing can be recorded and preserved:

- `unknown` statuses are legitimate outcomes, and `null` means unresolved — deliberately distinct from `false`;
- evidence types declare which claim types they can support; an empty evidence list supports no claim;
- protection assessments keep different kinds of bases (law, science, frameworks) distinguishable and forbid collapsing them into one score;
- diagnostics distinguish non-conformance from retained uncertainty (effect: `non_conformance` vs `uncertainty`).

Rationale: in this domain, false certainty is more harmful than explicit uncertainty. A standard that forces every question closed produces confident nonsense. The cost is that EAI results are sometimes less decisive than users wish; that is accepted and is the reason automatic conformance is explicitly not human review.

## 5. Contextual core status

No skill is globally core (EAI-R003). Core status arises only from the four anchors `context + goal + actor + process position`. This defends the professional space: the standard cannot and must not replace the teacher's judgement of what matters here, with this learner, at this stage. It follows that EAI deliberately contains no universal thresholds, no phase model and no acceptable-percentage of AI use — such universals would be definitions of pedagogy, which is outside scope (see [scope.md](scope.md)).

## 6. Task density over output volume

The extent of AI participation is measured by **which relevant human operations AI performs**, not by output length, fluency or prompt counts (EAI-R006). A short answer can perform the entire core learning action; a long explanation can leave it intact. This is the operational core of the Support-Replacement Boundary: the boundary runs through the microstructure allocation, not through the size of the artifact.

## 7. The four working concepts

- **Education in the Loop**: educational intent informs the configuration of AI; it is not inferred from technology afterwards.
- **Task Density**: the degree to which AI performs the relevant core (learning) action.
- **Support-Replacement Boundary**: the contextual line between supporting a human action and performing it.
- **Evidence-Function Shift**: the point at which something that was evidence loses that function because AI contributed to producing it.

These are not new pedagogical theories; they are operational lenses that make existing educational judgement discussable when AI is present.

## 8. What this philosophy deliberately does not (yet) provide

The canonical rules are predominantly prohibitive: they block false conclusions. They do not yet supply positive decision criteria — when is a hint sufficient, when is a model example pedagogically sound, how may two legitimate protection outcomes be weighed. This document treats it as the standard's main open content gap; a non-canonical draft of positive criteria is under discussion in [`proposals/positive-decision-criteria/`](../proposals/positive-decision-criteria/README.md). This document records the gap rather than hiding it.

## 9. Neutrality statement

The EAI Standard takes no position on whether AI use in education is desirable. It makes AI's role describable so that educational institutions, teachers and learners can make that position themselves, on evidence that cannot be faked by a fluent product. The standard is therefore compatible with policies that restrict AI use and with policies that encourage it; it is incompatible only with policies that are unstatable — that is, with the vagueness it was written against.
