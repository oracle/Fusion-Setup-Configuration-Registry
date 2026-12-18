# Assignment dependency readiness

For `update`, select [Data Loader profile edits](../references/data-loader-edit.md); for `cancel`, select [Data Loader profile cancellation](../references/data-loader-cancel.md). Both use the task-local `profile_edit_loader.evaluate` branch before the creation checks below. It evaluates current operation-specific lifecycle rules and exact Core-captured rows without calling or waiving the sibling create-only scope guard. Explicitly requested direct REST lifecycle operations retain their separate declared route and approval. Creation and other selected legacy operations retain their existing rules.

Source: ../../references/sources.md and the operation contract. These are task-rule checks, not a submission or an execution approval.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task/schema/identity | Resolve the selected task and its current native contract |
| 2 | Applicable foundation owners | Evaluate only foundations triggered by this operation |
| 3 | Operation readiness | Return all unresolved provider and input findings before any load preview |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| LAP-DEP-01 | Application Profile Option Foundation Skill | Conditional | Only when the requested operation requires this foundation | Blocked until attributable owner evidence | Current owning provider and operation-specific source evidence |  | Use exact option codes only; select options required by the requested operation. | Keep provider ownership; do not perform unrelated setup or invent identifiers | Applicable satisfied state or named blocked/not-applicable finding |
| LAP-DEP-02 | Application Lookup Foundation Skill | Conditional | Only when the requested operation requires this foundation | Blocked until attributable owner evidence | Current owning provider and operation-specific source evidence |  | All 38 listed types use common-lookups.md. Pass the exact lookup type. | Keep provider ownership; do not perform unrelated setup or invent identifiers | Applicable satisfied state or named blocked/not-applicable finding |
| LAP-DEP-03 | Application Value Set Foundation Skill | Conditional | Only when the requested operation requires this foundation | Blocked until attributable owner evidence | Current owning provider and operation-specific source evidence |  | Exact value-set code is not supplied by the baseline. Resolve only if needed. | Keep provider ownership; do not perform unrelated setup or invent identifiers | Applicable satisfied state or named blocked/not-applicable finding |
| LAP-DEP-04 | Application Flexfield Foundation Skill | Conditional | Only when the requested operation requires this foundation | Blocked until attributable owner evidence | Current owning provider and operation-specific source evidence |  | Baseline legacy route is core.fusion-api.apps-common.profile-options.descriptive-flex. Use current owner; exact context/code must be verified. | Keep provider ownership; do not perform unrelated setup or invent identifiers | Applicable satisfied state or named blocked/not-applicable finding |
| LAP-DEP-05 | Data Load and Migration Foundation Skill | Conditional | Only when the requested operation requires this foundation | Verify | Current owning provider and operation-specific source evidence | resolve_assignment_loader_schema | Learning Records use HDL; REST profiles use their registered object. Core session approval and validation remain authoritative. | Keep provider ownership; do not perform unrelated setup or invent identifiers | Applicable satisfied state or named blocked/not-applicable finding |
| LAP-DEP-06 | HCM Security Profile Setup Skill | Conditional | Only when the requested operation requires this foundation | Blocked until attributable owner evidence | Current owning provider and operation-specific source evidence |  | Baseline marks provider manual. Preserve exact person security scope and owner evidence. | Keep provider ownership; do not perform unrelated setup or invent identifiers | Applicable satisfied state or named blocked/not-applicable finding |
| LAP-DEP-07 | Visual Builder and Redwood Extension Foundation Skill | Conditional | Only when the requested operation requires this foundation | Blocked until attributable owner evidence | Current owning provider and operation-specific source evidence |  | Baseline marks provider manual. VBS business rules, Redwood page properties, agent access are conditional requirements. | Keep provider ownership; do not perform unrelated setup or invent identifiers | Applicable satisfied state or named blocked/not-applicable finding |
| LAP-DEP-08 | HCM Filtered Lists Foundation Skill | Conditional | Only when the requested operation requires this foundation | Verify | Current owning provider and operation-specific source evidence | resolve_assignment_filtered_list | Existing Worker or Learning list selection uses the current kind-specific identity/access contract in ../../references/worker-filtered-list-contract.md or ../../references/learning-filtered-list-contract.md; shared definition management is not required for consuming an eligible existing list and remains unavailable when requested. | Keep provider ownership; do not perform unrelated setup or invent identifiers | Applicable satisfied state or named blocked/not-applicable finding |
| LAP-DEP-10 | HCM Filtered Lists Foundation Skill | Conditional | Only when the requested operation requires this foundation | Verify | Current owning provider and operation-specific source evidence | resolve_assignment_learning_filtered_list | Existing Worker or Learning list selection uses the current kind-specific identity/access contract in ../../references/worker-filtered-list-contract.md or ../../references/learning-filtered-list-contract.md; shared definition management is not required for consuming an eligible existing list and remains unavailable when requested. | Keep provider ownership; do not perform unrelated setup or invent identifiers | Applicable satisfied state or named blocked/not-applicable finding |
| LAP-DEP-09 | HCM Data Role Setup Skill | Conditional | Only when the requested operation requires this foundation | Blocked until attributable owner evidence | Current owning provider and operation-specific source evidence |  | Assign Security Profiles to Role is separate from preparing those profiles. Manifest presence is not proof of runtime readiness. | Keep provider ownership; do not perform unrelated setup or invent identifiers | Applicable satisfied state or named blocked/not-applicable finding |

## Dependency Classification

An existing User Group is a conditional audience dependency under
`CUSTOM_MANAGE_USER_GROUPS`, owned by Learning Audience / Manage User Groups.
Resolve it through `resolve_assignment_user_group` under
../../references/user-group-contract.md. A missing or empty group remains a named
dependency finding; route the user to that owner without creating a group or
changing assignment intent. This consumer read adds no new shared foundation or
permission to mutate the source group.

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Current attributable evidence proves the requirement | Declared read only; no write permission |
| Blocked | Provider contract or evidence is absent, stale, denied or incompatible | No substitution or automatic creation |
| Not applicable | The selected operation does not use the dependency | No call |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LAP.CHECK_DEPENDENCIES | decision | 2 | resolve_dependency | passed->LAP.RESOLVE_REFERENCES;blocked->LAP.RETURN_ISSUES | LAP.VALIDATE_INPUT | stop | Selected task request; apply only the documented operation and conditional rules |
