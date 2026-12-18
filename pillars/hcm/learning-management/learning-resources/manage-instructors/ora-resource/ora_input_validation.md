# Manage Instructors Input Validation

For optional VILT child `add` or `update`, use
[Instructor VILT](../references/instructor-vilt.md) instead of the root input
adapter. Validate an existing exact instructor, explicit target-bound configured
provider and dependent account selections, provider username, source-verified
status and (for updates) existing association ID. VILT is never required when
declined. No clears, delete, upsert, inferred identity or automatic retry.

For `operation=update`, first follow the [Instructor maintenance extension](../../references/instructor-maintenance.md). The creation rules below apply only to creation. Updates bind one existing instructor and retained person, preserve Set/DFF values, validate only requested supported changes and never apply the creation duplicate exclusion.

## Source Basis

- Apply this task's packaged input, reference, readiness and execution contracts.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Instructor person | User-provided full name, person number, digit-string person ID, or partial-name search with explicit selection | Block the row before proposal | Ask for one supported identifier; email remains unverified and must not be guessed | Every row | resolve_instructor_person |
| Tenant-required configuration | Required flexfields and accessible Set when enabled | Block creation | Request only the configured missing values | Tenant configuration makes the value mandatory | validate_required_instructor_configuration |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Person is supplied | Require one accessible HCM person and show assignment-derived identity details | Continue or request a precise selection/correction | resolve_instructor_person |
| Person resolves | Detect an existing instructor for the same person | Exclude duplicates and show existing identifier/status | inspect_existing_instructor |
| Supplier is supplied | Require one exact accessible active supplier | Resolve by ID, number or full title; ambiguous/inactive/partial blocks or user may Skip | resolve_instructor_supplier |
| Friendly instructor XLSX is supplied | Require `Person *`, accept optional `Training Supplier` and the declared separate VILT intake columns; exclude Set and retain partial VILT answers for chat follow-up | Normalize to `creationRequest` plus `viltIntake`; choose Set in the skill and bind internal `setId`; never expose root IDs/actions/status/audit fields or pass VILT inputs to the root loader | resolve_instructor_person |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Person provenance | Reject a person derived from job, department, location, supplier, manager, similarity, or another row | Every row |  |
| Person match | Require exactly one accessible HCM person | Person identifier is supplied | resolve_instructor_person |
| Related materials and virtual accounts | Keep outside the root load; route to the declared separate child workflow and retain intent when blocked | Child data is supplied |  |
| Request shape | Require operation=create and 1 to 20 rows with unique row_id, person kind/value and user_supplied provenance; identifiers are strings | Local intake; bound is an implementation choice, not Fusion limit |  |
| Partial name | Require version-bound explicit label selection even for a single candidate and fresh exact identity resolution | Partial-name discovery supplied | resolve_instructor_person |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IN.VALIDATE_INPUT | step | 1 | validate_input | valid->IN.RESOLVE_REFERENCES;invalid->IN.BLOCKED;failure->IN.FAILED | none | stop | Meeting-template batch: a VILT add request with a nested selected template, or an update context selecting a saved Active association for a template-only part; current bound choice and Active template expectation. VILT child add/update: exact instructor, explicit provider/account choices, username/status and existing association selection for update. Root create: person input and rows. Root update: stable existing target and explicit keep/replace intent; block person changes, unsupported fields and clears |

## Optional meeting-template child

Require a normalized VILT add request for combined account/template creation, or update context for an already saved Active account; require a current bound M-label proof and Active template expectation. Reject template updates/deletes, clears and duplicate template IDs. See [Instructor VILT](../references/instructor-vilt.md#optional-meeting-template-association).
