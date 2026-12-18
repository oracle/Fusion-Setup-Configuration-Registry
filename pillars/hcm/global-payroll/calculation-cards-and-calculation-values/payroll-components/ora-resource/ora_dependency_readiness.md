# Payroll Components Dependency Readiness

## Native HDL Authority

The delivered mutation authority is the native **Deduction Type** Data Loader
business object:

- object type: `ADF_VO`;
- archive member: `PayrollDeductionType.dat`;
- hierarchy: root `PayrollDeductionType`, then optional child
  `DeductionContextUsage`;
- metadata actions for both sections: `MERGE_DELETE`;
- date effectivity for both sections: `None`.

The separate `PayrollDeductionTypeTranslation` business object is update-only
and therefore has no Create gap. Native profiles retain this authority.
The registered `assign_reporting_establishment` and
`remove_reporting_establishment`, `set_all_tax_reporting_units` and
`update_registered_reference_display` profiles use
ADF_REST root `payrollComponentsAndComponentGroups`, with
`DeductionContextUsageRest` and `DeductionReportUseRest` children, through
core/data-loader. It updates the existing parent, including an HDL-created
record, without recreation or source-key migration. Removal deletes only the
selected DeductionReportUseRest association and never changes parent mode. The final All-mode profile updates only the parent after assignment cleanup. Explicit replacement and return-to-All orchestrate these profiles with separate approvals and readbacks. Metadata availability alone
never authorizes an unlisted action, a direct REST write, or FSM CSV import.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Operation and environment | Select read-only discovery or one supported write profile, plus one configured environment alias without credentials in operation state. |
| 2 | Legislative scope | Resolve one exact LDG business name with its internal ID and legislation code. |
| 3 | Component target | Resolve one Component Group for Parent Create, or one exact existing parent for any component/reference read or maintenance operation. For Parent Component Group Update, also resolve the distinct target Component Group in the parent's legislation. |
| 4 | Reference-specific choices | Resolve the child journey and context for Reference Create, Display in Overview Update, Delete, or create-or-update reference intent. |
| 5 | Duplicate or current-target state | For Create, complete pagination and prove zero exact duplicates. For maintenance, capture one exact current parent or child snapshot. Only native Reference Update/Delete requires task-owned source keys; update_registered_reference_display uses fresh scoped child identity and its registered PATCH contract, with no native receipt. Registered TRU removal uses fresh scoped business keys. For ensure_reference_c, classify the row as absent, already satisfied, eligible for native or registered Display in Overview Update, or blocked because Sequence differs. |
| 6 | Source owner | For a native child Create, including an ensure_reference_c intent classified as absent, require one explicitly selected active Fusion source owner; the fresh operation source ID is allocated later by the defaults node. |
| 7 | Registered TRU operation | Resolve complete assignments and parent/reference/group/element preservation state. Resolve requested TRU labels for assignment, removal or replacement; All-mode cleanup derives existing targets from current assignments and does not ask for new TRU choices. Resolve add-versus-replace ambiguity before preparation; do not request native source keys. |
| 8 | Destructive safeguards | Before TRU removal select one association, disclose removal and retained state, then require separate core approval; no disposable-parent or native source-key gates apply. Before Reference Delete require one exact current child and the selected native receipt or registered DELETE contract, full preservation capture and separate destructive approval. Before Parent Delete require agreeing task-owned Parent Create provenance, explicit disposable declaration, and complete zero counts for references, reporting-unit assignments, and related elements. |

For a compound request, normalize all requested outcomes first and immediately
run the permitted read-only classification for each portion. Complete and
reconcile a required native rename first, then refresh the parent. A selected
assign_reporting_establishment packet may include the requested missing
Calculation Factor Reference. A replacement workflow instead retains reference
work separately while preparing only its next TRU stage. Exact desired state
produces no write. Other reference maintenance
remains separate; disclose any blocked portion before approval without losing
independent supported work.

After task data normalization, core captures and normally validates the source.
Task Hook consumes those captured records or native source bytes in the same
live session. Only after task validation and core approval does core serialize
structured records to DAT/ZIP in memory, or package/preserve native inputs.
No preapproval generated archive, persisted approval, or reread source is a
dependency. These core lifecycle steps are not performed by
`PCOMP.RESOLVE_DEPENDENCIES`.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PCOMP-DEP-001 | Environment alias and classification | Yes | Every request | Verify | Configured project environment and explicit production/nonproduction classification | verify_environment_alias | Prevents cross-environment state reuse and binds the operation to the authenticated configured target without hostname inference | Select the intended configured environment by alias | environmentAlias, environmentFingerprint, environmentClassification, nonProductionVerified |
| PCOMP-DEP-002 | Legislative Data Group | Yes | Any supported write or scoped component/reference read | Lookup | Current Fusion LDG LOV | find_legislative_data_group | Establishes legislative scope and internal foreign keys | Select an LDG by business name | LegislativeDataGroupId, LegislativeDataGroupName, LegislationCode |
| PCOMP-DEP-003 | Component Group | Yes | Parent Create or Parent Component Group Update | Lookup | Current Fusion DeductionGroupRestVO rows | find_component_group | Supplies the required parent foreign key or target group foreign key | Select a Component Group by name | ComponentGroupName, DeductionGroupId |
| PCOMP-DEP-004 | Parent duplicate state | Yes | Parent Create | Verify | Fully paginated component discovery in the selected LDG | find_payroll_component | Create requires an unused Deduction Code in the LDG | Use a code with zero exact matches | parentDuplicateCount, duplicateCheckedAt |
| PCOMP-DEP-005 | Existing Payroll Component | Yes | Read-only review or any maintenance operation | Lookup | Current component discovery plus exact item; reference operations additionally use the registered expanded or direct child-collection GET | find_payroll_component | Binds every operation to one exact current parent and captures the operation-specific unchanged facts | Select a component by code or current name | DeductionTypeId, DeductionCode, DeductionName, DisplaySequence, UseAllTaxUnits, parentItemUrl, optional parentSelfLink and referenceCollectionLink, referenceReadRoute, LegislativeDataGroupId, currentValues |
| PCOMP-DEP-006 | Reference journey | Yes | Reference Create, ensure_reference_c, Reference Display in Overview Update, or Reference Delete | Lookup | Task-supported business journeys | map_reference_journey | Derives the native usage code without exposing it | Select Wage Basis Rule Reference or Calculation Factor Reference | ReferenceJourney, UsageType |
| PCOMP-DEP-007 | Reference context | Yes | Reference Create, ensure_reference_c, Reference Display in Overview Update, or Reference Delete | Lookup | Current scoped ContextUsageRestVO rows | find_reference_context | Supplies the required child context foreign key | Select a context by display name | DisplayContextName, ContextId |
| PCOMP-DEP-008 | Child current state | Yes | Reference Create, ensure_reference_c, Reference Display in Overview Update, or Reference Delete | Verify | Fully paginated current child collection joined to context labels | find_reference_children | Prevents duplicate business keys and selects exactly one current business target; Sequence is not part of the documented child user key | Reuse the requested business reference and resolve absent, exact, supported display update, or blocked identity change | referenceIntentDisposition, childDuplicateCount, duplicateCheckedAt, matchingChild |
| PCOMP-DEP-009 | Active source owner | Yes | Native Reference Child Create, or ensure_reference_c only after classification selects a separate native create_reference_c | Lookup | Current HRC_SOURCE_SYSTEM_OWNER common-lookup codes through core Apps Common Lookups | resolve_active_source_owner | Supplies the proved child source-key owner without hardcoding a tenant value | Select one active owner by business meaning or code | SourceOwnerName, SourceSystemOwner |
| PCOMP-DEP-010 | Deferred lifecycle field change | Yes | Reference Sequence Update, combined-field Update, or another unlisted in-place mutation | Blocked | Current supported-write allowlist | | The requested field combination lacks a promoted exact packet and read-back contract | Record the requested operation for future development; an identity-changing child request may be proposed only as separately approved delete then create | routeBlocker |
| PCOMP-DEP-011 | Missing native capability | Yes | Translation Create or Calculation Card reference | Blocked | Delivered native hierarchy and field set | | The delivered native contract lacks the required action, discriminator, or field | Report UNSUPPORTED and do not substitute a REST write | routeBlocker |
| PCOMP-DEP-012 | Parent delete safeguards | Yes | Parent Delete | Verify | Current exact parent, its agreeing successful task-owned Parent Create receipt, complete expanded dependency collections, and the user's explicit disposable declaration | verify_disposable_parent | Restricts permanent deletion to a component this task created and can prove disposable and dependency-free | Confirm only after the owned component is identified and zero dependencies are shown | parentCreateReceiptRef, referenceCount, reportingUnitAssignmentCount, relatedElementCount, disposableDeclaration |
| PCOMP-DEP-013 | Managed child source-key provenance | Yes | Native update_reference_display_in_overview or native delete_reference only | Verify | Successful task-owned Reference Create receipt for the same environment, parent, LDG, context, journey, and current child | resolve_owned_child_source_key | The proved child maintenance packets require a source key that product REST does not establish for arbitrary existing rows | Do not request or display the source key; if none exists, route a display change to update_registered_reference_display; Delete selects delete_registered_reference with its separate registered contract | retainedSourceSystemOwner, retainedSourceSystemId, sourceKeyReceiptRef |
| PCOMP-DEP-015 | Target reporting establishment | Yes | User-selected assignment, removal or replacement targets; not a new selection for All-mode cleanup | Lookup | Current scoped Fusion TRU LOV | find_tax_reporting_unit | Supplies exact selected association targets; existing cleanup targets and their disclosure labels come from complete current assignments | Ask only for unresolved business labels; an explicit All request needs no new TRU choice | TaxReportingUnitName, TaxUnitId |
| PCOMP-DEP-016 | Current reporting assignments | Yes | Registered TRU stages, registered reference-update preservation and replacement/All orchestration | Verify | Completely paginated current child rows | find_reporting_unit_assignments | Distinguishes missing assignment, satisfied state, duplicate data and ambiguity about preserving other units | Confirm retention of other units only when the request is ambiguous | reportingUnitAssignments, assignmentMatchCount, assignmentCollectionComplete |
| PCOMP-DEP-017 | Registered preservation state | Yes | Registered TRU stages, update_registered_reference_display and replacement/All orchestration | Verify | Current parent, reference, reporting-unit, related-element and current-group reads | find_registered_preservation_state | Proves unrelated business configuration is preserved without requiring fixture-specific counts | No additional business input; incomplete evidence blocks preparation | registeredBeforeState, collectionCompleteness |
| PCOMP-DEP-018 | Registered removal contract | Yes | remove_reporting_establishment | Verify | Core-captured source, current metadata/template and independent current target | verify_registered_removal_contract | Prevents wrong-target or mixed-packet deletion | Correct incompatible registration before approval; never ask for IDs | registeredRemovalContractVerified, registeredExpectedRows |
| PCOMP-DEP-019 | Final All-mode contract | Yes | set_all_tax_reporting_units | Verify | Current root metadata/template and complete zero-assignment state | verify_registered_all_contract | Validates only the final mode change after cleanup; no cascade inference | No new business input; resolve the existing parent internally | registeredAllContractVerified, registeredExpectedRows |
| PCOMP-DEP-020 | Registered reference display-update contract | Yes | update_registered_reference_display | Verify | Current registered root/child metadata, template, PATCH/updateability and key/payload configuration; fresh exact child and complete preservation state | verify_registered_reference_update_contract | Enables maintenance of UI/native/registered-created references without source-owner assumptions | Ask only unresolved business choices; missing publication evidence goes to the BO owner, not an ID/source-key question for the user | registeredReferenceUpdateContractVerified, registeredExpectedRows, registeredBeforeState |
| PCOMP-DEP-014 | Non-date-effective lifecycle request | Yes | End Date | Blocked | Delivered Deduction Type date-effectivity metadata | | Both parent and reference sections are non-date-effective, so there is no end-date operation | Report NOT_APPLICABLE, prepare no write, and never substitute Delete | routeDisposition |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| READY | All mandatory dependencies are exact, current, and source-backed | Yes for reads or preparation of one supported write plan; no write yet |
| NEEDS_INPUT | A user-owned business choice or free-form value is missing | Read-only lookup or collection only |
| NOT_FOUND | A required exact scoped target lookup returns zero rows | No, except zero exact rows is READY for an explicit Create duplicate check or the ensure_reference_c Create branch |
| AMBIGUOUS | More than one exact scoped target remains | No; show business-facing distinctions and require selection |
| CONFLICT | A Create duplicate check finds one or more exact matches | No |
| STALE_PLAN | A selected row, link, template, duplicate proof, archive, or internal Task Hook preview is no longer current | Read-only refresh only; invalidate approval |
| CATALOG_MISMATCH | Current metadata conflicts with the declared contract | No; retain sanitized evidence and stop |
| ALREADY_SATISFIED | One current row already has the requested business state | No write or approval; report the satisfied portion and continue the compound queue |
| NOT_APPLICABLE | The requested lifecycle concept does not apply to the non-date-effective object | No write or approval; explain the object model and do not substitute another operation |
| UNSUPPORTED | The request needs a capability absent from both declared task routes | No |
| PCOMP_HDL_ROUTE_FROZEN | The mutation is outside the current supported-write allowlist | No |
| READY_FOR_CONFIRMATION | Task Hook checks pass for the active session's exact captured source and intended packet | No write here; return the result to the core/data-loader approval lifecycle |

## Staged Workflow Readiness

Before the first stage, retain the explicit desired business set or All intent
and a complete before-state. Before each later stage, require the preceding
load's complete diagnostics and exact REST reconciliation, then fresh scoped
discovery agreeing with that verified after-state. Resolve every business label
again; never carry resolved keys across approval units. Use
advance_reporting_transition to enforce this boundary; missing evidence is
CONTRACT_INCOMPLETE and unexpected changes are STALE_PLAN. A failed, unknown or
unreconciled write stops the queue. A new intent requires a new plan, not reuse
of a prior approval.

## Write Command Isolation

- A new `create_parent` or `create_reference` command is never a resume, retry,
  clone, or continuation of an earlier Create.
- Do not reuse LDGs, component groups, parent IDs, context IDs, links, source
  keys, payloads, fingerprints, approvals, or receipts from another operation.
- Prior receipts may be consulted only for duplicate detection or read-only
  reconciliation of that identified operation.
- Native parent and child writes are separate dependency graphs and approval units. The registered assignment profile has one dependency graph and approval covering exactly its requested mode/association/optional reference deltas. Removal and registered reference display update each have their own child-only approval unit.
- A new native parent or child Update/Delete command never reuses a prior target
  snapshot, source identity, archive, approval, or receipt and contains no
  other field or row change.
- A compound request may reuse LDG, component, reference, and requested display
  values exactly as the user supplied them. It never reuses the resolved IDs,
  links, source identity, immutable archive, approval, or receipt of another
  queued operation.
- Unsupported and already-satisfied portions leave the supported queue intact.
  A failed or outcome-unknown write stops later mutation until the user receives
  the failure classification and the immediate safe next action.

Retain complete registered pre-change business state in the calling task's live
runtime across core submission and later readback, independently of core's
submission session. Do not persist payloads or approval snapshots. If the state
is lost, report observed effects and the preservation gap; never reconstruct
before from after or claim full reconciliation. Fresh reads cannot recreate
lost pre-change evidence.

## Invalidation Rules

| Changed Value | Invalidate |
|---|---|
| Environment alias | All session-bound reads, IDs, links, metadata, internal preview, approval, and receipts from the other environment |
| LDG | Legislation, groups, components, contexts, duplicate evidence, and internal preview |
| Component Group or parent | Target IDs, registered reference-read routes, child links, duplicate evidence, internal preview, and approval |
| Existing component code, LDG, current name, display sequence, or requested new value | Parent maintenance snapshot, archive, fingerprint, and approval |
| Reference journey or context | Child packet, duplicate evidence, fingerprint, and approval |
| Sequence or Display in Overview | Child packet, fingerprint, and approval; the documented child business key is unchanged |
| Current child source identity | Child Update/Delete packet, fingerprint, and approval |
| Parent Create provenance, any dependency collection, or disposable declaration | Parent Delete packet, fingerprint, and approval |
| Requested TRU, assignment intent, current assignment set or current mode | Registered delta rows, preservation expectations, internal preview and approval |
| Template, archive bytes, or resolved reference | Fingerprint and approval |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCOMP.RESOLVE_DEPENDENCIES | decision | 4 | resolve_dependency | ready->PCOMP.RESOLVE_REFERENCES;blocked->PCOMP.HANDLE_ERROR | PCOMP.VALIDATE_INPUT | stop | Input validation succeeds |

## Registered Reference Delete Readiness

| Dependency | Required For | Resolver | Blocking Condition |
|---|---|---|---|
| Exact current child and complete preservation state | delete_registered_reference | find_reference_children | Absent target is NOT_FOUND; duplicates, wrong scope, conflicting aliases or incomplete collections are CATALOG_MISMATCH |
| Current registered child-item DELETE contract | delete_registered_reference | verify_registered_reference_delete_contract | Missing current registered hierarchy/key-role metadata, item DELETE and its published body contract, or exact template blocks preparation and approval; a native receipt is not required |

Core retains ownership of environment authorization, immutable preview,
operation-specific destructive approval, dispatch and loader diagnostics.

Registered reference Delete has no data/tenant/environment allowlist,
creation-origin, fixed child-count, parent mode or group-cardinality gate.
Its complete snapshots follow current metadata rather than a fixture layout;
optional values are preserved. Other operations retain their own readiness rules.
