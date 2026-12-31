# Versioning and identifiers

EAI Standard separates the version of the standard from versions of supporting artifacts and external source material.

## Standard version

`standard_version` identifies the EAI Standard release against which a canonical artifact is published.

Example:

```yaml
standard_version: 0.6.0
```

A canonical artifact should not use an ambiguous top-level `version` field when that field could be read as either a standard version or an artifact revision.

## Other version fields

Use narrower fields when another object has its own lifecycle:

- `artifact_version`: revision of an independently versioned supporting artifact;
- `source_version`: version of an external source model represented through an adapter;
- `profile_version`: version of an optional profile format or concrete profile;
- model or deployment version fields inside a system profile remain technical system metadata and do not identify the EAI Standard release.

These version numbers may differ legitimately.

## Canonical identifiers

Canonical concepts intended for exchange use stable IDs such as:

- `EAI-R007` for a normative rule;
- `REL-009` for a relation;
- `AIA-09` for an AI action;
- `EV-03` for an evidence type;
- `PRT-04` for a protection requirement;
- `EAI-D020` for a diagnostic;
- `CP-03` for a conformance profile;
- `TSK-035` for a teacher/professional skill;
- `LSK-071` for a learner skill;
- `AIS-001` for a cross-cutting AI-interaction skill.

Identifier patterns and the candidate URI namespace are defined in `standard/identifiers.yaml`.

## Canonical URIs

A canonical URI gives an EAI concept a globally scoped identifier independently of the repository file that currently stores it.

Conceptually:

```text
EAI-R007
  -> https://e-ai-model.github.io/EAI-standard/id/rule/EAI-R007
```

A URI identifies the semantic concept. It must not encode a branch name, commit-specific path or transient documentation location.

The presence of canonical URIs does not require JSON-LD, RDF or another semantic-web technology. Implementations may continue to exchange compact canonical IDs where the standard contract permits that.

## Candidate versus stable releases

Before 1.0, semantic learning may still require identifier changes. Such changes must be explicit and documented with migration impact.

After stable 1.0:

- an identifier must not be silently reassigned to incompatible semantics;
- an incompatible replacement receives a new identifier;
- the previous identifier may be deprecated but remains historically interpretable;
- textual clarification that does not change meaning may retain the same identifier.

## Local extensions

Third parties may define their own identifiers, but must use their own namespace and may not create identifiers that appear to be canonical EAI identifiers.

This allows local innovation without creating ambiguity about what belongs to the released standard.

## Versioned schema publication

The unversioned schema URLs under `/schemas/`, `/system-profiles/` and `/dictionary/` refer to the current version. Generated copies under `/releases/<standard_version>/` use version-specific `$id` values so references resolve within that version. They are generated views, not separately maintained specifications. Record a version's approved source commit in `schema-snapshots.json`. The map can include the current version. A pinned version must not change its canonical artifacts or schema contents; use a new version for such a change. The main-branch publication workflow creates and verifies Git tags and GitHub releases from these pins (versions with candidate suffixes remain pre-releases) without moving existing tags. Until pinned, a development version can still change. Publication of the concept namespace under `/id/` is separate.

CI builds and validates the site. Deployment requires GitHub Pages configured with GitHub Actions as its source. A successful build does not establish live HTTP resolution.

## Pre-0.6 maintenance candidate

The historical 0.5.1 candidate changed representation strictness and reporting, not
the meaning of an existing concept identifier. The closed supporting-item
contracts and profile-specific completeness checks are intentional pre-1.0
compatibility changes, documented in [migration guidance](migration-0.5-to-0.5.1.md).
Historical consumers keep using their pinned schema version. The 0.5.1 candidate is preserved at its exact source revision; the 0.6 comparison is separate.
