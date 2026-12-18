# PJB Value Set Dependency Readiness

## Task Contract and Evidence Boundary

Apply the supported operations, field-presence rules, validation, safeguards and
core handoffs with this task's own identity and reviewed module associations.
The task-local resources are authoritative at runtime; do not dispatch to
another task, borrow its native metadata, or relabel their packages.

Historical imports, UI observations, fixture counts and verified-contract
sections retained below describe **PJC baseline evidence**, including any named
Cost Collection owner, PJC_YES_NO source or PJC project evidence path. They are
source-qualified common-framework contracts adopted for this task, not claims
that those campaigns ran under PJB. Test settings are never customer defaults.
The 2026-10-29 local inspection found matching six CSV headers and XML field,
type and path definitions in the generic export and all four task templates.
The generic export included this task's owners. Native NodeSequence differs
between the inspected PJC source and PJB templates: retain the selected task's
original metadata, scope, service version and object sequence unchanged.
Every operation still needs a current task plan, target-bound ownership and
baseline evidence, applicable field contracts and the selected core approval.
Unverified variants remain held exactly as in the baseline; source adoption is
not target-specific live acceptance or publication clearance.
Latest public framework documentation checked on 2026-10-29 is Oracle 26D.
The current Overview of Value Sets and FSM package/export guidance were retrieved;
retained 26C/26B topic references identify historical source evidence. The 26D
taxonomy GET and detailed planning/validation topic pages could not be retrieved,
so their older accessible references and target-response caveats remain explicit.

Source: reviewed PJC design v0.2, sections 6–7 and 9.
Resolvers are defined only in ora_reference_lookups.md.
Additional conditional requirements come from the approved HTML source identified
in ora_input_validation.md, sections 5–7. Required evidence is not a claim that
the corresponding live lookup is implemented.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.VS.DEPENDENCIES | step | 30 | resolve_dependency | satisfied->PJB.VS.DEFAULTS;issues->PJB.VS.ERROR | PJB.VS.REFERENCES | stop | Evaluate applicable prerequisites from the resolved evidence, without creating unrelated setup |

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Identity and PJB ownership | Resolve the intended set or new-code absence and owning module |
| 2 | Interpreted requirements | Before native preparation, require the normalized input record's applicable business decisions, SQL boundaries and column roles to be resolved under input validation/defaulting rules; do not require a pre-existing UI copy or introduce a SQL-execution dependency |
| 3 | Selected behavior | Resolve required controlling-set, existing-definition baseline and compatibility evidence; TABLE source input checks belong to input validation, not a separate SQL-validation dependency |
| 4 | Native preparation source | Use a current same-task native template or suitable export; preserve its relationships and metadata |
| 5 | Separately maintained parent | Verify creation before a later separate choice operation |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJB_SCOPE | Supported owning module | Yes | Definition or value operations | Verify | Applicable reference lookup evidence | resolve_pjb_module | This task is restricted to the supported PJB scope | Confirm the business area only when ambiguous | Verified PJB owner |
| PARENT | Existing parent definition | Yes | Existing-set operations or child operation after import | Verify | Current Fusion state | find_pjb_value_set | Submission does not establish an existing parent | Resolve or verify the intended set | Verified parent and current definition |
| CONTROLLING_SET | Existing Independent controlling set and referenced members | Conditional | Dependent/subset preparation references an existing controlling set | Verify | Current Fusion definition/value evidence | resolve_pjb_controlling_set | Dependent and subset lists need their independent source | Resolve the controlling set and applicable members; do not assign flexfield segments here | Verified controlling set and member keys |
| SECURITY_BASELINE | Existing definition security baseline | Conditional | Preparing an existing-definition change that supplies or preserves security settings | Verify | Current Fusion definition evidence | find_pjb_value_set | Preserve saved settings and allow the design node to detect a requested saved-name change; new security names need not pre-exist | Read the exact current set; policy grants and end-user access verification are separate work, not prerequisites for a new secured definition | Current SecurityEnabledFlag and DataSecurityObjectName, exact target and proposed delta |
| CONDITIONAL | Same-package new controlling set | Conditional | Dependent/subset preparation includes a new controlling set in the same package | Verify | Captured native proposal and applicable verified same-package contract | resolve_pjb_conditional_reference | A proposed parent is not an existing Fusion prerequisite | Validate the bounded parent-first shape through its resolver; hold unverified variants and do not claim the proposed parent is live. Consumer scanning remains outside this task | Proposed parent/member linkage, ordering and profile findings; unresolved variants retained |
| NATIVE_TEMPLATE | Current native task structure | Yes | Preparing a definition/package | Verify | Resolved native artifact evidence | inspect_pjb_native_template | A blank template supports a customer starting from scratch | Obtain the same-task template through shared.setup-export.task-level-export | Native structure and applicable field contract |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required evidence is current, unique and appropriate | Read-only lookups as declared; creation remains with the selected approved core route |
| Missing | A required business decision or prerequisite is absent | Applicable declared read-only lookup; no automatic creation of unrelated setup |
| Blocked | Contract is unresolved or evidence is incompatible/ambiguous | Stop the affected action; no alternate execution path |
