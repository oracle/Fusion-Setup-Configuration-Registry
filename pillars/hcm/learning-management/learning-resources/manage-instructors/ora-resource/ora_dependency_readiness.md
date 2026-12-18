# Manage Instructors Dependency Readiness

For the separate optional VILT child operation, require current full instructor
Security/Set/DFF/person foundations, an existing verified instructor (including
root creation/readback when newly created), enabled configured VILT provider,
Active configured account, explicit status semantics and the live registered
child BO with generated association key, parent/association-number routing and a
qualified provider-reference contract. The selected-provider/parent-context path
uses the exact selected account's providerAccountId and the parent REST relationship
for instructorId; it does not require foreign-key sets. A public-number or
loader-derived path must separately pass its declared mapping/payload checks.
An existing instructor is required for this child operation, not a create
duplicate. Missing child registration blocks loading; follow
[Instructor VILT](../references/instructor-vilt.md). Parent-only approval does
not approve the child load.

For `operation=update`, first follow the [Instructor maintenance extension](../../references/instructor-maintenance.md). The creation rules below apply only to creation. Updates bind one existing instructor and retained person, preserve Set/DFF values, validate only requested supported changes and never apply the creation duplicate exclusion.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | HCM person | Resolve exactly one accessible person and retrieve assignment details |
| 2 | Existing instructor | Confirm the person is not already represented by an instructor resource |
| 3 | Optional supplier | Resolve retained supplier to one exact accessible active resource; defer child inputs explicitly |
| 4 | Tenant configuration | Resolve required flexfields and accessible immutable Set when enabled |
| 5 | Internal loader source | Map normalized friendly rows to the exact root-only technical DAT after person/configuration resolution; keep the raw schema internal |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| IN.PERSON | Accessible HCM person | Yes | Every row | Lookup or Blocked | User-provided person identifier | resolve_instructor_person | An instructor must link to an existing person | Supply or select one exact person | PersonId and verified identity/assignment fields |
| IN.DUPLICATE | Existing instructor check | Yes | Person resolves | Lookup or Blocked | Resolved PersonId | inspect_existing_instructor | Prevents a second instructor resource for one person | Use the existing instructor or change the person | Existing instructor ID/number/status |
| IN.CONFIG | Root-only Set scope and flexfields | Yes | Before every create | Lookup or Blocked | Current live Set applicability and DFF metadata | validate_required_instructor_configuration | Exact definition 404 or effective N disables filtering; effective Y requires Set mapping; no legacy deferral | Only the optional-global/no-context-default contract is implemented; required or supplied custom inputs block pending mapping | configuration_validated result bound to current target and scope |
| IN.SOURCE | Friendly intake and captured root-only XLSX rows | Yes | Before live Core approval | Verify or Blocked | Friendly Person values, resolved PersonId values and current loader metadata | validate_required_instructor_configuration | Separates customer input from the technical create contract | Correct friendly rows or configuration; never ask the customer for technical columns | Normalized rows and exact captured personId/RestAction values; Core generates DAT only after approval |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Person is unique, no instructor exists, and applicable references validate | Yes |
| Selection required | Person or supplier is ambiguous | Lookup yes; create no |
| Blocked | Person is invalid/inaccessible, duplicate exists, or required tenant value fails | Lookup yes; create no |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IN.CHECK_DEPENDENCIES | decision | 3 | resolve_dependency | satisfied->IN.ENFORCE_DESIGN;selection_required->IN.BLOCKED;duplicate->IN.BLOCKED;blocked->IN.BLOCKED;failure->IN.FAILED | IN.RESOLVE_REFERENCES | stop | Meeting-template batch: fresh full request-bound foundations, verified instructor and selected provider/account, current nested REST create fields; an existing association is required only for template-only mode. VILT child add/update: verified existing parent, full current foundations, enabled provider and Active account, qualified child schema and reference contract. Root create: existing reference requirements. Root update: exact identity, fresh access and retained-person visibility, current configuration, changed references and PATCH schema |

## Optional meeting-template child

Require fresh full foundations bound to the entire normalized request and principal. Qualify current REST VILT/template create fields. Combined mode requires no matching existing association; template-only mode requires an exact saved/read-back Active association. See [Instructor VILT](../references/instructor-vilt.md#optional-meeting-template-association).

For template-aware batch save, use the same full request-bound foundations and
mode-specific account checks, then qualify current product REST describe and
advertised child links. Loader registration is specific to the
loader route and does not qualify or authorize the native route.
