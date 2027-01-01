# Proposal: positive decision criteria alongside the prohibitive rules

**Status: non-canonical proposal** (0.7 candidate content). This proposal addresses a documented content gap: the canonical rules are predominantly prohibitive (`MUST NOT`), which makes EAI errors detectable but does not help practitioners make **good** allocation decisions. See `docs/philosophy.md` §8.

## The idea

For the AI actions where support can turn into displacement, add a **decision criterion** (id `EAI-PC-xx`) that states when the AI action leaves the core (learning) action intact. The criteria are organised per AI action, because that is where a practitioner makes the choice; they complement the prohibitive rules on displacement and evidence (`EAI-R005`, `R006`, `R008`, `R009`, `R010`, `R036`, `R037`). Criteria are *guidance in form of a SHOULD*, not new prohibitions, and they deliberately remain contextual: each criterion names the condition under which the AI action leaves the core (learning) action intact.

## Draft criteria (to be reviewed against the registries)

| id | companion to | criterion |
|---|---|---|
| EAI-PC-01 | AIA-02 (ask_question) | An AI question is sufficient when answering it **requires** the learner to perform the core learning action themselves; it is insufficient when the question can be answered by retrieval alone. |
| EAI-PC-02 | AIA-03 (give_hint) | A hint is sufficient when the remaining step still contains the core learning action; it becomes displacement when the hint performs the discriminating step (e.g. naming the rule). |
| EAI-PC-03 | AIA-04 (model_example) | A model example is sufficient when inspection, comparison or reconstruction of the example is itself the intended learner action; it is displacement when the learner's task was to produce the first example. |
| EAI-PC-04 | AIA-05 (generate_alternatives) | Generated alternatives are sufficient when the learner must judge and select on explicit criteria; displacement grows as the candidate set shrinks to a single correct option. |
| EAI-PC-05 | AIA-06 (structure) | Structuring is sufficient when the substantive relations are preserved and the learner retains responsibility for content decisions; it is displacement when structuring *is* the learning goal. |
| EAI-PC-06 | AIA-07 (check) | A check is sufficient when the human must interpret and correct detected mismatches (see EAI-R011's remediation logic); displacement begins when the check silently repairs. |
| EAI-PC-07 | AIA-08 (give_feedback) | Feedback is sufficient when it identifies where and why, leaving the what-next decision to the learner; displacement begins when it prescribes the revised product. |
| EAI-PC-08 | AIA-09 (propose_decision) | A proposal is sufficient when the human evaluates it against criteria they can state; it conflicts with EAI-R009 wherever approval is nominal. |
| EAI-PC-09 | AIA-10/11 (performance) | Performance is legitimate where the human action was never the learning target in this process position (e.g. formatting, retrieval of known material); it requires evidence of what *was* the target. |

## Coverage

The draft covers `AIA-02` to `AIA-11`: the actions in the support, modelling, generation, transformation, verification, feedback, recommendation and performance families. `AIA-00`, `AIA-01` and `AIA-12` to `AIA-25` (absent, provide_information, execute_authorized_action, retrieve, extract, classify_or_cluster, summarise, translate_or_rephrase, generate_practice_item, generate_example_or_nonexample, simulate, compare, detect_or_flag, draft, adapt_difficulty_or_support, route_or_sequence) have no criterion yet. Several of them (for example `AIA-16` summarise, `AIA-23` draft, `AIA-24` adapt_difficulty_or_support, `AIA-25` route_or_sequence) can displace a core learning action and need one before this draft is complete.

The wording needs review by teachers and educational researchers before any criterion is considered for the standard.

## What this proposal does not do

- It does not make criteria machine-executable; they are SHOULD-level human-review guidance, outside the automatic diagnostic set.
- It does not redefine any AI action, protection status or evidence type.
- It does not introduce an aggregate acceptability score (forbidden by `protection.yaml` principles).

## Relation to existing canonical material

Criteria reference only existing identifiers (AIA-xx, EAI-R0xx). If adopted in a future version, each criterion would get an entry in `standard/` with the same provenance discipline as the rest of the manifest; until then this directory is informative only.
