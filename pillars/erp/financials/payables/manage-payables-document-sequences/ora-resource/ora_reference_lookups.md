# Payables Document Sequence Reference Lookups

Fusion is the configuration authority. Use the selected FSM task, native package
contract and target references below. Record coverage and verification in the
active project; catalog flags or export success alone do not establish complete
inventory or write readiness.

## Generic Definition-Create Contract

The qualified generic operation is an application-level, Automatic,
definition-only native FSM insert through core.data-loader, without assignment
rows. Verify saved values using a fresh exact-task populated export and compare
unrelated baseline records independently.

| Behavior | Contract | Limit |
|---|---|---|
| Generic native create package | Supported for the definition-only Automatic pattern | Does not certify assignment writes, existing-row updates, other numbering types or production |
| Audit omission | Omit the entire AuditTableName header when no audit setting is requested; an empty saved export value is permitted | Not a default, explicit blank/clear contract or proof of database SQL NULL |
| Date transport | Use yyyy/MM/dd for StartDate and compare saved readback | Other date/time variants need their applicable contract |
| Optional omission | EndDate and TableName may be omitted for this create pattern | No general clear or mixed per-row header-preservation behavior is implied |
| System history and DB sequence name | Omit WHO values and generated identities on create; inspect exported history after execution | Generic export omits DbSequenceName, so its generated value is not independently visible |

Verify target references, conflict coverage, effective access, active Run Book
binding and contextual preview approval for each request. Any accepted visibility
or readiness exception applies only to that request.

## Export Object Mapping

Validate each selected task/object pair against the target environment's BOSS relationship metadata before export.
Business-object codes are case-sensitive; only the BU and legal codes below
have the ORA_ prefix.

| Determinant Scope | Business Object | Business Object Code | Setup Task | Setup Task Code |
|---|---|---|---|---|
| Blank / application-level | Application Document Sequence | FND_APP_DOCSEQ | Manage Payables Document Sequences | AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES |
| Blank / application-level, common cross-application coverage | Application Document Sequence | FND_APP_DOCSEQ | Manage Document Sequences | FND_MANAGE_DOCUMENT_SEQUENCES |
| Ledger | Ledger Document Sequence | FND_APP_DOCSEQ_LEDGER | Manage Ledger Document Sequences | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER |
| Legal entity | Legal Entity Document Sequence | ORA_FND_APP_DOCSEQ_LEGAL | Manage Legal Document Sequences | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL |
| Business unit | Business Unit Document Sequence | ORA_FND_APP_DOCSEQ_BU | Manage Business Unit Document Sequences | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU |

`FND_MANAGE_DOCUMENT_SEQUENCES` is an additional common application-level
export, not a substitute for the Payables task or a determinant-specific task.
For a request covering all determinant scopes, export both application-level
tasks plus Ledger, Legal Entity, and Business Unit. Apply the requested
Payables application filter independently to the common-task result and report
any rows that cannot be qualified as Payables. This skill has no write contract
for the common task; use it only for inventory, coverage, collision, or
readback evidence. Category metadata is separate:
FND_MANAGE_DOCUMENT_SEQUENCE_CATEGORIES maps to FND_APP_DOCSEQ_CATEGORY.
These relationships establish object selection, not a complete record inventory
or import capability. Verify application coverage before treating a common
Ledger, Legal Entity or BU export as Payables-only.

The common application-level task, the three determinant-specific tasks and the
category reference task are conditional task dependencies recorded in
ora_dependency_readiness.md. Use
resolve_payables_sequence_export_objects to verify the selected task/object
identities. A verified Fusion
task relationship does not prove that an owning FSCR skill exists or that its
create/update workflow is qualified. Select only the scopes needed by the request;
these tasks are not children of AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES.

## Determinant FSM Task and Package Contracts

These are explicit contracts consumed by this skill. No separate Ledger,
Legal Entity or Business Unit pillar skill is required or invoked. For every
selected scope, the host uses the shared exporter and Core Data Loader, retaining
the exact native FSM identity below. The task-local registry validates the
selected request; it does not encode an execution order across FSM tasks.

| Scope | FSM task code | Definition and child CSV | Qualified parent reference | Assignment selector | Native service and scope |
|---|---|---|---|---|---|
| Application-level | AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES | FND_APP_DOCSEQ.csv and ORA_FND_APP_DOCSEQ_ASSIGNMENT.csv | FND_APP_DOCSEQ.Name | DeterminantValue | DocSeqWS; blank determinant |
| Ledger | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER | FND_APP_DOCSEQ_LEDGER.csv and ORA_FND_APP_DOCSEQ_ASSIGNMENT_LEDGER.csv | FND_APP_DOCSEQ_LEDGER.Name | DeterminantValueLedgerName | DocSeqLedgerWS; transform establishes LEDGER |
| Legal entity | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL | ORA_FND_APP_DOCSEQ_LEGAL.csv and ORA_FND_APP_DOCSEQ_LEGAL_ASSIGNMENT.csv | ORA_FND_APP_DOCSEQ_LEGAL.Name | LegalEntityIdentifier | DocSeqLegalWS; transform establishes LE |
| Business unit | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU | ORA_FND_APP_DOCSEQ_BU.csv and ORA_FND_APP_DOCSEQ_ASSIGNMENT_BU.csv | ORA_FND_APP_DOCSEQ_BU.Name | OrganizationCode | DocSeqBUWS; transform establishes BU |

Use the fresh selected-task template or populated export as the exact package
contract. Keep the exact target-confirmed member names.
The service class prefix is oracle.apps.fnd.applcore.docseq.webservice.

## Definition-Create Routing

Numbering type, determinant scope and assignment intent are independent inputs.
Use the explicitly selected determinant scope; an omitted scope is not an
application-level selection. The native BU, Ledger and Legal Entity create
routes support Automatic, Gapless and Manual numbering, subject to the target's
enabled/effective Type lookup.
Keep the selected Type unchanged. Apply type-specific input/default rules from
their owning resources; do not supply an InitialValue default for Manual.

| Numbering Type | Type Code | Determinant Scope | FSM Task Code | Service | Definition CSV | Assignment CSV | Assignment Data Rows | Requires Specific Determinant Identity for Definition Only | Readback FSM Task Code | Resolver |
|---|---|---|---|---|---|---|---|---|---|---|
| Automatic | A | Application-level | AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES | DocSeqWS | FND_APP_DOCSEQ.csv | ORA_FND_APP_DOCSEQ_ASSIGNMENT.csv | 0 | No | AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES | resolve_payables_sequence_contract |
| Automatic | A | Business unit | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU | DocSeqBUWS | ORA_FND_APP_DOCSEQ_BU.csv | ORA_FND_APP_DOCSEQ_ASSIGNMENT_BU.csv | 0 | No | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU | resolve_payables_sequence_contract |
| Gapless | G | Business unit | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU | DocSeqBUWS | ORA_FND_APP_DOCSEQ_BU.csv | ORA_FND_APP_DOCSEQ_ASSIGNMENT_BU.csv | 0 | No | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU | resolve_payables_sequence_contract |
| Manual | M | Business unit | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU | DocSeqBUWS | ORA_FND_APP_DOCSEQ_BU.csv | ORA_FND_APP_DOCSEQ_ASSIGNMENT_BU.csv | 0 | No | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU | resolve_payables_sequence_contract |
| Automatic | A | Ledger | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER | DocSeqLedgerWS | FND_APP_DOCSEQ_LEDGER.csv | ORA_FND_APP_DOCSEQ_ASSIGNMENT_LEDGER.csv | 0 or explicitly requested rows | No | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER | resolve_payables_sequence_contract |
| Gapless | G | Ledger | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER | DocSeqLedgerWS | FND_APP_DOCSEQ_LEDGER.csv | ORA_FND_APP_DOCSEQ_ASSIGNMENT_LEDGER.csv | 0 or explicitly requested rows | No | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER | resolve_payables_sequence_contract |
| Manual | M | Ledger | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER | DocSeqLedgerWS | FND_APP_DOCSEQ_LEDGER.csv | ORA_FND_APP_DOCSEQ_ASSIGNMENT_LEDGER.csv | 0 or explicitly requested rows | No | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER | resolve_payables_sequence_contract |
| Automatic | A | Legal entity | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL | DocSeqLegalWS | ORA_FND_APP_DOCSEQ_LEGAL.csv | ORA_FND_APP_DOCSEQ_LEGAL_ASSIGNMENT.csv | 0 or explicitly requested rows | No | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL | resolve_payables_sequence_contract |
| Gapless | G | Legal entity | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL | DocSeqLegalWS | ORA_FND_APP_DOCSEQ_LEGAL.csv | ORA_FND_APP_DOCSEQ_LEGAL_ASSIGNMENT.csv | 0 or explicitly requested rows | No | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL | resolve_payables_sequence_contract |
| Manual | M | Legal entity | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL | DocSeqLegalWS | ORA_FND_APP_DOCSEQ_LEGAL.csv | ORA_FND_APP_DOCSEQ_LEGAL_ASSIGNMENT.csv | 0 or explicitly requested rows | No | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL | resolve_payables_sequence_contract |

Ledger and Legal Entity rows cover definition-only creation and creation with
explicitly requested assignments under the contract below. Other rows retain
their definition-only scope. Selecting a determinant type does not select an
assignment. No row authorizes an import or extends the generic/BU combined-create
scope. Number allocation and transaction behavior remain separate.

## Ledger and Legal Entity Definition-Create Contract

This authoring extension implements the requested new-definition scope using
the existing native package, model, reference and parent-first loader contracts.
It is not evidence of a successful live import. Revalidate each candidate in
the target through the shared/Core workflow; package preparation stops before
upload or submission. Existing Ledger/Legal Entity maintenance is unchanged.

| Contract item | Required behavior | Boundary |
|---|---|---|
| Native route | Use the Ledger or Legal Entity task, service, exact CSV names and qualified parent reference from the determinant package table above. Preserve the target-confirmed ASM_SETUP_CSV_METADATA.xml and hierarchy. | Do not relabel a generic or BU archive, add DeterminantType, or treat a task/object mapping alone as target readiness. |
| Definition fields | Supply Name, target ApplicationId, target ModuleId, selected Type A/G/M, StartDate, MessageFlag and ValidateTransactionDate. Apply only the documented create defaults and type-specific InitialValue rules. Preserve supplied values, including N flags; do not default InitialValue for Manual. | Use yyyy/MM/dd for dates. No default exists for StartDate. Omit generated IDs, DbSequenceName and WHO/history columns; omit unrequested AuditTableName, EndDate and TableName columns. Requested optional fields still require their own supported field behavior. |
| No assignments | Include the native assignment CSV with its target headers and zero data rows. The selected service establishes LEDGER or LE on the new parent independently of assignment presence. | Do not require a category, assignment method/dates or specific ledger/legal-entity identity solely for a definition. A supplied identity is reference context: resolve it, but do not insert it into the definition CSV or create a child. |
| With assignments | Include the full new-definition row, not the Name/ApplicationId-only carrier used for existing-parent assignments. Each requested child carries the scope-qualified parent Name, agreeing ApplicationId, resolved CategoryCode, resolved native determinant selector and its own StartDate. | Ledger children use DeterminantValueLedgerName with the resolved ledger Name. Legal Entity children use LegalEntityIdentifier, not display name or numeric ID. Shared parent-first loading supplies the generated DocSequenceId; do not fabricate it. |
| Assignment method and dates | Assignment MethodCode is independent of definition Type, including when the new parent is G or M. Validate supplied M/A codes by their assignment meaning. Explicit Both uses an included empty MethodCode; omission remains omission with no invented method default. Include supplied EndDate in yyyy/MM/dd; omit the entire EndDate column when absent and evaluate an open-ended interval. | Apply the existing nullable field/model and CSV transport rules; separate packages when row-level omission/null intent cannot share headers. Do not infer a method from numbering Type or clear an existing row through this create contract. |
| Candidate identity and relationships | Resolve target application/module and enabled Type. Resolve category and determinant for each child. Parent linkage uses Name with agreeing application context; child identity uses the generated parent ID plus the existing AltKey fields. | For a new parent use its proposed unique Name as the package reference; do not require an already-existing parent ID or bypass the exact-name collision check. A name collision is not authorized reuse/update. |
| Baseline and conflicts | Obtain approved fresh definitions across the supported collision-search scope. When children are requested also obtain the applicable current assignments and category evidence, resolve numeric determinant IDs for comparison, and apply the design overlap predicate. | Check proposed children against current rows across sequences and against each other before preview. Native name/identifier selectors are payload values; numeric IDs are comparison context. Policy/association checks apply only when required by the selected consumer/operation. |
| Core handoff | Pass the immutable native package with the actual project Run Book association and task sequence to core.data-loader for task-rule evaluation and exact preview/approval before import. | Preserve distinct Run Book association and archive task/service identities. A binding error is a concrete blocker, not permission to change metadata. Package-only requests do not upload or initiate an import. |
| Independent result | After an authorized import and status/error retrieval, obtain approval for a fresh populated export of the same native task. Compare every supplied/defaulted definition value, the selected scope, generated DbSequenceName and every requested child selector, category, application, method and date. | Require exactly one new matching definition per requested parent and exactly the requested added children; zero added children for definition-only. Compare the unrelated baseline. A successful process alone is unverified. Report parent/child partial results separately and reconcile before any retry. |

The create contract does not authorize definition updates, reseeding, scope
changes, assignment maintenance, explicit audit changes or transaction-number
allocation. Existing generic and BU operation boundaries remain unchanged.

### Explicit Export and Import Instructions

| Operation | Instruction | Required check |
|---|---|---|
| Export current setup | Follow [FSM export approval](../SKILL.md#fsm-export-approval) before starting any data, template, reference or verification export. Submit only the user-approved tasks through shared.setup-export.task-level-export with the selected FSM TaskCode, mode, profile and project export destination | Verify CSV support, native task/service, application/enterprise scope, status, member counts and coverage; a template is not data |
| Obtain template | Use that shared service's template mode for the same selected code and environment | Preserve original metadata and schemas; never synthesize task/service names or rename member files |
| Prepare definitions | Use required model fields and only documented new-definition defaults; omit generated identities and WHO values for new rows | Verify target ApplicationId/ModuleId and requested field behavior; shared model evidence does not certify every scope's insertion |
| Prepare assignments | Include the selected scope's qualified parent Name and matching parent carrier, agreeing ApplicationId, category, start date and verified determinant selector; application-level uses an included empty DeterminantValue | Resolve numeric target determinant only for nonblank scopes; application-level retains null determinant context, not zero or a borrowed ledger/LE/BU ID |
| Match existing rows | Use the NameKey/AltKey and shared parent-first behavior below | Reject ambiguous parent matches, selected-row application mismatch, changed insert-only keys and overlap; no implicit replacement |
| Import | Give the native FSM ZIP to core.data-loader with the actual active project task context and sequence; evaluate this Payables skill's captured-source rules | Native metadata retains the selected FSM task/service; Run Book task code is association metadata, not permission to relabel that package. If Core rejects the combination, report that concrete contract/binding gap rather than substituting another skill or bypass |
| Approve and submit | Use the retained Core session's exact preview and later contextual approval | Capture source/target, selected code, effective values, exceptions and retained-state intent; no approval reuse after target/data/rule changes |
| Monitor and verify | Use Core status/errors and applicable FSM ProcessLog, then a fresh populated export of the same selected code | Compare every requested parent/child field and unchanged baseline. No successful-job-only persistence claim or automatic retry |

The determinant-specific source contracts resolve parent NameKey by Name and
child AltKey by DocSequenceId, ApplicationId, CategoryCode, numeric determinant,
MethodCode including null, and StartDate. Include a matching parent carrier for
children. A new parent is loaded first and its generated ID is inherited by its
children. A changed child key can select another row rather than update the
intended row. The parent/assignment matching contract also applies to the generic loaders; it does not establish every field-specific write behavior.

Ledger names, legal-entity identifiers and canonical BU names are business
selectors, not portable numeric IDs. Resolve them independently in the target.
Do not add DeterminantType to CSV, rename members, transplant another task's
service metadata, or combine these objects under the generic Payables task.
Definition-only means no child data rows, not a different determinant scope.

## Parent and Assignment Matching Contract

Use these parent/child identity and shared-loading contracts. Preserve enterprise
and application context independently of alternative-key matching.

| Stage | Contract | Required candidate behavior |
|---|---|---|
| CSV parent carrier | Shared CSVXmlTransform resolves a child qualified parent Name against a parent row in the same native package | Include FND_APP_DOCSEQ.Name and its matching generic parent carrier even for assignments to an existing definition; keep application context consistent |
| Generic definition identity | SD_ALT_KEY_NAME_DocumentSequencesLoader is NameKey; its surrogate is DocumentSequencesLoader.DocSequenceId. DocumentSequencesEO.NameKey contains Name alone | Match parent Name in the qualified target export scope; ApplicationId is required context rather than an extra merge-key component. Disclose unexposed enterprise/seed-set assurance under Scoped Uniqueness and Reporting |
| Generic assignment identity | SD_ALT_KEY_NAME_DocSequenceAssignmentsLoader is AltKey; its surrogate is DocSequenceAssignmentsLoader.DocSequenceAssignmentId | Preserve DocSequenceId, ApplicationId, CategoryCode, numeric DeterminantValue, MethodCode including null and StartDate when identifying an existing child |
| Parent-child relationship | Generic DocumentSequencesLoaderVOToDocSequenceAssignmentsLoaderVO joins DocSequenceId; stored foreign key also includes enterprise context | Carry the qualified parent Name in CSV, not a fabricated numeric ID; check enterprise context independently |
| Insert versus existing row | Shared SurrogateMapper resolves the alternative key; SDBC4JDataHandler uses the resolved primary key. One alternative-key match reuses its ID, no match follows insertion, and multiple matches fail | Reconcile collisions before import; an existing match does not authorize changes to insert-only fields or guarantee every supplied attribute is updated |
| New parent and child | Shared SDDataHandler loads the parent first; insertion returns its generated ID and InheritanceMapper supplies that ID to the nested child | A native package can express both creates; compare saved parent and child independently after approved execution |

The generic/BU definition-only create contracts do not qualify combined creation.
Ledger/Legal Entity combined creation uses the explicit contract above; it does
not qualify updates or explicit audit/clear behavior. Target access, candidate eligibility, conflict
coverage and independent verification remain per-request gates.

## Generic Payables Writes

For an existing Automatic, application-level Payables definition, use the native `AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES` package and `DocSeqWS`. Preserve the task metadata and compare a fresh populated export with the pre-import baseline.

| Operation | Native CSV input | Saved-state check |
|---|---|---|
| Create an assignment | In FND_APP_DOCSEQ.csv, identify the existing parent with only Name and ApplicationId. In ORA_FND_APP_DOCSEQ_ASSIGNMENT.csv, supply FND_APP_DOCSEQ.Name, the matching ApplicationId, resolved CategoryCode, included empty DeterminantValue and StartDate. For requested Manual M or Automatic A, include the validated MethodCode and omit the entire EndDate header when omitted, under the Manual or Automatic Assignment with EndDate Omitted contract. The existing Both pattern uses an empty included MethodCode and populated dates. | Verify exactly one additional assignment, the requested key, method and dates, and preservation of the parent and prior rows using a fresh AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES export. |
| Set, change or clear the assignment end date | Keep the same parent and all six assignment key inputs. Apply the Assignment EndDate Maintenance contract below, including a blank-to-date update or an explicit date-to-blank clear. | Verify one match on the original key with the requested date or empty exported EndDate, the same child count and preservation of all definitions and other assignments. |
| Set the definition end date | In the parent row supply only `Name`, `ApplicationId` and `EndDate`. Check the requested date against existing assignment intervals. Include the child CSV with headers only. | When setting an empty end date, verify that the parent exports the requested value. Verify the existing child and its end date. |
| Clear the definition end date | Use the same definition package shape with an explicitly empty `EndDate` cell. Start from a verified populated date. | Verify the same parent exports an empty end date and the child retains its populated end date. |
| Set and clear the definition audit table | Use `Name`, `ApplicationId` and `AuditTableName` with a header-only child CSV. For `AP_DOC_SEQUENCE_AUDIT`, validate the table in the target before supplying it. To clear a verified populated value, include `AuditTableName` with an empty cell. | Verify the exact supplied value after setting it and an empty exported value after clearing it. Compare other definition fields and assignments after each import, allowing for system-maintained update history. |

Omit optional columns outside the requested change. An explicit clear requires the column to be present. These checks establish the exported configuration. Other fields or numbering types, database null semantics and runtime audit logging need their own evidence. Check the current target, visible conflicts and approval for each requested write.

## Business Unit Writes

For an explicitly requested Business unit determinant, select
ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU and DocSeqBUWS, including when creating
a definition without assignments. The native BU import establishes the
definition's BU determinant type. Do not substitute the generic Payables
package or add a DeterminantType column to it. The contracts below cover
definition-only creation with Automatic, Gapless or Manual numbering and the
listed maintenance operations on an existing Automatic BU definition. Compare
a fresh populated BU export with the pre-import baseline.

| Operation | Native CSV content | Verification |
|---|---|---|
| Create a BU-scoped definition without assignments | In ORA_FND_APP_DOCSEQ_BU.csv, supply effective Name, ApplicationId, ModuleId, the selected Type A/G/M, StartDate, MessageFlag and ValidateTransactionDate. Handle InitialValue under the type-specific input/default rules, including no Manual default. Omit AuditTableName, EndDate, TableName, DbSequenceName, generated IDs and WHO/history columns. Include ORA_FND_APP_DOCSEQ_ASSIGNMENT_BU.csv with its native headers and no data rows. | Require exactly one additional matching definition in a fresh native BU export. Compare every supplied/defaulted value and the exact selected Type, inspect generated DbSequenceName, verify zero added assignments, and preserve prior definitions and assignments. A generic export alone cannot verify BU creation. |
| Create an assignment on an existing definition | Business Unit assignments support Manual M and Automatic A methods. Supply only `Name` and `ApplicationId` in the parent. In the child supply `ORA_FND_APP_DOCSEQ_BU.Name`, `ApplicationId`, `CategoryCode`, `OrganizationCode` (resolved canonical BU name), the requested validated `MethodCode`, and `StartDate`; omit the entire `EndDate` header when omitted under the determinant assignment contract below. The existing Both-method contract uses an empty MethodCode cell and populated dates. | Verify exactly one new child with the supplied key, method and dates. Compare the existing parent and prior assignments with the baseline. |
| Set, change or clear the assignment end date | Use the same parent row and all six child key inputs from the verified assignment. Apply the Assignment EndDate Maintenance contract below, including a blank-to-date update or an explicit date-to-blank clear. | Verify one row matches the original key and requested date or empty exported EndDate. Compare the child count, other assignments and definitions with the baseline. |
| Set an existing definition end date | In the parent supply `Name`, `ApplicationId` and the new `EndDate`. Include the BU child CSV with headers only. Check the requested date against existing assignment intervals. | Verify the requested end date on the parent and compare all child rows with the baseline. |

## Assignment EndDate Maintenance

This maintenance contract supports setting a blank EndDate, changing a populated
EndDate, and explicitly clearing a populated EndDate on an existing assignment
under the generic Payables or native BU route on an existing Automatic parent.
Preserve the existing assignment method, including Manual M, Automatic A or
Both represented by an included empty MethodCode cell. It does not extend
Ledger or Legal Entity maintenance or change their assignment-create contract.
This is an authoring and execution-routing contract; saved behavior must still
be verified independently in each target.

| Requested change | Included EndDate value | Readback expectation |
|---|---|---|
| Blank to date | Requested date in yyyy/MM/dd format | The same assignment exports the requested date. |
| Date to a different date | Requested date in yyyy/MM/dd format | The same assignment exports the requested date, whether shortened or extended. |
| Populated date to blank | Explicitly empty cell under the included EndDate header | The same assignment exports an empty EndDate. This establishes exported configuration, not database SQL NULL semantics. |
| No EndDate change requested | Omit the entire EndDate header | No EndDate mutation is requested. Omission is never an instruction to clear. |

Resolve exactly one existing assignment through find_payables_sequence_state
using a fresh authorized populated export of the selected native task. Preserve
the qualified parent Name, ApplicationId, CategoryCode, determinant selector,
MethodCode including null, and StartDate. The existing alternative-key contract
resolves DocSequenceId and the numeric determinant; EndDate is not part of that
key. Include only the matching Name/ApplicationId parent carrier and intended
child with its unchanged key and requested EndDate representation. Do not create
a replacement assignment or change its start date to implement maintenance.

Apply input date/null validation and the owning design interval and conflict
rules before Core preview. An explicit clear makes the candidate interval
open-ended; an extension also requires evaluation of its entire new interval.
Use the existing target reference and identity resolvers without inventing a
new API or deriving reference identity from the CSV selector alone.

Route the native package through core.data-loader with its actual active Run
Book context, evaluated task rules, immutable preview and new exact-package
approval. Obtain separate approval for a fresh post-import export of the same
task. Verify one matching original child key, the expected EndDate, stable child
count, and preservation of the parent and all other assignments. If the target
retains the old date, inserts a row, rejects the clear, or produces an uncertain
result, record the actual outcome and stop without replay or route substitution.

## Supported Assignment Scopes and Methods

| Document-sequence determinant scope | Supported assignment methods | Native FSM task | Resolver |
|---|---|---|---|
| Application-level | Manual (M), Automatic (A) | AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES | resolve_payables_sequence_contract |
| Business Unit | Manual (M), Automatic (A) | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU | resolve_payables_sequence_contract |
| Ledger | Manual (M), Automatic (A) | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEDGER | resolve_payables_sequence_contract |
| Legal Entity | Manual (M), Automatic (A) | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_LEGAL | resolve_payables_sequence_contract |

Application-level and Business Unit are supported scopes for assignment creation,
including through the Manage Payables Document Sequences task. Resolve the requested method
independently of the definition's numbering Type. This capability table does
not change the parent-Type, field, date or package qualification below, or the
separately documented Both-method behavior. For new Ledger/Legal Entity parents,
use the [combined-create contract](#ledger-and-legal-entity-definition-create-contract)
for the parent-Type and nullable method/date rules; the existing-parent
Automatic restriction below does not apply to that new-parent operation.

Separate assignment setup from runtime voucher-number consumption. Do not
reject a BU assignment solely because older product guidance mentions only
Ledger and Legal Entity determinants, or because runtime invoice behavior has
not been demonstrated. Current ledger options are policy context; do not infer
that a particular sequencing/enforcement code alone prohibits creating the
assignment. A concrete incompatibility still requires evidence and the
applicable policy rule. Keep runtime verification separate from saved-setup
readback and never alter ledger policy as a side effect.

## Manual or Automatic Assignment with EndDate Omitted

This combination is supported for candidate authoring and routing through Core
Data Loader on an existing Automatic application-level, Ledger, Legal Entity or BU definition. It extends the assignment
contract, not the definition's numbering Type. Live success remains subject to
the current target checks and independent readback; this documentation is not
evidence that an import has run successfully.

The application-level extension uses developer-provided capability evidence:
an Automatic-method assignment was created in the UI, and Manual-method
support was explicitly confirmed. This is UI capability evidence, not a live
FSM import qualification. Use the existing generic package, parent/child
matching and shared omitted-column contracts below; validate the exact target
schema and operation through Core and independently verify the saved result.
The observed example's category is not a default or a replacement for the
requested category; resolve every supplied name or code in the target master.

Select the native FSM task, service and members from the determinant package
table above. Include only `Name` and `ApplicationId` in the matching parent
carrier. The child contains that scope's qualified parent reference, matching
`ApplicationId`, resolved `CategoryCode`, the scope's selector, validated
`MethodCode` and `StartDate`; exclude the entire `EndDate` header.

| Scope | Qualified child parent reference | Child selector and target value | Numeric identity for overlap |
|---|---|---|---|
| Application-level | FND_APP_DOCSEQ.Name | DeterminantValue = empty included cell | Null determinant with blank parent determinant type; not zero |
| Ledger | FND_APP_DOCSEQ_LEDGER.Name | DeterminantValueLedgerName = resolved ledger Name | LedgerId |
| Legal Entity | ORA_FND_APP_DOCSEQ_LEGAL.Name | LegalEntityIdentifier = resolved legal-entity identifier, not display name | LegalEntityId |
| Business Unit | ORA_FND_APP_DOCSEQ_BU.Name | OrganizationCode = canonical active BU name | BusinessUnitId |

1. Obtain authorized fresh selected-scope definition/assignment and category exports. Resolve
   the parent uniquely, confirm its Automatic Type and Payables application,
   and resolve the supplied invoice category through the category master.
   For application-level, confirm the parent has blank determinant type, retain
   the included empty DeterminantValue, and require no ledger, legal entity or BU
   identity. Use AP_MANAGE_PAYABLES_DOCUMENT_SEQUENCES with DocSeqWS and its
   FND_APP_DOCSEQ.csv / ORA_FND_APP_DOCSEQ_ASSIGNMENT.csv members; the common
   FND_MANAGE_DOCUMENT_SEQUENCES export remains read-only evidence.
   For a nonblank scope, resolve the determinant uniquely through its existing
   identity resolver and use the selector and numeric ID in the table above. Verify any required
   ledger/legal-entity association and current consuming-application sequencing
   policy through the existing policy resolver when the requested operation
   requires it. Apply the supported assignment-scope contract above; do not
   turn unverified runtime voucher consumption into a setup-authoring blocker.
2. Resolve the requested Manual or Automatic method using
   `resolve_payables_enabled_code`, verifying its enabled,
   effective assignment-method meaning in the target. Include that nonblank
   `MethodCode`; do not infer it from the parent's Type or use an empty Both cell.
3. Use `yyyy/MM/dd` for the supplied StartDate. If the user requests today's
   date, resolve it in the user's timezone at intake and persist that date.
   Omitted EndDate means an open-ended new assignment: remove its entire child
   CSV column, with no blank cell, literal NULL or invented future date. This
   create contract does not authorize clearing an existing assignment's EndDate;
   use the separate Assignment EndDate Maintenance contract for that operation.
4. Apply the accepted overlap predicate with candidate E null. Compare across
   sequences for the same application/category and resolved determinant context,
   using the exact accepted predicate. For application-level use its both-null
   determinant branch with blank existing parent type; do not equate a blank
   determinant to zero or a ledger ID. For nonblank scopes compare the resolved
   ID and parent determinant type (LEDGER, LE or BU).
   The requested method conflicts with an intersecting assignment of the same
   method or Both; Manual and Automatic alone do not intersect. A matching
   existing child key requires reconciliation, not a claimed new insertion.
5. Preserve the selected scope's native metadata and members, minimal parent carrier and only the
   intended child. Retain current privileges, consumer eligibility, exact Core
   task binding, task-rule evaluation and immutable preview/approval gates.
6. After import status/errors, obtain approval for a fresh export of the same FSM task. Verify
   exactly one added child with the resolved parent/application/category/determinant,
   requested Manual or Automatic method and StartDate, and an empty exported EndDate. Compare
   the parent and all prior assignments with the baseline. Report empty export
   text without claiming database SQL NULL or runtime transaction validation.

This existing-parent assignment extension does not qualify other parent numbering
types or combined parent creation. New Ledger/Legal Entity definitions with or
without assignments use the separate Ledger and Legal Entity Definition-Create
Contract above. Existing generic/BU assignment EndDate
set and clear operations use the separate maintenance contract above.
Ledger and Legal Entity maintenance remains outside these create contracts.
No determinant scope inherits another scope's package,
approval, policy evidence or successful import result.

## BU Definition-Create Contract

| Contract item | Native BU route | Boundary |
|---|---|---|
| Task and service | ORA_FND_MANAGE_DOCUMENT_SEQUENCES_BU; oracle.apps.fnd.applcore.docseq.webservice.DocSeqBUWS | The enclosing Payables task/Run Book association remains separate. Preserve its real Core binding; do not relabel either identity to bypass rejection. |
| Native package | Preserve ASM_SETUP_CSV_METADATA.xml, ORA_FND_APP_DOCSEQ_BU.csv, ORA_FND_APP_DOCSEQ_ASSIGNMENT_BU.csv and the target's parent/child hierarchy | Obtain the exact target BU template or populated export through the approved Shared exporter. A generic or other determinant package is not a substitute. |
| Determinant scope versus assignment | Explicit Business unit scope selects the native BU service; a definition-only candidate has no assignment data rows | No specific BU identity, OrganizationCode, category or assignment dates are required solely to create the definition. Resolve these only when supplied or required by a separately requested assignment or policy check. |
| Type and field behavior | Definition-only creation supports Automatic A, Gapless G and Manual M on the same native BU route, with the documented type-specific input/default rules and omitted columns above | This does not extend maintenance contracts to other types or qualify explicit audit settings, optional-field setting/clearing, combined parent-and-assignment creation, migration or transaction numbering. Do not silently change the requested Type or route. |
| Optional and generated fields | Omitted audit/end-date/table values may export empty; the BU export exposes generated DbSequenceName | Empty exported text does not establish database SQL NULL. Generated values are not user inputs or defaults. |
| Import and independent result | Use core.data-loader for exact native ZIP preview, contextual approval, one submission, status/errors and applicable ProcessLog; use the approved fresh BU export for readback | Current target references, scoped collision checks, privileges and active Run Book binding remain required. Existing exceptions or approvals are not reusable authorization for a new request. |

Use each target's native BU metadata, reference lookups and current-state checks. Separate business fields from system-maintained update timestamps and login fields when comparing the selected row. For generic writes use the generic contract above. Existing-parent Ledger and Legal Entity assignment creation with Manual or Automatic method and omitted EndDate uses the determinant assignment contract above; new parents with or without assignments use the Ledger and Legal Entity Definition-Create Contract. BU audit changes and clears, Ledger/Legal Entity maintenance, migration and transaction numbering require separate evidence. Apply each visibility exception or approval only to its authorized request.

## Import Access Boundary

| Capability | Required access evidence | Limit |
|---|---|---|
| Generic FSM CSV import resource | Executing identity has ASM_SUBMIT_IMPORT_SETUP_DATA_PROCESS_PRIV or ASM_SETUP_AND_MAINTENANCE_PRIV or ASM_SUBMIT_EXPORT_SETUP_DATA_PROCESS_PRIV under the existing Required Privileges contract | Alternatives, not cumulative; resource access does not prove downstream task write access |
| Determinant-specific service and FSM orchestration | Selected FSM task/service and Core executor access checks for the target and operation | Verify the executing identity's effective manage-sequence and FSM orchestration access |
| Production submission | Target-bound active project/Run Book and exact Core Data Loader preview approval | Source export access, successful reads and prior nonproduction approval do not authorize production writes |

## Shared CSV Transport and Field Qualification

| Behavior | Source-backed contract | Qualification limit |
|---|---|---|
| Date representation | Shared CSV converter accepts consistent yyyy/MM/dd within a date column and normalizes to yyyy-MM-dd | Use the exact task schema. The generic StartDate contract supports yyyy/MM/dd round-trip; other date/time variants need their applicable contract |
| Omitted column | Attribute is absent for every row of that CSV member | No per-row preservation is represented by an empty cell; separate incompatible column-presence groups |
| Empty or quoted-empty cell | Shared parser produces an explicit null for an included field | Field-specific nullability, insert-only rules and requested clears still apply |
| Literal NULL | Remains text at parser stage | Never invent a null token |
| Generated and history fields | Omit generated IDs, automatic DbSequenceName and exported WHO values for new candidates; shared seed framework protects history on updates | Do not copy another environment's generated identities; exact operation acceptance still belongs to its task |
| AuditTableName | The generic Automatic, native BU A/G/M definition-only and native Ledger/Legal Entity A/G/M create contracts permit omission when no audit setting is requested. On an existing generic Automatic definition, supply the target-validated AP_DOC_SEQUENCE_AUDIT value to set it or an included empty cell to clear it. | The generic maintenance contract does not extend to BU/Ledger/Legal Entity updates. Validate requested values in the target and confirm the resulting configuration. Runtime audit records and database null semantics require separate evidence. |

No request values are authoritative tenant references merely because they appear
in a source export or prompt. The live resolvers below own reference identity,
current state and policy. No local lookup authority is declared.

For name-collision evidence, apply
[Scoped Uniqueness and Reporting](ora_design_enforcement.md#scoped-uniqueness-and-reporting).
Qualified complete supported exports can establish a scoped no-match result
without exporting enterprise/seed-set columns. Keep unrestricted database
assurance separate; missing fields alone do not make the scoped result fail.

## Generic Export Contract

The generic task uses DocumentSequencesLoader with moduleType APPLICATION,
moduleKey AP and mode search. Its objects are FND_APP_DOCSEQ and child
ORA_FND_APP_DOCSEQ_ASSIGNMENT. Validate the selected target's exact service and
scope metadata; this package covers the generic determinant scope.

| Package Member | Export Fields | Interpretation |
|---|---|---|
| FND_APP_DOCSEQ.csv | Name, ApplicationId, AuditTableName, CreatedBy, CreationDate, EndDate, InitialValue, LastUpdateDate, LastUpdateLogin, LastUpdatedBy, MessageFlag, ModuleId, StartDate, TableName, Type, ValidateTransactionDate | Definition export fields; this header omits determinant type and does not establish writable fields or a stable sequence ID |
| ORA_FND_APP_DOCSEQ_ASSIGNMENT.csv | FND_APP_DOCSEQ.Name, ApplicationId, CategoryCode, DeterminantValue, MethodCode, StartDate, CreatedBy, CreationDate, EndDate, LastUpdateDate, LastUpdateLogin, LastUpdatedBy | Child assignment schema; apply the parent/matching contract and separately qualify the requested child write behavior |
| ASM_SETUP_CSV_METADATA.xml | ObjectShortName, ObjectType, ProcessType, ProcessStatus, ProcessEnv, ProcessRelease, BusinessObjectShortName, XmlNodePath and scope-value metadata | Inspect task identity, business-object coverage and actual application scope before interpreting rows |

Use the documented date contract and resolve the target Payables ApplicationId.
Record package identity, actual API ProcessId, retrieval time, row counts and
coverage in the project. A metadata placeholder ProcessId is not the job ID.

## Determinant Export Contracts

Use these native member and parent-reference names, revalidated against the
selected task's target package. Templates provide schemas, not setup rows or
proof of inventory completeness.

| Scope | Definition CSV | Assignment CSV | Assignment Parent Reference | Assignment Determinant Field |
|---|---|---|---|---|
| Generic | FND_APP_DOCSEQ.csv | ORA_FND_APP_DOCSEQ_ASSIGNMENT.csv | FND_APP_DOCSEQ.Name | DeterminantValue: long |
| Ledger | FND_APP_DOCSEQ_LEDGER.csv | ORA_FND_APP_DOCSEQ_ASSIGNMENT_LEDGER.csv | FND_APP_DOCSEQ_LEDGER.Name | DeterminantValueLedgerName: string |
| Legal entity | ORA_FND_APP_DOCSEQ_LEGAL.csv | ORA_FND_APP_DOCSEQ_LEGAL_ASSIGNMENT.csv | ORA_FND_APP_DOCSEQ_LEGAL.Name | LegalEntityIdentifier: string |
| Business unit | ORA_FND_APP_DOCSEQ_BU.csv | ORA_FND_APP_DOCSEQ_ASSIGNMENT_BU.csv | ORA_FND_APP_DOCSEQ_BU.Name | OrganizationCode: string |

All determinant-specific definition files contain the generic definition columns
listed above plus DbSequenceName. All assignment files contain their qualified
parent-reference column, ApplicationId, CategoryCode, their scope-specific
determinant field, MethodCode, StartDate, CreatedBy, CreationDate, EndDate,
LastUpdateDate, LastUpdateLogin and LastUpdatedBy. There is no DeterminantType
column in these packages: selecting the correct task/object determines the
scope. Do not add a made-up column or substitute the generic object's numeric
DeterminantValue for the named determinant field in another task.

For lookup output binding, the resolved ledger Name corresponds to
DeterminantValueLedgerName; the resolved LegalEntityIdentifier corresponds to
the identically named legal assignment column. Neither uses LedgerId or
LegalEntityId as its exported determinant representation. The BU template uses
OrganizationCode, which finBusinessUnitsLOV does not return in the documented
identity lookup. The supplied BU contract resolves the canonical BusinessUnitName to OrganizationCode;
write that canonical name as the value in the OrganizationCode column. Do not rename the column to BusinessUnitName or substitute BusinessUnitId or a ledger/LE ID.
Check import readiness separately for the selected task and target.

Join each selected assignment to its definition by scope-qualified parent Name
and ApplicationId, and to its category by CategoryCode plus ApplicationId. An
unmatched parent or application mismatch blocks the affected row; a completed
package alone does not establish complete cross-application coverage.

The template XML pairs XmlAttributeList with XmlAttributeTypeList by position;
CSV header order can differ. Qualified parent-reference columns derive their
type from the parent Name field and are not listed as child XML attributes.
Field shapes and business input requirements are owned by ora_input_validation.md.
Template types do not define requiredness, nullability, defaults, lengths or
per-operation writable fields. Use ora_input_validation.md and the selected
operation's rules for those constraints. Explicit clears and unexported generated
values retain their separate verification limits.

The accepted loader list bindings map ledger Name to LedgerId,
LegalEntityIdentifier to LegalEntityId, and OrganizationCode to OrganizationId,
each filling the stored assignment DeterminantValue. The parent association
uses DocSequenceId. Its assignment entity alternative key is DocSequenceId,
ApplicationId, CategoryCode, DeterminantValue, MethodCode and StartDate.
Use the parent/assignment matching contract for parent resolution and child
identity; model relationships alone do not authorize a requested update.
Selecting a loader's export filter does not itself establish creation defaulting
for the unexposed DeterminantType attribute.

## Category Export Reference Contract

Use Manage Document Sequence Categories, task
FND_MANAGE_DOCUMENT_SEQUENCE_CATEGORIES, business object FND_APP_DOCSEQ_CATEGORY,
as the reference export for document-sequence category names and codes. The
effective setup-task catalog records AvailableFlag, ExportImportSupportedFlag
and CSVExportImportSupportedFlag as Y. Revalidate the catalog and task/object
relationship in the selected workflow; these flags do not qualify category writes.

The project router selects shared.setup-export.task-level-export for this exact
task when the request needs a category reference export. Request populated data
with its explicit --data option; the default template/specification export cannot
resolve category names. Use the category task's own catalog metadata and project
export destination. Reuse a completed package only when its environment, release,
application/enterprise scope and freshness are appropriate for the request.
The category resolver retrieves the original completed process result; it does
not submit or retry an export. Missing evidence returns this dependency to the
router without launching another task from the Payables resource.

The category data package contains
FND_APP_DOCSEQ_CATEGORY.csv and ASM_SETUP_CSV_METADATA.xml. Its exact CSV headers
are Code, ApplicationId, CreatedBy, CreationDate, Description, LastUpdateDate,
LastUpdateLogin, LastUpdatedBy, ModuleId, Name and TableName. XML metadata types
ApplicationId as long, CreationDate and LastUpdateDate as dateTime, and the
remaining fields as string. The category code column is Code, not CategoryCode;
the display-name column is Name, not CategoryName. Category creation is outside
this task, so these fields define a lookup schema, not a category-create payload.

For Payables invoice categories, verify ApplicationId against the AP scope
and require TableName AP_INVOICES_ALL.
AP_CHECKS_ALL identifies payment categories and must not
be selected for an invoice request. Include custom and unassigned invoice
categories; no predefined invoice-type list limits the reference lookup.
Match Name or Code exactly within that scope. Carry the selected Code into
the assignment's CategoryCode and the same ApplicationId into its application
context. Join category keys by ApplicationId plus Code. The export contains no
enterprise, determinant or category effectivity fields; it cannot independently
prove an enterprise-specific restriction or assignment eligibility.

Revalidate these members, headers, metadata and scope on each selected package.
Do not borrow column names from the separate common document-sequence text loader
or derive the category catalog from existing sequence assignments. The category
export is reference evidence; it is not another determinant-specific sequence
inventory and does not establish import behavior.

## Identity Lookup Sources and Scope

- [GL ledger lookup pattern](../../../general-ledger/specify-ledger-options/ora-resource/ora_reference_lookups.md)
  and [Oracle Ledgers LOV, 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-ledgerslov-get.html).
- [Oracle Legal Entities LOV, 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-legalentitieslov-get.html)
  documents the legal-entity identity lookup.
- [Payables BU-to-ledger lookup pattern](../../manage-invoice-options/ora-resource/ora_reference_lookups.md)
  and [Oracle Financial Business Units LOV, SCM 26D](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/fasrp/op-finbusinessunitslov-get.html).

Use the documented FSCM collection contracts for identity reads; identity alone
does not establish every consumer or assignment eligibility condition.

These GETs resolve reference identities only. They do not establish enterprise
membership, complete Payables applicability, legal-entity/ledger associations,
sequence usage, or the writable DeterminantValue representation. Those checks
remain with their owning unresolved contracts. The GL options task's category
restriction is not copied into this task's general ledger identity lookup.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_payables_sequence_export_objects | Before selecting an export task or evaluating package coverage | Selected Fusion environment; required determinant scopes and exact task codes from Export Object Mapping; category reference task FND_MANAGE_DOCUMENT_SEQUENCE_CATEGORIES with expected object FND_APP_DOCSEQ_CATEGORY when applicable; BOSS authentication through core.fusion-api.fsm-rest-client | GET /api/boss/data/objects/ora/commonSetup/tasks/v1/taskBusinessObjects through the declared Core client | task.$id, task.taskName, businessObject.businessObjectShortName, businessObject.$id, businessObjectId and hasMore | Match task.$id exactly; compare each returned businessObject.businessObjectShortName with the required determinant or category reference object; paginate with $limit and $offset until hasMore is false before declaring a relationship absent; do not search only for a nonexistent TaskCode response field | task.$id -> selected_task_code; businessObject.businessObjectShortName -> expected_business_object_code; record relationship coverage and source time | Missing or conflicting mapping blocks that scope; preserve all applicable objects and request qualification rather than substituting FND_APP_DOCSEQ |
| resolve_payables_sequence_contract | Before evaluating the selected operation or preparing a native package | Exact task, target environment, release, requested scope, original export/template ProcessId and selected FSM task code | GET /fscmRestApi/resources/11.13.18.05/setupTaskCSVTemplateExports/{TaskCode}/child/SetupTaskCSVTemplateExportProcess/{ProcessId}/child/SetupTaskCSVTemplateExportProcessResult/{ProcessId}/enclosure/FileContent via the shared result helper in template-only mode; populated schema also available through find_payables_sequence_state | Exact task/service, member names, XmlAttributeList, XmlAttributeTypeList and XmlNodePath | Match the target schema, native scope and operation to the Generic Definition-Create Contract, Generic Payables Writes, Business Unit Writes or Ledger and Legal Entity Definition-Create Contract. For new Ledger/Legal Entity parents verify the selected native service establishes its determinant without child rows, or supports the documented parent-first child hierarchy when assignments are requested. Resolve fresh target references and current state. | Typed package and field-specific candidate qualification for the selected scope, separate from live success | Identify the particular unsupported field, operation or missing target evidence. Apply the documented checks to supported operations; do not reject Ledger/Legal Entity creation solely under the former assignment-only boundary. |
| resolve_payables_ledger | A user-supplied ledger requires resolution, or the user explicitly requests the ledger list | Selected environment and exact ledger Name or explicitly supplied LedgerId; selected project Core read route | GET /fscmRestApi/resources/11.13.18.05/ledgersLOV with q=Name='<ledger-name>' or q=LedgerId=<ledger-id>; omit the identity predicate only for an explicit list request; apply the identity collection rules below | LedgerId, Name, LedgerTypeCode, LedgerCategoryCode, ChartOfAccountsId, CurrencyCode, PeriodSetName; items, count, hasMore, limit, offset | Page to hasMore=false; select exactly one exact name or ID match with LedgerTypeCode L. If name and ID are supplied, both must agree. Do not select ledger sets or inherit the GL options task's category restriction. List mode returns every visible ledger of type L with its category and never chooses one | Resolved LedgerId and Name plus returned ledger category, chart, currency and calendar context; lookup provenance. These are reference identities, not an authored import payload | Zero exact matches: request a corrected reference; multiple matches: request an explicit matching ID; conflicting name/ID, non-L row, missing identity or incomplete response blocks selection. Access or transport failure is not not-found |
| resolve_payables_legal_entity | A user-supplied legal entity requires resolution, or the user explicitly requests the legal-entity list | Selected environment and exact Name, explicitly supplied LegalEntityId or LegalEntityIdentifier; selected project Core read route | GET /fscmRestApi/resources/11.13.18.05/legalEntitiesLOV with q=Name='<legal-entity-name>', q=LegalEntityId=<legal-entity-id> or q=LegalEntityIdentifier='<legal-entity-identifier>'; omit the identity predicate only for an explicit list request; apply the identity collection rules below | LegalEntityId, Name, LegalEntityIdentifier, EffectiveFrom, EffectiveTo; items, count, hasMore, limit, offset | Page to hasMore=false; require exactly one exact match and agreement with every additionally supplied identity. Keep display Name, LegalEntityIdentifier and LegalEntityId distinct. Return effective dates as evidence without assuming current or assignment-date eligibility. List mode returns visible identities and dates without selecting one | Resolved LegalEntityId, Name, LegalEntityIdentifier and returned effective dates; lookup provenance. Identity alone does not prove association to a ledger or valid sequence assignment | Zero exact matches: request correction; multiple name matches: request a matching LegalEntityIdentifier or ID; conflicting identities, missing identity or incomplete response blocks selection. No guessed ID, first-match selection or legal-entity creation |
| resolve_payables_business_unit | A BU reference is supplied for inspection/export, needed for a selected BU assignment, or the BU list is explicitly requested | Selected environment and exact BusinessUnitName or explicitly supplied BusinessUnitId; selected project Core read route | GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV with q=BusinessUnitName='<business-unit-name>' or q=BusinessUnitId=<business-unit-id>; omit the identity predicate only for an explicit list request; apply the identity collection rules below | BusinessUnitId, BusinessUnitName, ActiveFlag, PrimaryLedgerId, LegalEntityId; items, count, hasMore, limit, offset | Page to hasMore=false; select exactly one exact name or ID match with ActiveFlag true and agreement with any supplied second identity. Preserve returned ledger/LE IDs, including nulls, as context; never manufacture them. List mode retains active/inactive status without selecting a BU. A BU identity does not qualify an export criterion or Payables BU sequence configuration | Resolved BusinessUnitId for target identity/overlap and canonical BusinessUnitName for OrganizationCode, active status and returned PrimaryLedgerId/LegalEntityId context; lookup provenance. For assignment require the canonical name to resolve uniquely to the same target ID; do not substitute a BU's ledger or LE | Zero exact matches: request correction; multiple matches: request an explicit matching ID; inactive selected BU, conflicting identity or incomplete response blocks selection. Access failure is not absence. Do not construct a BU item URL from BusinessUnitId; use the documented OrganizationCode name binding for assignments |
| resolve_payables_category | A category name or code requires resolution for an assignment, or category listing is explicitly requested | Selected environment/release and verified Payables application scope; requested invoice or payment context; exact supplied category Name or Code, unless listing; actual API ProcessId from a completed populated FND_MANAGE_DOCUMENT_SEQUENCE_CATEGORIES export authorized through shared.setup-export.task-level-export | GET /fscmRestApi/resources/11.13.18.05/setupTaskCSVExports/FND_MANAGE_DOCUMENT_SEQUENCE_CATEGORIES/child/SetupTaskCSVExportProcess/{ProcessId}/child/SetupTaskCSVExportProcessResult/{ProcessId}/enclosure/FileContent through the shared export result helper; this lookup does not submit an export | ASM_SETUP_CSV_METADATA.xml task, environment, release, status, object and scope metadata; FND_APP_DOCSEQ_CATEGORY.csv fields Code, Name, ApplicationId, TableName, Description and ModuleId; audit columns are provenance only, not assignment inputs | Require the exact task/environment, completed data-export provenance and FND_APP_DOCSEQ_CATEGORY coverage. Match ApplicationId to verified AP context and, for invoice requests, TableName=AP_INVOICES_ALL. Inspect all applicable rows; require one exact Name or Code match and agreement if both are supplied. Reject cross-application and payment-table matches for invoices. Explicit list mode returns covered names/codes with table context without selection; require independently qualified enterprise and assignment eligibility when the decision needs them | Name -> resolved category display name; Code -> assignment CategoryCode; ApplicationId -> assignment application context; TableName, Description and ModuleId -> reference context only. Preserve package hash, original API ProcessId, retrieval time, scope, row counts and schema provenance; no category ID or enterprise field is supplied by this export | Missing package, template-only data, incomplete scope or changed schema blocks resolution and returns the reference-export dependency. Zero exact matches requires correction; multiple name matches require a matching explicit code. Unknown enterprise restriction blocks claims requiring it. Never guess an invoice-type-to-category mapping, select the first row or create a category |
| read_payables_ledger_policy | The requested consuming application requires ledger sequencing-policy evidence | Selected environment, verified ledger and legal-entity association where required, and actual ProcessId of an authorized populated GL_SPECIFY_LEDGER_OPTIONS export | GET /fscmRestApi/resources/11.13.18.05/setupTaskCSVExports/GL_SPECIFY_LEDGER_OPTIONS/child/SetupTaskCSVExportProcess/{ProcessId}/child/SetupTaskCSVExportProcessResult/{ProcessId}/enclosure/FileContent through the shared result helper; this lookup does not submit an export | Exact ledger identity and current Sequencing By, Enforce Document Sequencing for Payables and Enforce Chronological Order on Document Date when applicable, decoded using the owning task schema | Match the exact target ledger; require policy and association evidence for the selected determinant. BU assignment creation with Manual or Automatic method is supported by the assignment contract above; runtime voucher consumption is a separate qualification. No policy is inferred from a BU name or copied from source to target | Current policy and association evidence, or an explicit unsupported/missing policy finding; record provenance and freshness | Missing settings, unqualified decoding or absent association blocks only a policy decision required by an applicable rule, not assignment setup merely because runtime consumption is unverified; route actual policy gaps to the owning ledger task without changing policy |
| find_payables_sequence_state | Source inventory, target scoped collision/equivalence/overlap checks and independent post-import readback | Separate source and target identities, required supported application/determinant scopes, exact tasks and actual ProcessId for each authorized populated export; declared filters and visibility limitations | GET /fscmRestApi/resources/11.13.18.05/setupTaskCSVExports/{TaskCode}/child/SetupTaskCSVExportProcess/{ProcessId}/child/SetupTaskCSVExportProcessResult/{ProcessId}/enclosure/FileContent through the shared result helper; this lookup does not submit an export | Exact task/service metadata, definition and child members, parent Name, application and requested fields; category, determinant selector, method and dates when applicable; coverage and export-filter evidence | Qualify environment, task and data mode independently for source and target. Search exact Name across required supported applications/scopes using Scoped Uniqueness and Reporting. Join parent by Name plus application for consistency; compare child full key after selector resolution when applicable. After approved import, use a fresh exact-task export to compare intended values, applicable links and unchanged baseline | Scoped field-level comparison, counts, actual export ProcessIds/timestamps, coverage and separate unrestricted-uniqueness limitation | Missing required supported coverage, stale/truncated data, restrictive filters, known access exclusions or unmatched parent block the affected decision. Missing enterprise/seed-set columns alone do not block scoped validation. Missing usage, association or saved-field evidence still blocks a decision that requires it. A completed import job is insufficient |
| resolve_payables_application_module | Qualifying the explicit application and module of a new definition | Selected target, application identity and module identity | Follow the [FSM REST client’s BOSS routing](../../../../../../core/fusion-api/fsm-rest-client/SKILL.md) and use GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/$en/taxonomyNodes/$views/applicationLOV and GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/$en/taxonomyNodes | Application userModuleName and alternativeId, module moduleKey, moduleName and moduleGUID or verified moduleId | Page both collections. Match the selected application exactly and corroborate the numeric alternativeId as ApplicationId against target application evidence such as a populated sequence/category export. Match the module exactly and verify its identifier represents the target ModuleId. An ambiguous display name requires a qualified key or ID | Verified ApplicationId and exact ModuleId for the entity's ApplicationPVO and ApplTaxonomySeedDataPVO references. Preserve integer and string precision respectively | Block the unmatched reference or unverified identifier. Do not derive ModuleId from a category or use a module key as its ID |
| resolve_payables_enabled_code | Validating Type or a supplied nonblank MethodCode | Selected environment, FND_DOCUMENT_SEQUENCES_TYPE and candidate code | GET /fscmRestApi/resources/11.13.18.05/standardLookups/FND_DOCUMENT_SEQUENCES_TYPE/child/lookupCodes via the Core REST client for the selected route | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive and paging metadata | Require the exact applicable enabled and effective code. For a method also confirm the meaning for assignment use. A null method covers both methods | Verified code and meaning | An unavailable lookup, ambiguous method meaning or disabled code blocks that selection |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Request contains a display name or guessed identifier | Treat it as a lookup input, not proof of an existing reference or access grant. |
| Ledger, legal-entity or BU identity GET | Use the selected project workflow's core.fusion-api.fsm-rest-client handoff to core.fusion-api.rest-api-client and its standard Fusion REST client, scripts/fusion_rest_client.py. Read that client's references/fusion-rest-api.md before execution. Use the selected environment's standard FSCM authentication, not the BOSS token route. Do not call these APIs directly from authoring or bypass incomplete task planning. |
| Identity query construction | Send onlyData=true, the resolver's listed item fields, limit=500, offset=0 and orderBy=<resource identity field>:asc. Preserve count, hasMore, limit and offset in the collection envelope. Encode query parameters with the declared Core client and safely encode q literals without changing name case, punctuation or internal whitespace; never interpolate raw user text into a URL or shell command. Use the explicit input kind to distinguish names, numeric IDs and legal-entity identifiers. |
| Identity collection pagination | Require a valid items array, integer count/offset/limit and boolean hasMore. Check the returned offset and count against the requested page and actual items; continue with offset increased by the returned count until hasMore=false. A repeated page, nonprogressing or empty page with hasMore=true, failed later page, or missing pagination metadata means incomplete evidence. limit=500 is a page size, not an inventory limit. Never decide no match or uniqueness from a partial response. |
| Identity list versus user selection | List only when explicitly requested; return visible records with their IDs, names and eligibility context. A list does not select an identity and does not prove unrestricted environment coverage. A name-based or ID-based selection requires one exact matching record across the complete result. Do not silently broaden a failed exact-name request into a near-match selection. |
| Identity fields and evidence | Preserve full ID precision; compare numeric and string ID representations without rounding. Require the selected ID and name, retain only returned context, and record environment, release, resolver, retrieval time, supplied match key, paging completion and sanitized evidence reference under the selected project. A null or missing relationship/effectivity value is not proof of an association or eligibility. Do not add tenant values or credentials to these reusable resources. |
| Category reference export selection | Use the conditional FND_MANAGE_DOCUMENT_SEQUENCE_CATEGORIES dependency and its populated data export through the project router. A generic Payables task export alone does not provide the category master. A generic-task-only request does not implicitly authorize a category export. |
| Category package qualification | Validate the actual task, environment, release, completed data-export process, FND_APP_DOCSEQ_CATEGORY metadata, actual CSV schema and application/enterprise coverage before matching rows. Preserve the original API ProcessId rather than a metadata placeholder. Missing or empty files, a template ZIP, stale evidence or unknown filters do not prove that a category is absent. |
| Category names for any invoice type | Match Name and Code from the qualified category export, including custom or unassigned categories. Resolve AP application context and use TableName=AP_INVOICES_ALL for invoices. Do not restrict the lookup to Interest, Standard or Credit invoices, use invoice-type LOV labels as category names, infer the full category master from assignments, or select AP_CHECKS_ALL payment categories for an invoice request. |
| Category lookup result boundary | Preserve category code and name as distinct values and retain application/scope context. Exact matching requires complete applicable package evidence; a bounded candidate list is not a selection. Category identity lookup does not create categories, qualify sequence assignment writes or replace the independent assignment linkage/eligibility contract. |
| Endpoint, fields, pagination or mapping is unknown | Stop at the incomplete contract. Do not derive an API from a table name or use diagnostic SQL as an execution route. |
| Implementation symbol is supplied | Use only the documented lookup contract. Do not turn a Java method, PL/SQL symbol, seed-data filename or review URL into a live lookup endpoint. |
| Runtime/schema contradicts a documented model rule | Report the specific mismatch and required correction without reopening unrelated rules. Do not invent a default for a field whose contract has none. |
| Checking existing numbering configuration | Read definitions and assignments without calling next-value allocation or consuming a voucher number. |
| Stale or incomplete read evidence | Refresh through the selected Core read/export route once its contract is established; no mutation may use a partial inventory. |
| Export selection spans determinant types | Resolve each required task/object pair through the export-object resolver; the project router selects any additional shared export operation. This resource does not execute or order other setup tasks. |
| Common ledger/legal/BU export is selected for Payables | Validate its supported application criterion or returned application scope before treating it as Payables-only. Do not invent a criterion or assume the generic task's AP filter carries over. |
| Process completes with only generic objects | Return the available subset and missing determinant scopes; do not infer full inventory from COMPLETED, a valid ZIP or object presence alone. |
| Package contains empty assignment data | Report zero exported assignment rows, not zero assignments in Fusion; retain the coverage limitation. |

## Task Nodes

Rule ID inventory for this task: APDS.VALIDATE_INPUT (10),
APDS.RESOLVE_REFERENCES (20), APDS.CHECK_DEPENDENCIES (30),
APDS.APPLY_CREATE_DEFAULTS (35), APDS.ENFORCE_DESIGN (40), APDS.RETURN_RULE_RESULTS (50),
APDS.DIAGNOSE (90), and RETURN_ISSUES (100). IDs identify workflow nodes;
resolver names identify lookup definitions. No ID is reused for another node.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APDS.RESOLVE_REFERENCES | step | 20 | reference_lookup | resolved->APDS.CHECK_DEPENDENCIES;blocked->APDS.DIAGNOSE | APDS.VALIDATE_INPUT | stop | Resolve native Ledger/Legal Entity A/G/M new-definition contracts with zero or requested children; resolve supplied identities without adding assignments, and each requested child's category, native determinant selector and independent method. Use the proposed parent Name and generated-ID inheritance for new parents; retain existing-parent application-level Manual/Automatic assignment and generic/BU EndDate maintenance contracts, exact existing-child resolution and current target schema checks |
