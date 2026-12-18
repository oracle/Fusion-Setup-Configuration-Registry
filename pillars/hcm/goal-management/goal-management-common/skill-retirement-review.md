# Goal Management skill retirement and dependency review

Review prepared: November 10, 2026. Owner approvals and the PMC removal review
remain pending. This record does not waive or satisfy those approvals by itself.

## Decision and scope

Commit `9f20d42d784` removed three Goal Management skill registrations to align
the offering with its effective task catalog. Retain their original content as
deprecated reference documents in the former folders. These documents are not
`SKILL.md` manifests, are not discoverable setup skills, and grant no execution
authority. No Fusion setup data, shared execution provider, or skill in another
offering is removed by this change.

| Former skill ID | Former task code | Preserved historical content |
| --- | --- | --- |
| `hcm.goal-management.goal-management-common.manage-currencies` | `FND_MANAGE_CURRENCIES` | [Currencies](manage-currencies/DEPRECATED.md) |
| `hcm.goal-management.goal-management-common.manage-extensible-flexfields` | `FND_MANAGE_EXTENSIBLE_FLEXFIELDS` | [Extensible Flexfields](manage-extensible-flexfields/DEPRECATED.md) |
| `hcm.goal-management.goal-management-common.manage-key-flexfields` | `FND_MANAGE_KEY_FLEXFIELDS` | [Key Flexfields](manage-key-flexfields/DEPRECATED.md) |

## Catalog rationale

The repository's authoritative effective catalog is
`knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json`.
Under offering `ORA_GOAL_MANAGEMENT`, functional area
`ORA_GOAL_MANAGEMENT_COMMON`, none of the three former task codes above is
present. `FND_MANAGE_REFERENCE_DATA_SETS` is present and its existing
`manage-reference-data-sets/SKILL.md` remains registered. Reference Data Sets is
therefore not an equivalent precedent for retaining these three registrations.

Restoring the removed files as active `SKILL.md` manifests would contradict the
effective catalog and the existing
`test_every_registered_task_matches_effective_catalog` regression check. The
manifest schema has no supported `deprecated` lifecycle field; do not invent
one or make an unsupported registration appear valid with an availability flag.

## Dependency impact

The review of committed snapshot `9f20d42d784` found no remaining exact
references to the three former paths or skill IDs in active tracked files under
`router/`, `core/`, `shared/`, `pillars/`, `knowledge/`, or `schemas/`, excluding
historical `audit-reports/` evidence. This is a repository-reference review, not
a claim that external consumers or all private project workspaces were checked.

The cleanup updated the Goal Management parent, Common parent, dependency
routing guidance, consultant-prompt expectations, and routing/migration tests.
The other registered Common setup tasks and their existing provider contracts
remain in place. The archived documents below and this review deliberately name
the retired identities for traceability; those mentions are not executable
dependencies.

## Migration and compatibility

- Currency, EFF, and KFF setup requests return `out_of_scope` for Goal Management
  and go through separate offering classification. See
  [Dependent Setup Routing](dependent-setup-routing.md).
- Classify the business request against the current offering and task catalog;
  use the selected owner's supported workflow, prerequisites, and approvals.
  Do not substitute a Goal Management loader, browser write, or direct REST call.
- Preserve old project plans and execution evidence. A project referring to a
  retired skill needs an explicit scope review before continuation; do not
  silently rewrite its task identity, historical decisions, or approvals.
- Consult the original manifest through the corresponding `DEPRECATED.md`
  document for historical context only. Do not execute its archived guidance.

## Required review and validation

| Review | Status |
| --- | --- |
| Goal Management Pillar Development Lead / SME: retirement rationale and consumer impact | Pending |
| FSCR A-Team / core reviewer: dependency, migration, and lifecycle review | Pending |
| PMC owner: supported audit handling of removed skill registrations | Pending |

The repository FSCR Merge Auditor records skill removal as the major scope
finding `merge.skill_removal`; its remediation requires removal rationale,
dependency impact, migration/replacement guidance, and owner approvals. This
document supplies review evidence, not an automatic gate exemption.

After committing the change, run the consolidated audit for MR #2967 against
its current source and target SHAs, attach the completed evidence, obtain the
required reviews, and rerun PMC. Passing unit tests or taxonomy alignment alone
does not establish merge readiness. Do not suppress the finding or mark owners
as approved without their actual decisions.

The deployed report currently stops at the removed Currency skill before it
can resolve every affected skill. If the same error remains, the PMC owner must
confirm the supported removal-review path. If the resolver cannot audit a
removed registration, it needs owner-controlled handling of the target-side
manifest and explicit retirement review; that is a separate PMC implementation
change, not a reason to restore a catalog-invalid active skill.

## Short note for the PMC owner

> MR #2967 intentionally retires the Goal Management Currency, EFF, and KFF
> registrations because their task codes are absent from the effective Goal
> Management catalog. Their original content is retained as `DEPRECATED.md`;
> the linked retirement review records dependency impact, migration guidance,
> and pending owner approvals. If PMC still reports “Removed skill requires
> explicit deprecation and dependency review,” please review all three
> retirements and confirm the supported removed-skill audit path. Please retain
> the removal gate; if the resolver cannot read a deleted source manifest, use
> owner-approved target-side/history handling rather than skipping its review.
