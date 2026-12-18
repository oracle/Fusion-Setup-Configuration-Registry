# Payroll Components Design Enforcement

## Minimum Release Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Minimum-release eligibility is checked by PCOMP.CHECK_RELEASE | Blocker | find_target_environment_release | Current releaseVersion is missing, malformed, unverified for the exact target, or lower than 11.13.27.01.0 | Compare the five numeric components as an integer tuple against (11, 13, 27, 1, 0), inclusively; never compare version strings lexicographically. A lower release is unavailable; unknown or invalid evidence is blocked. Stop at PCOMP.RELEASE_BLOCKED before task input validation, calculation-card or reference reads, metadata, sample generation, export, preparation, preview, approval, or import. No waiver, alternate route, or registry-readiness override may bypass eligibility. | No |

## Minimum Release Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Every task operation before task-specific reads or artifacts | Verified current target releaseVersion and target identity | ora_reference_lookups.md |

## Current Authority

Task-owned product REST is GET-only. Core Data Loader is the only mutation
executor. Native profiles remain available; the additional published ADF_REST
`assign_reporting_establishment` profile is promoted for the exact existing-
parent mode PATCH and missing-child POST deltas in `ora_input_validation.md`.
The separate remove_reporting_establishment profile permits one child-only
DELETE through the registered BO, not a parent mutation.
No direct product REST mutation, FSM CSV import, date-effective operation or
unlisted packet is authorized. Do not infer child maintenance/source-key support
from a successful registered child Create.

The additional update_registered_reference_display profile explicitly permits
one existing-reference NavigationUse PATCH through that registered BO after
its own current key, method, payload and preservation gates pass. The task route
is ready, with both display directions live-reconciled as recorded below.
Offline tests and compilation do not substitute for a new operation's live checks.

## Reconciled Native Contract

The current live Deduction Type registry entry and UCM template confirm this
primary hierarchy. Task validation must refresh the same metadata before every
prepared write; this recorded shape is not a substitute for that operation-local
check.

| Section | Parent | Integration object | Supported actions | Date effectivity | Integration keys |
|---|---|---|---|---|---|
| PayrollDeductionType | None | PayrollDeductionType | Create, update and delete (MERGE_DELETE) | None | Surrogate ID DeductionTypeId; business user key DeductionCode + LegislativeDataGroupName; group foreign-key alternative DeductionGroupCode; optional source key and GUID |
| DeductionContextUsage | PayrollDeductionType | DeductionContextUsage | Create, update and delete (MERGE_DELETE) | None | Surrogate ID DedContextUsageId; parent surrogate DeductionTypeId; business user key DeductionCode + LegislativeDataGroupName + ContextCode + UsageType; optional source key and GUID |

The live UCM template preserves these exact field orders before the standard
`SourceRefTableName` and `SourceRef001` through `SourceRef010` tail:

- `PayrollDeductionType`: `DeductionTypeId`, `DeductionCode`, `DeductionName`,
  `LegislativeDataGroupId`, `DeductionGroupId`, `DisplaySequence`,
  `UseAllTaxUnits`, `LegislativeDataGroupName`, `DeductionGroupCode`, `GUID`,
  `SourceSystemOwner`, `SourceSystemId`.
- `DeductionContextUsage`: `DedContextUsageId`, `ContextId`, `Sequence`,
  `DeductionTypeId`, `UsageType`, `NavigationUse`,
  `LegislativeDataGroupId`, `DeductionCode`, `LegislativeDataGroupName`,
  `ContextCode`, `GUID`, `SourceSystemOwner`, `SourceSystemId`.

`MERGE_DELETE` proves only that the loader recognizes the record verbs. It does
not prove an operation-specific minimal field set, targeting method, business
result, or safe reconciliation. Historical successful loads are migration
evidence only. A lifecycle operation remains blocked until its exact packet and
current read-back contract are promoted into this task-owned allowlist.

## Capability Matrix

| Capability | QA Status | Boundary |
|---|---|---|
| Search and read | Ready | Product REST GET using business labels, operation-local verified internal IDs, and the registered expanded or direct reference-read routes |
| Parent Payroll Component Create | Ready | One PayrollDeductionType MERGE, zero child rows, all tax reporting units |
| Wage Basis Rule Reference Create | Ready | One child-only DeductionContextUsage MERGE with UsageType T and a Fusion-selected source owner; load and exact read-back directly proved |
| Calculation Factor Reference Create | Ready | One child-only DeductionContextUsage MERGE with UsageType C and a Fusion-selected source owner; successful load and exact product REST read-back directly proved |
| Calculation Factor Reference create-or-update intent | Ready within the narrow contract | Zero matches routes to Create; one equal row needs no write; one row with equal Sequence and different Display in Overview routes to the native or registered display update under its respective contract; a Sequence difference remains frozen |
| Parent Display Sequence Update | Ready | One minimal PayrollDeductionType MERGE keyed by DeductionCode plus LDG changes only DisplaySequence; successful load and exact read-back directly proved |
| Parent Name Update | Ready | One minimal PayrollDeductionType MERGE keyed by DeductionCode plus LDG, containing only the new DeductionName beyond the key, completed successfully and exact product REST read-back proved the new name while unchanged parent facts remained intact |
| Parent Component Group Update | Ready | One minimal PayrollDeductionType MERGE keyed by DeductionCode plus LDG changes only DeductionGroupId after exact target-group resolution; successful load and exact product REST read-back proved the resolved target group while name, sequence, all-tax-units behavior, and dependency counts remained unchanged |
| Correct | Ready for the supported in-place fields | Parent and child are non-date-effective, so a request to correct Component Name, parent Display Sequence, parent Component Group, or reference Display in Overview uses the same in-place MERGE contract and creates no new version |
| Parent Delete | Ready for a task-owned disposable parent | One parent-only DELETE is allowed only when an agreeing successful task-owned Parent Create receipt, explicit disposable declaration, and complete zero counts for references, reporting-unit assignments, and related elements all exist; exact scoped absence read-back directly proved |
| Reference Display in Overview Update | Ready | Native source-key MERGE remains available. update_registered_reference_display uses one child-only registered PATCH on fresh REST identity and current metadata; both display directions loaded and fully reconciled with the same child identity and preserved unrelated state. No native receipt or creation-origin gate |
| Reference Sequence Update | Frozen | Sequence is present in live metadata but is outside the proved in-place child Update packet |
| Reference identity change | Explicit delete-and-create only | Context, journey, or sequence is never silently changed in place; offer a separately approved Reference Delete and, after exact absence reconciliation, a separately approved Reference Create |
| Reference Delete | Ready through native or registered routes | Native delete_reference retains its owned source-key contract. delete_registered_reference selects one exact current child without a native receipt, validates current published metadata, and requires separate destructive approval plus exact absence and full preservation read-back. A controlled registered Create followed by registered Delete completed with one loaded line, zero failures, complete zero-error diagnostics and exact target absence while all unrelated state remained unchanged; every new operation still requires fresh metadata, target and preservation checks |
| Translation Create | Not applicable | The separate translation object is update-only |
| Calculation Card Reference Create | Unsupported | The native child template has no calculation-component reference field |
| Specific tax reporting unit assignment | Ready through registered BO | Existing-parent UseAllTaxUnits=false PATCH plus missing DeductionReportUseRest POST; may include a requested missing Calculation Factor Reference POST. Preserve existing assignments; no native association discriminator is claimed |
| Remove one TRU association | Ready through registered BO | One child-only DELETE; preserve parent mode and every unrelated record. No fixture-specific values, counts or source-key ownership gate |
| Exclusive TRU replacement | Ready as staged orchestration | Add missing desired units before removing extras, one separately approved and reconciled packet at a time; final exact set and Specific ones mode required |
| Return to All tax reporting units | Ready as staged orchestration | Remove explicit associations individually, then separately approve the parent-only true/PATCH; verify All mode, zero assignments and full preservation |
| End Date | Not applicable | Both delivered sections are non-date-effective and expose no effective-date boundary to end-date |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Normalize and classify route | Normalize a compound request into business operations and approval units, disclose blocked portions, and continue only with read or an exact supported Create, Update, or Delete profile. |
| 2 | Resolve business references | Reuse supplied business labels, then independently resolve the environment, LDG, group or exact current parent, context, duplicate or current-target state, and any route-specific Source System Owner or target TRU through declared resolvers for each queued approval unit. |
| 3 | Apply defaults | Derive only declared Create values; apply no field defaults to Update or Delete. Retain current child source identity only for native maintenance; registered display update uses fresh REST identity. |
| 4 | Core source-validation boundary | Core captures and normally validates source records or native source bytes in the active session before Task Hook. Do not require a generated DAT/ZIP, persist a copy or reread sources. This task does not serialize, upload or initiate the load. |
| 5 | Task contract validation | Validate those captured records or native bytes against the selected native or registered BO's current metadata, template, exact headers, field allowlist, values, and row counts through PCOMP.VALIDATE_NATIVE_CONTRACT or PCOMP.VALIDATE_REGISTERED_CONTRACT, selected explicitly by the profile. Registered removal selects verify_registered_removal_contract; the final All-mode packet selects verify_registered_all_contract. Registered display update selects verify_registered_reference_update_contract; registered reference Delete selects verify_registered_reference_delete_contract. None uses the additive validator. Orchestration validates only its next stage. |
| 6 | Design gate | Evaluate every task-specific blocker using the current resolver and contract-validation evidence. |
| 7 | Approval handoff | Return the Task Hook result to core/data-loader; core owns its internal preview, immutable envelope, authoritative report, and either same-request explicit auto-approval or later contextual approval. |
| 8 | Governed dispatch | After approval, core verifies the retained in-memory plan and preview integrity, then generates DAT/ZIP from validated structured records in memory or packages/preserves native sources. The same session owns upload and initiation; no persisted artifact or second submission process is required. |
| 9 | Later verification | After accepted initiation, use the core status workflow only when status or verification is explicitly requested; bind the later task read-back to that same request. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any requested write | Blocker | verify_environment_alias | The target environment is missing, mismatched, or cannot be verified | Select and authenticate the intended configured environment | Yes |
| Parent Create | Blocker | find_payroll_component | Fully paginated duplicate proof is missing or finds an exact Deduction Code plus LDG match | Refresh discovery or use a new business code | Yes |
| Reference Child Create | Blocker | find_payroll_component | The parent is absent, ambiguous, stale, disagrees with the selected code or LDG, or neither registered reference-read route can be established | Select one exact current parent by business code or name and refresh the registered route | Yes |
| Reference Child Create | Blocker | find_reference_children | Duplicate pagination is incomplete or an exact parent plus LDG plus context plus journey business-key row exists | Refresh the collection or select a different business combination | Yes |
| Native Reference Child Create | Blocker | resolve_active_source_owner | An active effective nonreserved owner was not explicitly selected, became inactive, or no longer resolves exactly | Select one current Source System Owner by Fusion meaning or code and rebuild validation | Yes |
| ensure_reference_c | Blocker | find_reference_children | The current child collection is incomplete, has multiple exact business-key rows, or cannot distinguish absent, exact, supported display update, and blocked identity change | Refresh the complete collection and classify only from current business state | Yes |
| Parent field Update or Correct | Blocker | find_payroll_component | The parent is absent, ambiguous, stale, the requested supported field already equals current state, or the packet combines fields | Select one exact current component and submit one changed supported field per archive | Yes |
| Native update_reference_display_in_overview | Blocker | resolve_owned_child_source_key | The exact child is absent, nonunique, stale, has a different Sequence, lacks agreeing task-owned source-key provenance, or the requested display value already equals current state | Refresh the exact child and its owned Create receipt; change only Display in Overview | Yes |
| Native delete_reference | Blocker | resolve_owned_child_source_key | The exact child is absent, nonunique, stale, or lacks agreeing task-owned source-key provenance | Refresh and select one exact business-facing reference with an owned successful Create receipt | Yes |
| Parent Delete | Blocker | verify_disposable_parent | The parent lacks agreeing successful task-owned Create provenance, is not explicitly declared disposable, any dependency count is nonzero, or complete current dependency evidence is missing | Do not delete; use a task-owned disposable component with zero dependencies or resolve the dependencies first | Yes |
| Compound request | Blocker | | One archive mixes native and registered sections, includes rename in the registered assignment packet, or combines writes outside the explicit registered profile | Reconcile native rename first, then prepare the registered assignment and optional missing reference in one fresh approval unit; other operations remain separate | Yes |
| Every native supported write | Blocker | verify_native_hdl_contract | The core-captured records or native source, current metadata, template, headers, rows, fields, or normal validation evidence differs from the task contract | Rebuild through core/data-loader and rerun Task Hook validation; never broaden the allowlist automatically | Yes |
| Reference Sequence Update, combined-field Update, or another unlisted lifecycle mutation | Blocker | | The request is outside the exact supported-write allowlist | Return PCOMP_HDL_ROUTE_FROZEN and record it as future work; identity-changing child edits may be proposed only as separately approved delete then create | No |
| Calculation Card reference or translation Create | Blocker | | The delivered native contract lacks the required action, discriminator, or field | Return UNSUPPORTED and use no mutation fallback; in a compound request block only the affected portion and continue independent supported operations | No |
| End Date | Blocker | | Both delivered sections are non-date-effective and expose no effective-date boundary | Return NOT_APPLICABLE, prepare no write, and never substitute Delete | No |

## Registered Assignment Design Rules

The 2026-10-21 controlled proof loaded three rows and read back the requested
specific-TRU mode, one new association and one new Calculation Factor Reference.
The prior rename was already satisfied. This promotes the recorded operation
shapes, not fixture names, IDs, an environment alias, or fixed child counts.
Validate current metadata and retain independent parent-name maintenance.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| assign_reporting_establishment | Blocker | verify_registered_component_contract | Published root/children, selected writable fields, parent/FK resolution, generated IDs or exact template contract is absent or incompatible | Report the registration gap; never fall back to direct REST or fabricate keys | Yes |
| Registered assignment current-state classification | Blocker | find_reporting_unit_assignments | Duplicate target assignment, incomplete collection, wrong scope, or unresolved add-versus-replace intent when other units exist | Resolve intent before TRU preview or declaring that portion satisfied, even if the requested unit already exists. With no other units, do not invent an intent question. A retain or replace answer selects business effect only; every required load still uses core approval | Yes |
| Registered optional reference Create | Blocker | find_reference_children | More than one target reference, or any matching reference would be POSTed again | Omit exact matches; route changed existing references to their separate supported maintenance contract | Yes |
| Registered additive packet | Blocker | find_registered_preservation_state | Expected deltas would alter unrelated parent fields or existing children, preservation evidence is incomplete, or a forced no-op row is present | Rebuild only required rows; retain full business-state comparison and no-op detection | Yes |
| Registered child later maintenance | Blocker | find_reference_children | A native maintenance request assumes a registered Create receipt supplied native source keys | Use update_registered_reference_display for a display change after current registered preflight; never invent native keys. Delete selects delete_registered_reference with its separate current registered DELETE contract | No |

## Registered Reference Display Update Design Rules

Two separately approved controlled loads on 2026-10-22 proved the existing
Calculation Factor Reference display change and restoration without native
source-key provenance. Each used a header-only parent section and one
DeductionContextUsageRest MERGE/PATCH row under the owner-confirmed published
registration described in ora_reference_lookups.md.

| Proof | Loader and diagnostics | Product REST reconciliation |
|---|---|---|
| Yes to No | One loaded, zero failed; data-set errors, failed lines and object-error diagnostics all complete and empty | Same reference identity, context, journey and sequence; only NavigationUse changed to false |
| No to Yes restoration | Separate fresh preparation and approval; one loaded, zero failed; the same complete diagnostic checks passed | Same reference restored to true; the original business state was restored, allowing only declared server audit/version changes |

Both operations retained independent full before/after records and passed
parent, sibling-reference, TRU-assignment, related-element and current-group
preservation checks. This evidence proves the packet and reconciliation
contract, not eligibility tied to a particular label, sequence, child count,
creation origin or environment. No proof waiver is required for this promoted
profile. Resolve current values and registration on every preparation; core
retains environment authorization and separate execution approval. This does
not promote reference identity/sequence changes or registered reference Delete.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| update_registered_reference_display | Blocker | verify_registered_reference_update_contract | Published identity/parent binding, item PATCH, NavigationUse updateability, child-key payload exclusion or captured source is missing or incompatible | Correct/confirm registration and prepare a fresh core session. Do not substitute POST, direct REST or fabricated native provenance | Yes |
| Registered reference update target | Blocker | find_reference_children | Missing or ambiguous business target, conflicting aliases, stale identity, changed context/journey/sequence or duplicate current keys | Resolve exactly one current scoped row; retain its sequence when omitted. An equal display value is a no-op, not a load | Yes |
| Registered reference update preservation | Blocker | find_registered_preservation_state | Incomplete before state, unrelated data rows/fields, or any intended change beyond NavigationUse | Keep one child-only approval unit and full preservation evidence. Do not require a disposable fixture, zero siblings or a native Create receipt | Yes |

## Registered Removal Design Rules

The 2026-10-22 corrected-registration retry loaded one DELETE with zero errors.
Fresh REST proved target absence, the retained sibling business key and the
recorded parent/dependency baseline. The full process-local before snapshot
was lost, so exhaustive scalar and sibling-identity preservation was not
re-proven. Promotion was explicitly requested with this limitation recorded;
do not relabel that historical receipt as a full preservation PASS. Later
staged replacement and All-mode cleanup proofs on 2026-10-22 did retain their
full before/after states and re-proved preservation. Those later receipts,
not a reinterpretation of the incomplete retry, support the current full-state
contract. New runs must meet the full-state check below.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| remove_reporting_establishment | Blocker | verify_registered_removal_contract | Current registration, DELETE method, scoped key contract or captured source differs from the removal input shape | Correct registration or prepare a fresh exact plan; never silently switch to direct REST or a different key | Yes |
| TRU removal target | Blocker | find_reporting_unit_assignments | Target is duplicated, assignment identities conflict or scope/pagination is incomplete | Resolve current data; an absent target is a no-op | Yes |
| Replacement or All-mode stage | Blocker | find_registered_preservation_state | Previous stage is failed, unknown, not reconciled, or fresh state differs from its verified after-state | Stop; disclose completed effects and actual remaining state. Replan with fresh approval rather than automatically retrying or rolling back | Yes |
| set_all_tax_reporting_units | Blocker | verify_registered_all_contract | Assignment cleanup is incomplete, the packet is not parent-only, or another business field would change | Complete separately approved cleanup first, then prepare the exact final mode packet | Yes |
| TRU removal preservation | Blocker | find_registered_preservation_state | Full before state or independent expected deletion is missing, or the packet changes parent, other units or references | Capture complete records; remove only the selected association and retain mode even when no explicit units remain | Yes |
| TRU removal scope | Blocker | | Consent is ambiguous between removing an association and deleting the component/establishment, or exclusive replacement/all-mode intent is inferred | Ask only the unresolved business choice; removal is separately approved | Yes |

A single DAT is one approval unit, not an atomicity or retry guarantee.
Disclose that requested parent-mode and child-association/reference effects are
in the same packet before the core approval report. A partial or uncertain
result requires per-effect readback and a fresh approved recovery plan; never
replay the complete packet or silently compensate.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_environment_alias | Every operation | environmentAlias, environmentFingerprint, environmentClassification, nonProductionVerified | ora_reference_lookups.md |
| map_reference_journey | Reference Child Create or ensure_reference_c | ReferenceJourney, UsageType | ora_reference_lookups.md |
| find_payroll_component | Parent duplicate check or any existing parent/child target selection, freshness, and reconciliation | duplicate count or exact parent, operation-specific current snapshot, registered reference-read route when references are required, and current links | ora_reference_lookups.md |
| find_reference_children | Child duplicate check, ensure_reference_c classification, child Update/Delete targeting, freshness, and reconciliation | disposition, duplicate count, exact current business state, registered collection route, and current child link | ora_reference_lookups.md |
| resolve_owned_child_source_key | Native update_reference_display_in_overview or native delete_reference only | one agreeing successful task-owned Create receipt and its internal source owner/source ID | ora_reference_lookups.md |
| find_parent_delete_dependencies | Parent Delete | complete current parent and reference, reporting-unit assignment, and related-element collections | ora_reference_lookups.md |
| verify_disposable_parent | Parent Delete | agreeing successful task-owned Parent Create receipt, explicit disposable declaration, and three zero dependency counts | ora_reference_lookups.md |
| resolve_active_source_owner | Native Reference Child Create, including ensure_reference_c only when not absorbed by a registered assignment packet | SourceOwnerName, SourceSystemOwner; SourceSystemId is derived after selection | ora_reference_lookups.md |
| verify_native_hdl_contract | Every supported native write | current hierarchy, fields, schema fingerprint, validation results | ora_reference_lookups.md |
| verify_registered_removal_contract | remove_reporting_establishment with one current target | current hierarchy, DELETE method, template, key resolution and independent expected row | ora_reference_lookups.md |
| verify_registered_reference_update_contract | update_registered_reference_display | current registered hierarchy, exact child/parent identity, PATCH/updateability, payload exclusions, template and independently expected row | ora_reference_lookups.md |
| verify_registered_reference_delete_contract | delete_registered_reference | current published child-item DELETE, registered key roles, published product body contract, template, exact expected row and complete preservation state | ora_reference_lookups.md |
| verify_registered_component_contract | assign_reporting_establishment with nonempty deltas | registered hierarchy, selected methods and fields, template fingerprint, independently expected rows and captured-source validation | ora_reference_lookups.md |
| find_tax_reporting_unit | assign_reporting_establishment or remove_reporting_establishment | exact LDG-scoped TRU business label and resolved TaxUnitId | ora_reference_lookups.md |
| find_reporting_unit_assignments | assign_reporting_establishment or remove_reporting_establishment | complete current assignments, duplicates and additive-intent classification | ora_reference_lookups.md |
| find_registered_preservation_state | Any registered packet including update_registered_reference_display preparation and later reconciliation | full parent and complete scoped reference, assignment, related-element and current-group records | ora_reference_lookups.md |

## Archive and Approval Boundary

Every native Create, Update, or Delete uses a separate archive and approval. The registered assignment profile is one explicit approval unit containing only its declared nonempty deltas. The
selected Source System Owner meaning and code may be shown only while making
the Fusion LOV choice. Keep surrogate IDs, the generated `SourceSystemId`, the
combined source-key identity, ID-bearing paths, transport payloads,
credentials, token-cache contents, and artifact digests internal. The task
binds them to the immutable envelope but does not prescribe or augment the
user-facing approval report owned by `core/data-loader`. This task performs no
proactive lookup, duplicate, source-owner, or metadata refresh at later
approval time. A known or user-declared target, reference, duplicate, template,
or byte change invalidates the plan as `STALE_PLAN` and requires fresh
validation. Otherwise, later submission performs only the artifact-integrity,
environment and Run Book context, and Task Hook envelope checks owned by core.

For a compound rename, reporting-establishment and reference request, prepare
a required native rename first under its own approval. After success and exact
readback, freshly resolve the parent. When assign_reporting_establishment is
selected, its packet may absorb only a missing Calculation Factor Reference.
For replacement, keep reference work separately queued while planning only
the next TRU stage. An already-
satisfied rename is skipped. Independent reference maintenance retains its own
route and approval. An approval for one packet never covers another.

Only upload and loader initiation are mutation stages. This task adds no
transport retries, initiation fallback, polling, or status calls; it
delegates failure handling to the current `core/data-loader` contract, which
forbids automatic upload/initiation retry. An
uncertain write is never replayed. A later explicit status request remains
bound to the original request and returns the core helper report verbatim. A
separate business-verification request after authoritative loader success may
use the task-specific product REST GET reconciliation below.

## Governed Lifecycle Handoff

Each terminal below returns successful Task Hook validation of the captured
source and intended effect to the same core session. None means mutation
success or supplies execution approval.

| Terminal | Accepted Packet |
|---|---|
| PCOMP.READY_FOR_CONFIRMATION | Native Create |
| PCOMP.READY_FOR_UPDATE_CONFIRMATION | Native Update/Correct |
| PCOMP.READY_FOR_DELETE_CONFIRMATION | Native guarded Delete |
| PCOMP.READY_FOR_REGISTERED_CONFIRMATION | Registered assignment and its requested optional reference |
| PCOMP.READY_FOR_REMOVAL_CONFIRMATION | Registered single-association removal |
| PCOMP.READY_FOR_ALL_CONFIRMATION | Registered final parent-only All-mode change |
| PCOMP.READY_FOR_REFERENCE_UPDATE_CONFIRMATION | Registered child-only Display in Overview PATCH |
| PCOMP.READY_FOR_REFERENCE_DELETE_CONFIRMATION | Registered child-only reference DELETE after current item-DELETE preflight and separate destructive approval |

Core binds the captured source, environment, mappings, task results and preview
to the live in-memory session. Its current approval contract is authoritative:
a later contextual affirmative or one of core's exact explicit same-request
bypass phrases, never an ordinary change request alone. Submit approval to the
same retained session. If the handle or session is lost, start fresh validation
and obtain fresh approval; never recover approval from a saved artifact.
The core lifecycle owns upload, initiation, and status reporting. A separate
explicit business-verification request after authoritative loader success may
invoke the reconciliation contract in `ora_error_handling.md`; its result is
never appended to a core helper report. The task registry intentionally stops
at the ready-for-confirmation boundary.

When a reconciled operation leaves another supported compound operation in the
queue, resume its read-only preflight and preparation automatically unless a
new user-owned choice is missing. Do not wait for a generic continuation
message. Core-owned approval, status, and explicit business-verification
boundaries remain stopping points and must be named as the immediate next
action.

## Execution Ownership

These task-owned `ora-resource` files own Payroll Components validation,
business-label selection, exact supported-write allowlists, Task Hook rule
results, and reconciliation expectations. Shared core capabilities own authentication,
REST transport, deterministic archive preparation, Data Loader validation,
Task Hook invocation, approval rendering, upload, initiation, later status
queries, and generic diagnostics.
The task-local `scripts/payroll_components_contract.py` helper and its offline
tests may supplement exact DAT-shape and reference-reconciliation checks. They
implement no transport or policy and cannot replace these `ora-resource`
authorities, current core validation, Task Hook, or an approval boundary.

## Staged Replacement and Return to All

These workflows are ready without a proof waiver. Their general contracts are
derived from the successful 2026-10-22 staged loads and full-state REST
reconciliation, not from fixture eligibility. Any live-validated desired set
is eligible; do not require separate proofs for each label, set size, reference
count, environment, native creation origin or combination. Core retains
environment authorization and execution approval.

| Intent / Stage | Required Behavior |
|---|---|
| Exclusive replacement | Disclose the complete desired set, units to add, units to remove and retained units. Add missing desired units first through the existing assignment packet; reconcile each load. Ensure Specific ones mode, then remove extras individually. When no additions are needed, skip them. Never PATCH TaxUnitId in place. |
| Return to All | Disclose removal of all explicit associations, then the final All-mode change. Remove one current association per approval while retaining the existing mode. If that mode is Specific ones, disclose the temporary empty specific set before removing the last row. Only after zero-row readback prepare set_all_tax_reporting_units. |
| Already All with residual explicit assignments | Explain and remove those rows separately; after complete cleanup the requested All state is satisfied, so omit the redundant parent PATCH. |
| Between stages | Keep only business intent across stages; re-resolve keys and validate current metadata. Require complete prior-stage diagnostics and full reconciliation, plus a fresh state matching the verified after-state. Prepare only the next packet; no preapproved future loads. |
| Approval and failure | Core's existing session, preview and approval remain authoritative for every packet. The high-level request is not blanket execution approval. No atomicity, cascade, automatic compensation, direct REST write or retry is implied. Stop on any failed or unknown stage and report partial progress. |
| Completion | Replacement is complete only when the exact desired assignment set remains in Specific ones mode. All is complete only when mode is All and no explicit assignments remain. Every stage must preserve unrelated business state and identities. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCOMP.CHECK_RELEASE | decision | 2 | design_enforcement | supported->PCOMP.VALIDATE_INPUT;unsupported->PCOMP.RELEASE_BLOCKED;blocked->PCOMP.RELEASE_BLOCKED | PCOMP.LOOKUP_RELEASE | stop | Every task operation; evaluate only minimum-release eligibility, not later calculation design rules |
| PCOMP.ENFORCE_DESIGN | decision | 9 | design_enforcement | compliant->PCOMP.EXECUTION_GATE;noncompliant->PCOMP.HANDLE_ERROR | PCOMP.VALIDATE_NATIVE_CONTRACT | stop | Native-contract validation succeeded; evaluate only the native profile's applicable design rules |
| PCOMP.ENFORCE_REGISTERED_DESIGN | decision | 10 | design_enforcement | compliant->PCOMP.EXECUTION_GATE;noncompliant->PCOMP.HANDLE_ERROR | PCOMP.VALIDATE_REGISTERED_CONTRACT | stop | Selected assignment/removal/All-mode/reference-display/reference-delete contract validated; enforce that profile's design rules and common approval/preservation safeguards, not native source-key or disposable-parent gates |

## Registered Reference Delete Design Rules

The delete_registered_reference task profile removes one current reference
through core/data-loader, irrespective of its creation origin. It does not
relax native delete_reference or Parent Delete safeguards. Current registered
item DELETE support must be verified for every operation; this source change
and offline suite do not claim a successful Fusion deletion.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| delete_registered_reference | Blocker | verify_registered_reference_delete_contract | Missing current child-item DELETE, exact surrogate/parent binding, published product body contract, compatible template/captured source, or complete current preservation state | Confirm current published configuration, refresh reads, and return one child-only packet to core for separate destructive approval; never use direct REST or fabricate native source keys | Yes |

Preserve all parent business fields and mode, all reporting-establishment
associations, every sibling reference including versions, related elements and
the current group. Prove both surrogate and business-key absence so deletion
followed by unintended recreation cannot pass. Only fixed audit fields and
parent server version changes are permitted; corroborate joined parent versions.
A prior successful Create or display PATCH does not prove registered DELETE.

Registered reference Delete eligibility is independent of business labels,
prior request IDs, creation origin, environment name, parent mode/group values,
reference display/sequence values and the count or layout of unrelated records.
Use the current schema and complete captured preservation state. Do not reuse
the assignment/display-update snapshot validator's fixed fields or singleton
group requirement for Delete. The declared loader packet shape and current
DELETE support remain required; arbitrary business state is preserved around it.

Public metadata is the preflight authority for registered Reference Delete:
require its explicit surrogate/parent roles, current child hierarchy and Delete
support, compatible template and matching product item primary-key/DELETE
contract. normalize_registered_reference_delete_contract derives these facts
without a private registration JSON or a prior registered Delete success.
Do not require proof of hidden loader transport before its first controlled
execution. UI/API proof supports only the product route. The approved registered
load must independently prove absence and preservation with full diagnostics;
metadata, UI proof or an initiated load alone cannot close the FSCR regression.
