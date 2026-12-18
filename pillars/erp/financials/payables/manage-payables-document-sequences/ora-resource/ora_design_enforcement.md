# Payables Document Sequence Design Enforcement

Apply the model, package and lookup contracts documented in this skill. A field
without a default does not create a new blocker. Evaluate concrete schema,
reference, policy and field-specific operation failures independently.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Capability and scope | Accept only operations with a qualified route and authorized scope. |
| 2 | Current-state comparison | Distinguish a new definition, an equivalent existing setup and a non-equivalent collision. |
| 3 | Update preservation | Apply immutable-field and omitted-versus-clear rules. |
| 4 | Assignment compatibility | Check full scope, creation method and effective intervals using the verified conflict contract. |
| 5 | Return rule results | Return the findings to the invoking validator/runbook; no setup write occurs in this graph. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any requested operation | Blocking | resolve_payables_sequence_contract | Selected operation lacks exact native schema, write access, validated Core binding or independent result verification | Use this skill's selected FSM task-code contract, including native Ledger/Legal Entity A/G/M creation with or without assignments. Keep generic/BU patterns within their existing scope and fields | No automatic route substitution |
| New Ledger/Legal Entity definition with or without assignments | Blocking | resolve_payables_sequence_contract | Candidate uses another scope's task/service/members, adds DeterminantType, fabricates generated IDs, supplies an existing-parent-only carrier instead of full create fields, or includes unrequested assignments | Use the native create contract and target-confirmed schema. Without assignments keep a header-only child CSV; with assignments retain full new-parent fields and exact child references. Native service selection establishes the parent determinant | Rebuild the native candidate and preview again; no scope or numbering Type substitution |
| Requested assignments on new Ledger/Legal Entity definitions | Blocking | find_payables_sequence_state | Any proposed child conflicts with current applicable assignments or another proposed child, the parent name collides with existing configuration, or a parent/application/category/determinant reference is unresolved | Apply the existing exact-name and overlap rules to the complete baseline and all candidate children before preview. Validate numeric target determinant IDs for comparison and native selectors for payloads; distinguish a proposed parent from a missing existing parent | Correct the proposed candidate only under user intent; do not overwrite or end-date existing setup |
| Explicit BU-scoped definition creation | Blocking | resolve_payables_sequence_contract | Candidate selects the generic Payables task/service, coerces the requested numbering Type, relies on an added DeterminantType column, or departs from the native BU create contract | Select ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU with DocSeqBUWS and the native BU members for Automatic A, Gapless G and Manual M. Definition-only creation requires no assignment or specific BU identity solely for the definition. Retain type-specific references/defaults, scoped collision checks, Core preview/approval and BU readback | Rebuild through the native BU route and obtain approval for that exact candidate; no generic fallback, Type conversion or prior waiver reuse |
| Qualifying an FSM CSV assignment write | Blocking | find_payables_sequence_state | Candidate lacks complete applicable current assignments or the overlap predicate reports a conflict | Apply the documented overlap predicate before submission. The seed-data path can skip entity overlap validation; do not rely on the importer to reject conflicts | No bypass of conflict prevalidation or automatic repair |
| Selecting an export by determinant scope | Blocking | resolve_payables_sequence_export_objects | The selected task does not map to the object for a requested determinant scope | Return the missing scope to the project router for selection of the appropriate shared export task | No automatic cross-task submission |
| Scoped inventory or configuration decision | Blocking | find_payables_sequence_state | A required supported task/object is missing, target/application scope or filters are unresolved, relevant definition data is incomplete, or required assignment evidence is missing | Mark the affected decision partial and name its coverage. Apply Scoped Uniqueness and Reporting; absent enterprise/seed-set columns alone are a disclosed assurance limit | No absence decision from missing rows in an incomplete supported scope |
| Same-name definition or repeated request | Blocking | find_payables_sequence_state | A same-name definition is found without verified equivalence and explicit reuse/update intent, or the required scoped collision search cannot complete | Check exact Name across applicable applications and determinant scopes in qualified target exports. The database indexes include EnterpriseId and seed-set context, but these are not required CSV inputs or an additional export-scoped proof gate. ApplicationId and determinant type do not separate the database uniqueness key | No silent replacement, implicit upsert or duplicate creation |
| Updating an existing initial value | Blocking | find_payables_sequence_state | Request changes the initial value of an already-defined sequence | Reject ordinary reseeding; a separately qualified new-definition design requires its own intent | No |
| Changing numbering type | Blocking | find_payables_sequence_state | Sequence is in use, or usage cannot be established | Do not switch the type of a used sequence; evaluate any unused-sequence change only through the verified contract | No automatic conversion |
| Maintenance with omitted or explicit-clear inputs | Blocking | resolve_payables_sequence_contract | Clear-versus-preserve semantics are unknown or an unsupported field is changed | Preserve omitted values and unrelated records. Generic/BU assignment EndDate supports blank-to-date, date changes and explicit date-to-blank maintenance under its separate contract; an omitted header preserves the value | Only a verified minimal update |
| Definition or assignment effective interval | Blocking | resolve_payables_sequence_contract | The effective EndDate is populated and precedes the effective StartDate, including the preserved StartDate on assignment maintenance | Apply the accepted entity comparison EndDate >= StartDate. A null EndDate is allowed and has no default; evaluate an explicit assignment clear as an open-ended interval and reject a reversed interval without changing either date | No automatic date change |
| New or changed assignment | Blocking | find_payables_sequence_state | The accepted fnd_seqnum.validate_assignment_internal predicate finds a conflicting current or proposed assignment | Compare application and category across sequences in the verified enterprise context. Methods intersect when equal or either is null. Compare equal numeric determinant values with NVL(parent determinant type, LEDGER) on both sides; the both-null determinant branch requires the existing parent type to be null. Exclude the same assignment ID only for maintenance, never to skip two proposed children. Truncate candidate dates and apply the exact inclusive/open-ended overlap predicate below | No guessed truncation, gap insertion or replacement |
| Determinant policy mismatch | Blocking | read_payables_ledger_policy | Requested ledger/legal-entity scope conflicts with the current sequencing policy | Return the mismatch to the owning ledger-options workflow; do not relax enforcement to make the request pass | No policy mutation here |
| Manual numbering or both-method request | Blocking | resolve_payables_enabled_code | Requested code or operation-specific null behavior conflicts with the qualified task contract | Preserve Manual reference conditions and Both as model null. Shared included-empty representation is known; qualify requested field behavior separately | No invented method default |
| Audit or transaction-date-validation change | Blocking | resolve_payables_sequence_contract | Writable field or verification method is unknown, or sequence auditing is conflated with configuration-change auditing | Qualify the selected setting independently from ledger chronology and application audit policy; require saved-state evidence from the selected loader path | Only a separately verified requested setting |
| Delete, reset, reseed, annual rollover, category creation or localization configuration | Blocking | resolve_payables_sequence_contract | No supported contract exists within this task's scope | Return unsupported or route the separate requested objective through its owning workflow | No scope expansion |
| Nonproduction-to-production migration | Blocking | find_payables_sequence_state | Source/target identities or releases are ambiguous, package contract differs, selected rows are unbounded, or target references/current-state coverage are missing | Require a target baseline and explicit field-level migration intent; independently resolve target references and compare each selected row | No blanket replay of the source ZIP |
| Migration create/no-op/update decision | Blocking | find_payables_sequence_state | Same-name target row differs, an intended child key selects a different row, or equivalence is unverified | Reuse only verified equivalent state; route a supported minimal update through the matching FSM task contract in this skill or return conflict | No silent replacement or duplicate creation |
| Nonblank determinant package | Blocking | resolve_payables_sequence_contract | Selected Ledger/Legal/BU task code, service or members conflict with the native package, or Core rejects its actual project binding | Use the matching FSM code and explicit contract in this skill with shared/Core services. Keep archive identity separate from Run Book association; report an actual binding failure without relabeling metadata | No separate owning-skill requirement or fabricated task context |
| Sequence counters and operational state | Blocking | resolve_payables_sequence_contract | Migration is being treated as transfer of the last-used number, reset, reseed or automatic rollback | This setup migration does not qualify operational counter transfer; ordinary InitialValue changes remain prohibited | No number allocation, counter copy or implicit reseed |
| Production authorization | Blocking | resolve_payables_sequence_contract | Only source export, prevalidation override, earlier nonproduction approval or an unbound plan is available | Require target-bound Core Data Loader preview and its contextual approval. Changed target, data or rule source requires a fresh evaluated preview | No inherited cross-environment approval |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_payables_sequence_export_objects | Selecting an export or evaluating determinant coverage | Verified task/object pairs for every requested determinant scope and source time | ora_reference_lookups.md |
| resolve_payables_sequence_contract | Operation, field and scope qualification | Exact selected FSM task/package/service, shared transport, accepted model rules, task-specific audit and generic service entry/transform qualification | ora_reference_lookups.md |
| find_payables_sequence_state | Scoped collision, change, overlap and saved-state comparison | Qualified source and target exports across required supported scopes; assignment/selector evidence when applicable; field-level readback and baseline preservation; separate unrestricted-assurance disclosure | ora_reference_lookups.md |
| read_payables_ledger_policy | Applicable consumer policy and determinant compatibility | Fresh target owning-ledger policy, verified association and consumer eligibility | ora_reference_lookups.md |
| resolve_payables_enabled_code | Numbering Type or a nonblank assignment method | Current enabled/effective lookup code and field-specific meaning | ora_reference_lookups.md |

## Scoped Uniqueness and Reporting

Evaluate package validation against the supported target export/API scope.
For a new definition, search exact Name across applicable applications and
application-level, Ledger, Legal Entity and Business Unit definition exports.
Retain task/object identities, target, snapshot times, filters, row counts and
hashes. Payables-only coverage cannot establish cross-application absence.
Do not discard non-Payables rows from the collision search. A generic-task-only
export request remains that scope; report the broader collision check pending
and obtain export approval before adding tasks.

| Evidence | Scoped validation result | Unrestricted uniqueness assurance |
|---|---|---|
| Required supported definition exports are qualified and complete for their declared scope; no exact-name match; other applicable package/reference checks pass | PASS, explicitly scoped to those target snapshots | NOT ASSESSED unless separately established |
| Required task/object or application coverage is missing; data is stale, truncated or filtered away from the required search; access is known to exclude required records; or target/schema is unresolved | BLOCKED for the affected check | Not established |
| An exact-name match exists without verified equivalence and explicitly authorized reuse/update intent | FAIL for the proposed create; report the match without overwriting it | Do not infer a different enterprise or seed set to dismiss the match |

EnterpriseId and ORA_SEED_SET1/ORA_SEED_SET2 belong to the underlying database
uniqueness context. Their absence from a supported native export is not itself
evidence of incomplete visibility and must not become an extra package field,
user-input requirement, database-query prerequisite or automatic validation
blocker. Record that the result does not prove uniqueness across unexposed
enterprise/seed-set contexts. A separately requested unrestricted uniqueness
audit still needs authoritative coverage evidence and has its own result.

A scoped PASS is not import authorization or proof of insertion. In an import
preview, disclose the evidence scope and any unassessed visibility: FSM can
match an existing row by Name rather than insert it, so do not promise that a
hidden collision will necessarily be rejected. Retain the exact Core preview
approval, known-collision and overlap blockers, and independent saved-state and
baseline verification. Package-only work stops before upload or submission.

## Operation Qualification

| Operation | Authoring status | Evidence still required |
|---|---|---|
| Inspect generic task export | Shared export route and native generic package schema | Verify current target, requested scope and package metadata; report subset coverage |
| Inspect ledger/legal-entity definitions and assignments | Task/object mapping, typed schema and parent/category join contracts available | Require current package scope, freshness, enterprise association and complete coverage for the requested decision |
| Inspect business-unit definitions and assignments | Task/object mapping, typed schema and canonical BU-name binding available | Require fresh target package, unique BU name-to-ID match, consumer applicability and complete relevant coverage |
| Create generic application-level definition | Use the generic Automatic definition-only package with optional audit and system history fields omitted | Require current target schema, identities, access, collision coverage and approval for every candidate; verify saved values. This generic contract does not set a BU determinant. Other numbering variants or explicit audit settings need their applicable operation evidence; the qualified pattern is not production certification |
| Create BU-scoped definition | Use the native BU definition-only contract for Automatic A, Gapless G and Manual M: ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU, DocSeqBUWS, native BU parent and header-only child | Require current target BU schema, Payables application/module references, enabled/effective selected Type and type-specific field rules, scoped collision coverage, privileges and actual Core binding; use exact preview/approval and fresh BU readback. No assignment is needed solely to establish BU scope. Maintenance, combined creation and transaction behavior remain separate contracts |
| Create Ledger/Legal Entity definition without assignments | Use the native Ledger/Legal Entity A/G/M create contract and a header-only native child member | Resolve target schema, application/module, enabled Type and scoped name collisions. Resolve a supplied ledger/legal-entity reference, but require no specific determinant identity or category solely for definition creation. Preserve native scope metadata; use Core validation and preview before any import, then exact-task independent readback with one new definition and zero added assignments |
| Create Ledger/Legal Entity definition with assignments | Use the same native A/G/M create contract with full parent fields and the explicitly requested children linked by qualified parent Name and matching ApplicationId | Resolve each category, determinant and supplied method independently of parent Type. Validate current and candidate-to-candidate conflicts including open-ended intervals and nullable/Both methods. Do not require an existing parent ID. Require Core validation/approval for an import and exact-task parent/child readback, generated DbSequenceName and baseline comparison; reconcile partial outcomes before any retry |
| Create assignment | Application-level, Business Unit, Ledger and Legal Entity scopes support Manual M and Automatic A assignment methods. The candidate pattern uses an existing Automatic definition with EndDate omitted. Application-level uses DocSeqWS and an included empty DeterminantValue. The existing generic/BU Both-method pattern uses populated dates. | Use the selected route's parent reference and determinant field, resolve the category and supplied method, check overlaps including open-ended intervals, and verify exactly one additional child. Preserve omitted EndDate by excluding its header. Application-level uses the both-null determinant branch with blank existing parent type; do not replace null with zero or a ledger identity. Apply the [supported scope/method contract](ora_reference_lookups.md#supported-assignment-scopes-and-methods); do not require proof of runtime voucher consumption to establish setup-authoring support. See [generic writes](ora_reference_lookups.md#generic-payables-writes), [BU writes](ora_reference_lookups.md#business-unit-writes) and the [assignment contract](ora_reference_lookups.md#manual-or-automatic-assignment-with-enddate-omitted). |
| Update definition | On the existing generic/BU routes, set an empty EndDate. The generic route also supports clearing a populated EndDate and setting or clearing AuditTableName. New Ledger/Legal Entity create support does not extend maintenance. | Limit the parent row to the matched identity and requested field, use a header-only child CSV, and verify the field and preserved assignments. Qualify other fields and scope-specific clears separately. |
| Maintain or end-date assignment | On the generic or BU route with an existing Automatic parent, set a blank EndDate, change a populated date, or explicitly clear a populated date while retaining the existing child key and method | Apply the Assignment EndDate Maintenance contract in ora_reference_lookups.md. Resolve exactly one existing child, check the full resulting interval for overlaps, and verify its date or empty exported EndDate, stable child count and preserved parent/other rows. Changed keys and Ledger/Legal Entity maintenance remain outside this contract. |
| Change established initial value or used numbering type | Prohibited by common product guidance | Do not implement as an ordinary update |
| Delete, reseed, reset or annual rollover | No supported contract in this skill | Return unsupported or route the separately requested objective to an explicitly qualified workflow |
| Category, ledger policy or localization maintenance | Separate task responsibility | Selected owning workflow and explicit scope |

## Accepted Assignment Overlap Predicate

The assignment rule above uses fnd_seqnum.validate_assignment_internal. With
candidate dates S = trunc(StartDate), E = trunc(EndDate), and an existing row's
dates A.StartDate/A.EndDate, a matching application/category/method/determinant
conflicts when any of the following source conditions is true:

```text
(E is null and A.EndDate is null)
or (E is null and S <= A.EndDate)
or (S >= A.StartDate and S <= NVL(A.EndDate, E))
or (E >= A.StartDate and E <= NVL(A.EndDate, E))
or (S <= A.StartDate and E >= NVL(A.EndDate, E + 1 day))
```

Preserve SQL null-comparison behavior when applying this reference. Equal
boundary dates conflict. This is a candidate check against already retrieved
data, not permission to call PL/SQL or consume a sequence number.

## Defaults and Product Context

The source-backed creation defaults are owned by
[ora_defaulting_rules.md](ora_defaulting_rules.md). Apply only its listed
defaults to omitted new-definition inputs; never to an update or supplied value.
When the source defines no default, leave optional input absent or request a
missing required value. Do not make missing default documentation a blocker,
invent today's date or a method, or convert absence into an explicit clear.

The [26D common guidelines](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/guidelines-for-managing-document-sequences.html)
support the initial-value and used-type restrictions.
[26D Payables guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/faipp/document-sequencing-in-payables.html)
identifies ledger/legal-entity determinants and Payables sequence auditing.
The [26D numbering overview](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/document-sequences.html)
warns that gapless numbering can affect performance. Choosing Gapless is a
business decision requiring representative transaction-volume qualification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APDS.ENFORCE_DESIGN | decision | 40 | design_enforcement | passed->APDS.RETURN_RULE_RESULTS;blocked->APDS.DIAGNOSE | APDS.APPLY_CREATE_DEFAULTS | stop | Enforce native Ledger/Legal Entity A/G/M definition creation with zero or requested children, exact-name collision checks and current plus candidate-to-candidate assignment conflicts. Preserve native scope, full new-parent fields, generated-ID inheritance and requested method/date intent. Retain generic/BU and existing-parent operation boundaries, exact Core import approval, independent parent/child readback and baseline preservation; package-only work stops before upload |
