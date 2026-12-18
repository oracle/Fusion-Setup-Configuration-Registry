# Standard Cost Collection Flexfield Reference Lookups

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_standard_cost_collection_baseline | Every current-state inspection, difference plan and independent configuration comparison | Exact target, ApplicationId, DescriptiveFlexfieldCode and applicable ContextCode/SegmentCode/SegmentLabelCode/ValidatorCode | Fresh completed PJC_PROJECT_STANDARD_COST_COLLECTION_DESCRIPTIVE_FLEXFIELD data export through shared.setup-export.task-level-export; inspect FND_APP_DESCRIPTIVE_FLEXFIELD.csv and applicable native children using the manifest's Native ZIP Inspection procedure | Parent/child keys and requested/preserved fields; exact task/target/process/archive integrity | Require one root 10036 / PROJECTS_STD_COST_COLLECTION and unambiguous branch-qualified child keys. Positive exported rows establish current configuration, not ProtectedFlag or a complete hidden inventory | Exact current baseline and exported-scope assignments. Existing-row operation eligibility is resolved separately by resolve_standard_cost_collection_existing_slot; new allocation retains its additional registration gate | Failed/incomplete export or conflicting keyed rows blocks. A missing row is unknown, not free storage. A completed header-only export can mean Edited-state export ineligibility: diagnose deployment prerequisite, do not infer missing registration |
| resolve_standard_cost_collection_existing_slot | Business request configures an unused existing user-defined field, or updates/views a named existing customer field | Exact fresh baseline from find_standard_cost_collection_baseline, requested existing context, business name/choices and explicit field presence | The same completed original export; execute Existing Slot Eligibility below with ordinary read-only zip/csv tools. No additional API, UI or historical fixture is selected | Exact parent/context/segment, current allocation/identifier/order, labels, flags, optional settings, value-set code and all exported same-context/global assignments | Apply the constrained existing-row procedure below. Return only a unique exact named customer field or a verified unused existing user-defined placeholder. Do not allocate an absent column or assert hidden protection flags | Selected stable native identity/current values, evidence hash/process, operation_scope existing_user_defined_update, exported-scope uniqueness, retained-allocation evidence and explicit protection_flags not_exposed. Value-set compatibility is separately verified | No positive row, ambiguous name/key/allocation, seeded/non-user-defined field, customized disabled placeholder, changed allocation/key/order or unsupported branch blocks. New allocation needs a separate supported registration source; this resolver never substitutes for it |
| find_standard_cost_collection_value_set | A selected segment uses a value set and its current compatibility has not been verified | Exact ValueSetCode from the independently resolved existing row or business request; configured target | GET /fscmRestApi/resources/11.13.18.05/valueSets through Manage Project Costing Value Sets and core.fusion-api.apps-common.value-sets, using the core REST client's q=ValueSetCode='<exact code>' query and complete relevant paging | Exact identity/code, validation type, value data type/subtype, maximum length and applicable bounds/values; ownership/protection fields if returned | Require one exact complete compatible match. The unused optional text placeholder branch requires FORMAT/VARCHAR2/TEXT. A named existing customer field may retain another supported character validation type, including INDEPENDENT or TABLE, after its owning conditional compatibility/reference checks; do not replace it with FORMAT or reject a label/help/no-op request merely for that type. Value-set protection does not establish flexfield protection | Current value-set identity, compatibility and provenance, not a newly created reference or guessed code | Zero/ambiguous/incomplete/inaccessible/incompatible results block only the dependent change. Never invent a value set or use another field's assignment as live definition proof |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Freshness and integrity | Run Book obtains current task-bound artifacts through the declared export owner. Require matching target/task/mode, completed receipt, complete members and current hashes; re-export independently after an authorized change. Historical fixtures are examples only. |
| Registration/storage, value sets and deployment | Invoke resolve_standard_cost_collection_existing_slot for a constrained existing-user-row update: preserve its already allocated storage and registration. A full hidden inventory is not an applicable prerequisite for that operation, and no such coverage is claimed. New rows, changed columns and registration changes still require separate target-verifiable registration/availability evidence. Invoke find_standard_cost_collection_value_set for current compatibility; use the common DFF API only for its selected deployment/status branch. No UI lookup is selected. |
| No-op | Compare all requested fields and preserved current state; an unreadable state or unresolved dependency takes precedence over a no-op. |
| User-defined slot selection | Run the explicit Existing Slot Eligibility procedure. An already allocated unused placeholder is updated in place; it is not a free column for insertion. Missing rows and a disabled customized business field cannot be treated as unused. Hidden rows remain outside asserted coverage and are preserved by the native update/omission contract, never deleted or reconstructed. |
| Local native inspection | Follow Native ZIP Inspection Within This Skill in the task manifest for PJC_PROJECT_STANDARD_COST_COLLECTION_DESCRIPTIVE_FLEXFIELD and exact 10036 / PROJECTS_STD_COST_COLLECTION. Return branch-keyed current rows and assignments with receipt/hash binding; no added core helper or external request. |
| Read-only scope | Do not invoke import, deployment, publishing, SQL writes or reference creation from this lookup. |

## Existing Slot Eligibility

This is an operation-scoped FSCR preflight resolver, not a claim that export
membership exposes protection flags. Its product authority is the current
[26D additional-segment contract](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/define-an-additional-segment-in-the-cost-collection-flexfield.html):
configure and enable an existing user-defined attribute row; use character
storage and preserve seeded attributes. Its current-state authority is the
fresh, completed, exact-task export, never source seed values or UI readback.

1. Apply the manifest's archive/receipt binding, integrity and exact-parent
   joins. Resolve the business phrase Project Costing or Project Costing
   context to the documented PJC: All / PJC_All context, then require that
   exact row in the current export; the source mapping is not proof that it
   currently exists or is enabled. For other supplied context names/codes,
   match the current Name or exact code and require one result; clarify
   ambiguous business terms rather than guessing. Include every exported
   ordinary segment in that context and the parent's global assignments for
   collision checks. Unresolved links or duplicate context keys block.
2. For an unused-field request, consider only positive ordinary rows whose
   SegmentCode and ColumnName are the same USER_DEF_ATTRIBUTE followed by a
   positive integer. Require EnabledFlag N; Name equal to that native code;
   Prompt and ShortPrompt equal to User Defined followed by that integer;
   RequiredFlag, ReadOnlyFlag and BIEnabledFlag N; TEXT_BOX with positive
   width; and no description, help text, default/derivation, range, checkbox,
   UOM, BI label, display height or nonempty unsupported metadata. A blank or
   existing SegmentIdentifier is retained, never generated for an update.
   Verify the retained text value set through its named resolver. These are
   conservative unused-placeholder eligibility conditions, not universal
   defaults inferred for new records. A differing disabled row is occupied
   or unresolved, not free. Select the lowest positive existing sequence,
   breaking a tie by native code only after uniqueness checks; retain why.
3. For a named existing customer-field update/no-op, match the requested name
   exactly to one positive user-defined row in the resolved context. Do not
   apply unused-placeholder conditions to a known customer field. Preserve
   its existing ordinary settings unless expressly changed and validate each
   requested change and dependent reference normally. Never select a seeded
   project/task/expenditure field through this branch.
4. Require unchanged application/flexfield/context/SegmentCode, ColumnName,
   SegmentIdentifier and sequence for this resolver's update. Check current
   exported context/global keys, allocations and requested label conflicts.
   Same-column reuse in another context alone is not a duplicate. Return
   pending/unresolved for an absent row, new storage allocation, identifier or
   order change, global/discriminator/registration branch or ambiguous match;
   those requests need their own verified branch, not this evidence shortcut.
5. Return the exact selected row and relevant preserved projection, lookup
   provenance, matched business reference and operation_scope
   existing_user_defined_update. Record registration_change=false,
   new_allocation=false, hidden_inventory_claimed=false and protection_flags
   not_exposed. The required evidence is positive current supported-row
   identity and retained allocation, not fabricated ProtectedFlag=N. Fusion's
   effective protection/authorization and metadata validation still apply
   through Data Loader/import/deployment; any actual rejection is retained
   without route substitution or retry. Do not request a separate full
   protected/excluded-row inventory to perform this constrained update.

For a genuinely absent/new row, none of these checks proves an available
registered column or that an omitted protected row is absent. Keep that branch
blocked until a separately documented target-verifiable source supplies its
missing registration/protection/availability evidence. A scoped existing-row
update does not certify root-registration creation or full-system inventory.

## Export Eligibility Diagnosis

[26D migration eligibility](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/how-flexfields-work-with-oracle-application-cloud-architecture.html)
requires Deployed or Deployed to Sandbox. Save persists metadata but can leave
Edited state. Inspect the completed data-export receipt, downloaded rows and
matching process log when available. Keep the process ID, effective criteria,
archive hash and row counts. A template with no rows is expected.

For a completed data export with no exact parent, qualify its definition
status using only the exact parent query in the sibling
[PJC Definition Read Procedure](../../manage-project-costing-descriptive-flexfields/ora-resource/ora_reference_lookups.md#pjc-definition-read-procedure).
Bind it to application 10036 and code PROJECTS_STD_COST_COLLECTION. Use the
existing public REST client after its target describe confirms the lookup.
Read the status from the matching definition only when the target returns it.
This does not select the sibling's child lookups or its preparation workflow.

- For a verified Edited definition, report the export eligibility issue. If
  the saved configuration is already verified, use the existing separately
  approved targeted deployment workflow and obtain a fresh data export after
  terminal deployment.
- For a verified Deployed or Deployed to Sandbox definition, report an export
  selection discrepancy and retain the bound evidence for FSM investigation.
- If the definition status is unavailable, report it as unresolved. A
  deployment-job response with no submitted request does not establish the
  current definition status.

A definition read cannot resolve a missing segment or replace the native
baseline. Do not deploy unknown current configuration to obtain an export.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SCCF.BASELINE | decision | 2 | reference_lookup | resolved->SCCF.DEFAULTS;unresolved->SCCF.ISSUES | SCCF.INPUT | stop | Resolve current state with find_standard_cost_collection_baseline; when a completed data export omits the parent apply Export Eligibility Diagnosis. For an existing user-defined change with a resolved baseline, run resolve_standard_cost_collection_existing_slot and its applicable value-set resolver. Retain operation-scoped evidence and every inapplicable branch reason |
