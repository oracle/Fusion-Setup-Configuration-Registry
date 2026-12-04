# Paying Relationship Assignment Design Enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: AR_PAY_REL_ASSIGNMENTS::AssignmentType, AR_PAY_REL_ASSIGNMENTS::TreeStructureCode, AR_PAY_REL_ASSIGNMENTS::StartDateActive, AR_PAY_REL_ASSIGNMENTS::EndDateActive, AR_PAY_REL_ASSIGNMENTS::Status -->
<!-- fscr-update-fields: AR_PAY_REL_ASSIGNMENTS::StartDateActive, AR_PAY_REL_ASSIGNMENTS::EndDateActive, AR_PAY_REL_ASSIGNMENTS::Status -->

Rules below derive from the recorded Oracle implementation and exact-task package evidence. They do not establish developer-supplied task context as an authoritative lookup source. Source identities are listed below; exact research URLs and private exports remain outside customer files. The compiler's deterministic processing route does not change the authority of these rules.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Operation and exact target | Preserve source AltKey identity and distinguish create from update |
| 2 | Reference evidence and requested values | Use owning lookup contracts and resolve requested semantic gaps without fabricated values |
| 3 | Preservation and immutable handoff | Preserve unrequested state; pass reviewed result to active Run Book/Data Loader gates |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Ordinary create/update | Error |  | Target tuple AssignmentType+TreeStructureCode unresolved or changed as a purported same-record update | Create requires absence and update one exact existing tuple; no old-key rename/physical-delete mechanism is established | No guessed identity or silent operation substitution |
| Function selection | Error | resolve_paying_relationship_function | Required eligible function cannot be established | Use source-backed label/code mapping and current target choice evidence | Only explicit resolved selection |
| Hierarchy selection | Error | resolve_customer_hierarchy_type | Required existing eligible hierarchy type cannot be established | Keep task scope to assignment; do not auto-create hierarchy/master data or choose a tree instance | Only explicit resolved selection |
| Status selection/change | Error | resolve_paying_assignment_status | Requested status/design is unresolved | Confirm explicit date/status business intent; UI setter recomputation is not established in the FSM service route | No silent status recalculation |
| Date-only update | Error |  | Unrequested Status or other baseline value changes | Preserve Status and all other unrequested fields/rows; reconcile exact requested changes against fresh export; declared service history effects require specific evidence | No blanket equivalence/preservation waiver |
| Audit input | Error |  | User attempts to change CreatedBy; CreationDate; LastUpdateLogin; LastUpdateDate; LastUpdatedBy | These service VO fields are nonupdateable history attributes; do not fabricate audit values or expose them as ordinary create/update business inputs | No |
| Extension/provenance request | Error |  | CreatedByModule or AttributeCategory/Attribute1–15 semantics unresolved for the requested operation | Preserve baseline values; disclose exact gap and use only the active governed uncertainty path where permitted; these are unresolved, not product-proven unsupported | No guessed module/context/segment |
| Bulk or mixed request | Error |  | Any row has unresolved hard input/identity, proven-invalid value, duplicate/conflicting operation or inconsistent baseline | Apply atomic preflight to the entire request before candidate generation; this is not a claim of Fusion transaction atomicity | Correct explicit user design only |
| Delete, key rename, standalone lifecycle shortcut or cleanup | Error |  | No source-backed FSM package/operation contract is established | Supported authored operations are create and update; date/status changes are ordinary supported-field updates; absence of evidence is not a claim the product prohibits other operations | No invented delete/reactivation/cleanup route |
| 26.10 live execution or incomplete callable path | Error |  | TBD — release-matched behavior/runtime qualification and relevant execution/readiness evidence remain open | Retain review-stage blocked status; no source path, adapter or registry is live authorization | No readiness success inferred from static checks |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_paying_relationship_function | Function selected/verified | Qualified AssignmentType and selection evidence | ora_reference_lookups.md |
| resolve_customer_hierarchy_type | Assignment hierarchy selected/verified | Qualified TreeStructureCode and selection evidence | ora_reference_lookups.md |
| resolve_paying_assignment_status | Status selected/changed | Qualified Status and selection evidence | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PAYREL.DESIGN | step | 50 | design_enforcement | pass->PAYREL.READY;fail->PAYREL.ERROR | PAYREL.DEFAULTS | stop | Every selected request |

## Source References

| Source ID | Source identity and reviewed scope |
|---|---|
| SRC-CS-BO-SEED | SetupBusinessObjectSD.xml; same recorded revision; task BO block5411–5496, alternate-key flags5458/5488 |
| SRC-CS-EO | PayingRelationshipAssignmentEO.xml; FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261115.2309; attributes53–446, AltKey447–460, date validator581–599 |
| SRC-CS-SERVICE-VO | Service PayingRelationshipAssignmentVO.xml; same recorded revision; EntityUsage50–52, exported attributes53–244, AltKey245–250 |
| SRC-CS-EO-IMPL | PayingRelationshipAssignmentEOImpl.java; same recorded revision; scalar setters and initDefaults771–782 |
| SRC-CS-AM-IMPL | PayingRelationshipServiceAMImpl.java; same recorded revision; exclusions185–189, importData228–287 |
| SRC-CS-UIVO | PayingRelationshipAssignmentUIVO.xml; same recorded revision; actual choice bindings46–99, shared EO100–103 |
| SRC-CS-UIVO-ROW | PayingRelationshipAssignmentUIVORowImpl.java; same recorded revision; date/status setters176–233 |
| SRC-FSM-PACKAGE | Exact-task template/current export evidence in authoring register; release 11.13.27.01.0; one CSV entity, 27 columns and one node. Source rows are not redistributed. |
