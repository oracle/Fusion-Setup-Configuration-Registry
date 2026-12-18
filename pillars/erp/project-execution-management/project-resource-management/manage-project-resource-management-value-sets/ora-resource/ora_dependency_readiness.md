# PJR Value Set Dependency Readiness

## Task Contract and Evidence Boundary

These task-local resources define the supported common-framework contract
with task ORA_PJR_MANAGE_VALUE_SETS, application PJR,
and exactly 9 reviewed module associations. They do not delegate execution
to another value-set task or substitute another task's native package.

Historical verified sections below remain PJC source evidence, including
Cost Collection, PJC_YES_NO and PJC project paths. They are not new PJR
live results or customer defaults. The existing 2026-09-25/26 own-task templates
and readbacks separately establish the historical shapes described in SKILL.md.
All six CSV headers and XML field/type/path definitions match the inspected PJC source
template. Preserve this task's original scope, metadata, service version and
NodeSequence; a matching common schema is not permission to relabel metadata.
Existing native data and historical IDs never override current target evidence.

Own-task acceptance of the latest adopted update/clear, same-package-parent and
inheritance variants remains unverified. The source-qualified contract is
adopted with its original bounds; unresolved variants stay held. A ready plan
does not establish production acceptance or publication clearance.
Current public framework evidence uses Oracle 26D; older 26C/26B topic citations
retained below identify historical sources where the latest detailed topic could
not be retrieved. No new live lookup or import was performed during authoring.

Source: reviewed PJC design v0.2, sections 6–7 and 9.
Resolvers are defined only in ora_reference_lookups.md.
Additional conditional requirements come from the approved HTML source identified
in ora_input_validation.md, sections 5–7. Required evidence is not a claim that
the corresponding live lookup is implemented.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJR.VS.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->PJR.VS.DEFAULTS;issues->PJR.VS.ERROR | PJR.VS.REFERENCES | stop | Evaluate applicable prerequisites from the resolved evidence, without creating unrelated setup |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Identity and PJR ownership for the PJR task | Resolve the intended set or new-code absence and owning module |
| 2 | Interpreted requirements | Before native preparation, require the normalized input record's applicable business decisions, SQL boundaries and column roles to be resolved under input validation/defaulting rules; do not require a pre-existing UI copy or introduce a SQL-execution dependency |
| 3 | Selected behavior | Resolve required controlling-set, existing-definition baseline and compatibility evidence; TABLE source input checks belong to input validation, not a separate SQL-validation dependency |
| 4 | Native preparation source | Use a current same-task native template or suitable export; preserve its relationships and metadata |
| 5 | Separately maintained parent | Verify creation before a later separate choice operation |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJR_SCOPE | Supported owning module | Yes | Definition or value operations | Verify | Applicable reference lookup evidence | resolve_pjr_module | This task is restricted to the reviewed PJR ownership scope for Project Resource Management | Confirm the business area only when ambiguous | Verified PJR owner |
| PARENT | Existing parent definition | Yes | Existing-set operations or child operation after import | Verify | Current Fusion state | find_pjr_value_set | Submission does not establish an existing parent | Resolve or verify the intended set | Verified parent and current definition |
| CONTROLLING_SET | Existing Independent controlling set and referenced members | Conditional | Dependent/subset preparation references an existing controlling set | Verify | Current Fusion definition/value evidence | resolve_pjr_controlling_set | Dependent and subset lists need their independent source | Resolve the controlling set and applicable members; do not assign flexfield segments here | Verified controlling set and member keys |
| SECURITY_BASELINE | Existing definition security baseline | Conditional | Preparing an existing-definition change that supplies or preserves security settings | Verify | Current Fusion definition evidence | find_pjr_value_set | Preserve saved settings and allow the design node to detect a requested saved-name change; new security names need not pre-exist | Read the exact current set; policy grants and end-user access verification are separate work, not prerequisites for a new secured definition | Current SecurityEnabledFlag and DataSecurityObjectName, exact target and proposed delta |
| CONDITIONAL | Same-package new controlling set | Conditional | Dependent/subset preparation includes a new controlling set in the same package | Verify | Captured native proposal and applicable verified same-package contract | resolve_pjr_conditional_reference | A proposed parent is not an existing Fusion prerequisite | Validate the bounded parent-first shape through its resolver; hold unverified variants and do not claim the proposed parent is live. Consumer scanning remains outside this task | Proposed parent/member linkage, ordering and profile findings; unresolved variants retained |
| NATIVE_TEMPLATE | Current native task structure | Yes | Preparing a definition/package | Verify | Resolved native artifact evidence | inspect_pjr_native_template | A blank template supports a customer starting from scratch | Obtain the same-task template through shared.setup-export.task-level-export | Native structure and applicable field contract |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required evidence is current, unique and appropriate | Read-only lookups as declared; creation remains with the selected approved core route |
| Missing | A required business decision or prerequisite is absent | Applicable declared read-only lookup; no automatic creation of unrelated setup |
| Blocked | Contract is unresolved or evidence is incompatible/ambiguous | Stop the affected action; no alternate execution path |
