# PJO Value Set Design Enforcement

## Task Contract and Evidence Boundary

Apply the supported operations, field-presence rules, validation, safeguards and
core handoffs with this task's own identity and reviewed module associations.
The task-local resources are authoritative at runtime; do not dispatch to
another task, borrow its native metadata, or relabel their packages.

Historical imports, UI observations, fixture counts and verified-contract
sections retained below describe **PJC baseline evidence**, including any named
Cost Collection owner, PJC_YES_NO source or PJC project evidence path. They are
source-qualified common-framework contracts adopted for this task, not claims
that those campaigns ran under PJO. Test settings are never customer defaults.
The 2026-10-29 local inspection found matching six CSV headers and XML field,
type and path definitions in the generic export and all four task templates.
The generic export included this task's owners. Native NodeSequence differs
between the inspected PJC source and PJO templates: retain the selected task's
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

Source: reviewed PJC design v0.2, sections 1, 5–9 and 10.
This file owns business scope and handoff selection, not transport or approval mechanics.
Protected-target guard source: Oracle 26d Overview of Value Sets,
https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/overview-of-value-sets.html,
Protected Value Set Data. The current 26d page was retrieved on 2026-10-26;
the corresponding 27a topic was unavailable. Protection is independent of
Oracle-seeded provenance: an editable-looking code is not protection evidence.
Additional change-safety requirements use the approved HTML source identified in
ora_input_validation.md, sections 3 and 6. They do not establish missing channel
mutability rules or authorize an automatic consumer-impact scan.

Additional sources: Oracle 26c
[planning value sets](https://docs.oracle.com/en/cloud/saas/applications-common/26c/facia/considerations-for-planning-value-sets.html),
[validation and maintenance](https://docs.oracle.com/en/cloud/saas/applications-common/26c/facia/validation-type-options-for-value-sets.html)
and [FSM CSV packages](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html).
Export-scope correction: Oracle 26D
[setup export/import information](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html),
Scope to Filter Exported Setup Data, excludes unmodified ready-to-use setup
from export even when included in scope, including Application Flex Value Set.
It does not establish a blanket prohibition based on seeded provenance.

Security correction source: developer-approved 2026-09-25 review of Oracle
[security eligibility](https://docs.oracle.com/en/cloud/saas/human-resources/ochus/enable-security-for-value-sets.html)
and [existing/new resource names](https://docs.oracle.com/en/cloud/saas/applications-common/26b/facia/considerations-for-planning-value-sets.html).
Only the shared value-set behavior is used; HCM role grants are not PJO rules.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJO.VS.DESIGN | step | 50 | design_enforcement | valid->PJO.VS.HANDOFF;issues->PJO.VS.ERROR | PJO.VS.DEFAULTS | stop | Every request; select the applicable route only after its PJO checks pass |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope | Enforce supported PJO ownership and the task's exclusions |
| 2 | Desired versus actual | Identify no change, conflict or requested change from verified state |
| 3 | Preparation | Evaluate each requested set separately; use the task's input/defaulting rules to map requirements, require applicable native contracts and relationships, and allow blank-template greenfield preparation |
| 4 | Handoff | Return one explicit owning capability and reviewable request/artifact; do not execute a mutation inside the resource graph |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Interpreted business requirement handoff | Blocker | | Input validation reports unresolved configuration, unsupported query structure, conflicting source facts or unconfirmed role proposals | Hold the affected preparation. Return the precise clarification or unsupported shape; do not treat syntactic extraction or a plausible name as approved business intent, source validity or execution approval | Customer clarification or explicit reviewed requirement revision before fresh preparation only |
| SQL-based preparation | Blocker | | Preparation executes customer SQL, silently drops or rewrites query semantics, or embeds a customer source, pod, code or internal fleet link as a reusable default | Keep SQL as configuration data, preserve the reviewed meaning and use existing native/core gates. Use synthetic examples in reusable tests; Fusion owns approved import-time source validation | No new SQL executor, parser framework or alternative write route inside this task |
| New controlling set and dependent/subset child in one native package | Blocker | resolve_pjo_conditional_reference | Captured proposal does not satisfy the applicable verified same-package contract, or uses an unverified relationship variant | Apply the resolver's bounded profile/member/order checks before handoff. Never treat proposed parents as existing, silently rewrite captured inputs or force unsupported variants into a fixture shape | Only source-backed new preparation before a fresh core validation/approval |
| Subset native preparation | Blocker | resolve_pjo_controlling_set | Live parent/member evidence is incomplete, the request falls outside input validation's verified omission/profile/cardinality contract, or absent update rows are treated as deletion | Preserve the requested intent and hold unverified variants. Do not coerce requirements into a tested fixture, inject fields into captured native input, or interpret an explicitly empty new subset as permission to remove existing choices | Explicit source-backed preparation; experimental contracts retain their scoped test waiver and core approval |
| Existing definition or choice maintenance | Blocker | find_pjo_value_set | Returned ProtectedFlag is Y, or protection evidence is missing/ambiguous | Stop changes to the protected definition and its values. Resolve missing protection evidence through the owning common capability; do not infer unprotected status from the name, module or an export. Read-only review and permitted references remain separate | No override through a different import or child route |
| Definition or choice operations | Blocker | resolve_pjo_module | Owning module is not in the supported PJO scope, unresolved or ambiguous | Ask for the business area when needed; do not infer ownership from a code prefix | Reviewed selection only |
| COA qualifier authoring | Blocker | | Request adds, defaults, clears or changes SummaryFlag or FlexValueAttribute1–6 by business intent or field name; already-confirmed GL/KFF usage requires qualifier preparation for the proposed new/changed values; or a supplied package's populated qualifier fields cannot be verified as unchanged | This skill only maintains Project Control value sets. Report the affected set/fields as outside scope and preserve the intended requirement for the Financials/COA owner. Unchanged baseline fields may be retained without enabling qualifier maintenance. Known consumer requirements must not be ignored because the owning module is PJO. Do not silently drop fields, run another task, scan consumers automatically or use a guessed metadata lookup | No qualifier write or automatic COA handoff execution |
| Existing choice maintenance | Blocker | find_pjo_value_set_values | Requested change is not a supported child operation for the verified definition | Hand off eligible operations to core.fusion-api.apps-common.value-sets; format-only/source-derived behavior is not a maintained list | No forced conversion |
| New or changed definition | Blocker | | Applicable native create/update rules or relationships are unresolved | Prepare a reviewed native FSM artifact only after those rules are established; then hand off to core.data-loader, never root REST CRUD | Only source-backed preparation |
| TABLE definition handoff | Required handoff | | Preparation claims the SQL source is verified, duplicates database validation through an undeclared service, or treats deferred SQL validation as permission to skip input/package checks | Retain required source/column inputs, PJO scope, native structure, relationships and applicable field-contract gates. Hand off to core.data-loader for approved FSM import; Fusion performs database-level validation. The tested invalid-FROM rejection does not prove every TABLE combination | No invented validation endpoint or readiness bypass |
| TABLE with SecurityEnabledFlag Y | Blocker | | The supplied FromClause explicitly uses multiple tables/views, or the preparation cannot establish a single table/view source | Require one table or view for secured TABLE. Reject an explicit multi-source join; clarify an ambiguous expression. A simple named table/view identifies the intended single source but does not prove its database validity. Use Fusion import for database-level validation; no customer SQL execution or invented metadata lookup | Customer clarification or reviewed source correction only |
| New secured definition | Required handoff | | Preparation requires the new resource name to pre-exist, treats a matching code/name as mandatory, demands completed access policies to save the definition, or claims the flag alone grants access | Accept reviewed new or existing resource-name intent. Native Fusion import validates the definition. Disclose that data-security policies and role grants are separately owned; successful flag/name readback is not access-policy verification | Remove invented prerequisite; no automatic policy creation |
| Requested new set already exists | Blocker | find_pjo_value_set | Creation would duplicate the exact code, or compatibility is assumed from the name alone | Compare the requested settings and applicable choices with verified state; return no change only when the requested outcome is already satisfied. Otherwise clarify reuse versus an explicitly requested supported change | No implicit conversion of create into update |
| Existing definition preparation | Blocker | find_pjo_value_set | Prepared data would replace unrequested settings, reuse another set's identifiers, or treat missing fields as clearing | Retain the exact target and current baseline; describe the requested delta separately and use only established native update semantics | Only verified supported changes |
| Narrowing length/range/precision or enabling uppercase/zero-fill on INDEP/DEP | Blocker | find_pjo_value_set_values | Current stored-choice evidence is incomplete, the selected-type comparison contract is unresolved, or a current value violates the proposed restriction | Check all relevant current values, not just changed or currently enabled rows. Report the conflicting identity and restriction; no truncation, rounding, padding or case conversion to force a pass. This check does not establish consumer compatibility or permission to update an otherwise immutable field | Revised customer requirement only |
| Proposed character range restriction | Blocker | | A general numeric-range rule is being applied to character values without the documented character-range condition | Oracle validation guidance requires the value-set code suffix _VALIDATE_CHAR_MINMAX for character minimum/maximum enforcement; do not rename an existing set to obtain this behavior | No implicit identity change |
| HTML-only VIEW_OBJECT or related-value relationship request | Blocker | | Request treats template membership or the supplied HTML as proof this skill supports the branch | Keep these branches outside this adoption; report the missing task-specific support and operation contract. Do not substitute TABLE, emit view/relationship rows or start a new route | Separate scoped authoring decision required |
| Multi-set preparation | Blocker | | Unresolved/conflicting sets are silently dropped from the requested import scope | Show create, change, no-change and blocked outcomes per set. Resolve blockers before an import-ready package; obtain an explicit scope revision before preparing a smaller batch | Reviewed scope revision only |
| Customer starts from scratch | Blocker | | Preparation is conditioned on having a populated customer export | Accept a current blank native task template; missing technical mappings belong to skill authoring, not the customer | Remove populated-export prerequisite |
| Supplied native package | Blocker | | Task identity, PJO scope or applicable relationships do not match | Return the exact issue; keep a valid supplied archive unchanged for Data Loader | No silent rewriting |
| Any operation | Blocker | | Request includes field assignment, flexfield deployment, transaction defaults, root deletion or an automatic DFF scan | Explain the separate owner; do not perform those actions in this task | No scope expansion |
| Every mutation handoff | Blocker | | A document upload or completed preparation is treated as execution approval | Selected core workflow owns validation, approval, execution and result handling | No duplicate PJO approval mechanism |
| Existing definition change | Blocker | find_pjo_value_set | Request converts Text to Translated text or edits an already-saved data security resource name | Explain the documented restriction; do not attempt the conversion through a different import route | No automatic replacement set |
| Ready-to-use setup export scope | Blocker | | Preparation assumes unmodified ready-to-use value sets must be exported merely because they are in scope, or infers eligibility/prohibition from seeded provenance alone | Explain Oracle's unmodified ready-to-use export exclusion. Require the actual same-task native artifact and applicable channel eligibility; do not manufacture missing rows or infer provenance/modification from a code, audit user or absence. Modified ready-to-use data is not categorically excluded by that rule; ProtectedFlag and all existing change guards still apply | No protection override or arbitrary seeded-data mutation |
| Native task package preparation | Blocker | | A CSV section is omitted or exported date/number formats are altered without contract evidence | Retain header-only unused sections and native formatting; blank template remains valid | Only evidenced native preparation |
| Pipe-upload or additional-column request | Blocker | | A pipe file or fields documented only for Upload Value Set Values are presented as native PJO FSM content without a verified same-task mapping | Explain the distinct channel. Keep the requested fields in the issue report; do not append guessed headers, silently drop data or switch to ESS/SOAP/REST writes to bypass the native contract. Bulk FSM preparation still uses one native task ZIP for the reviewed batch | Separate channel and field-contract authoring required |
| Custom DFF attribute writes on value records | Blocker | | A request writes custom DFF segment values using the current native PJO contract, or substitutes SummaryFlag/FlexValueAttribute columns for DFF fields | Preserve the requirement and identify the missing target flexfield/context/segment-to-native mapping and operation/readback evidence. Configuration and deployment belong to the owning flexfield task. Ordinary value-set use by DFF/EFF segments remains distinct and does not acquire this write dependency | No guessed serialization or automatic alternate write route |
| Native preparation readiness | Blocker | inspect_pjo_native_template | Requirements, native field rules, parent/child links or preview findings are incomplete, or a COA sample is treated as the PJO package contract | Use the exact PJO artifact and show the readiness details defined in ora_error_handling.md before the core handoff; sample data must not become customer setup | No fabricated import-ready artifact |
| Definition change affects a consuming flexfield | Required handoff | | Consumer deployment is represented as completed by this value-set task | Report that affected flexfields need redeployment through their owning task; the UI Usages view can identify consumers, but no automatic scan is implemented here | No deployment in this task |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_pjo_conditional_reference | New parent and dependent/subset child in the same native package | Captured proposed identities/member associations and applicable profile/order findings; proposed state distinguished from live state | ora_reference_lookups.md |
| resolve_pjo_controlling_set | Subset preparation using an existing Independent parent | Complete current parent/member state and settings required by the bounded native contract | ora_reference_lookups.md |
| resolve_pjo_module | Definition or choice operations | Verified owning module within supported PJO scope | ora_reference_lookups.md |
| find_pjo_value_set | Identity, duplicate/conflict or no-change decision | Exact current definition or verified absence | ora_reference_lookups.md |
| find_pjo_value_set_values | Choice operation or choice-level no-change decision | Current eligible choice state and exact identity | ora_reference_lookups.md |
| inspect_pjo_native_template | Native preparation readiness | Exact PJO artifact, structure and relationship findings | ora_reference_lookups.md |

## Capability Handoff

| Selected intent | Handoff result |
|---|---|
| Review or supported existing-choice maintenance | core.fusion-api.apps-common.value-sets with selected environment, exact returned set/choice identity and requested delta; core owns its write approval |
| Definition preparation | Reviewed proposal and, only when mappings are complete, native same-task FSM package for core.data-loader |
| Explicit supplied-package import | Exact native artifact, task identity, selected target and PJO validation findings for core.data-loader; its Task Hook/approval workflow remains authoritative |
| Export or template | shared.setup-export.task-level-export with this exact task and requested data/template selection |
| Verified identical state | No-change result with evidence; no mutation handoff |
| Called by Data Loader Task Hook | Return ordered task-rule findings for the unchanged final archive from verified Data Loader preflight |
