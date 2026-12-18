# Accounting Class Usages Input Validation

Use the target FSM package for exact member names and column headers.
Apply the requested changes to the baseline before validating the final state.

## Native Source Preparation

For a package matching the [FSM CSV layout](#fsm-csv-layout),
use the native CSV headers, qualified parent references and translation members
below when preparing or validating a scoped source.

Keep the authorized native export intact under the active project's exports
directory. Use its task and process scope, member layout, metadata and a
compatible target specification to map the requested process, usage and class
keys. Check operation support and capture before-state for the affected rows.
When the request calls for a read, return the scoped evidence at this point.

For an import, apply the requested changes to those rows and write a separate
native input ZIP under the ignored project's artifacts directory before Data
Loader preflight. Preserve required parent relationships, member names,
portable references, encoding and field order from the native contract. Include
only requested changes and the structural rows needed to represent them. For
an update, carry forward omitted stored values and serialize an explicit clear
only as supported by the target. When restoration is part of the request,
prepare and validate the inverse from the original values before initiation.

Pass the prepared ZIP to core Data Loader. Core retains the final immutable ZIP
and verifies the preflight envelope before Task Hook evaluates the archive.
Bind preview and approval to the retained ZIP's SHA-256. If the input changes,
repeat preflight, task validation and approval. Record the prepared source reference and authorized scope in the active project.

## FSM CSV Layout

Match XLA_MANAGE_ACCOUNTING_CLASS_USAGES in ASM_SETUP_CSV_METADATA.xml to the
selected task. The layout below includes three setup objects and two translation
members. Verify actual members and headers against the current target package.

| Native member | Contents and relationship |
|---|---|
| XLA_ACCOUNTING_CLASS_USAGE.csv | Process rows. ProgramCode and ProgramOwnerCode identify a process. Children link to the exported ProgramOwnerCode and Name. The header includes Description, ApplicationShortName and ApplicationShortNameXLA. |
| ORA_XLA_ACC_ASSIGN_DEF.csv | Usage rows. The qualified process owner and name identify the parent. The row has its own ProgramCode, ProgramOwnerCode, AssignmentCode, AssignmentOwnerCode, EnabledFlag, Name and LedgerName. Its unqualified Name is the usage name. |
| ORA_XLA_ACC_CLASS_ASSIGN.csv | Membership rows. Qualified process and usage references identify the parents. The row repeats the four usage key components and adds AccountingClassCode. |
| XLA_ACCOUNTING_CLASS_USAGE_TRANSLATION.csv | Process translations. The qualified process reference and local process codes identify the parent. Name and Description are translated text, with Language and SourceLang retained. |
| ORA_XLA_ACC_ASSIGN_DEF_TRANSLATION.csv | Usage translations. Qualified process and usage references and the four local usage key components identify the parent. Name is translated text, with Language and SourceLang retained. |
| ASM_SETUP_CSV_METADATA.xml | Native task, migration-object and CSV node metadata. Match each BusinessObjectShortName to its member and use XmlNodePath and paired XmlAttributeList / XmlAttributeTypeList to interpret its local attributes. |

Read each actual CSV header by name. The metadata attribute list describes
local fields and can differ from the CSV column order. Child headers also
include qualified fields. Preserve the exported order when writing each member.

For each child row, resolve XLA_ACCOUNTING_CLASS_USAGE.ProgramOwnerCode
and XLA_ACCOUNTING_CLASS_USAGE.Name to one process, then reconcile the child's
local ProgramCode and ProgramOwnerCode to that process. For membership and usage
translation rows, also resolve ORA_XLA_ACC_ASSIGN_DEF.ProgramCode,
ORA_XLA_ACC_ASSIGN_DEF.ProgramOwnerCode, ORA_XLA_ACC_ASSIGN_DEF.AssignmentCode
and ORA_XLA_ACC_ASSIGN_DEF.AssignmentOwnerCode to the same usage as the local
four-part key. Report a missing, ambiguous or contradictory link before preview.
A translation's own Name can differ from the parent name used for linkage.

Carry the target-required translation members and relevant language rows
through scoped package preparation. Preserve unrelated translations, audit
metadata and language tags. A display-name edit requires checking every affected
parent reference and the target's translation handling before preflight. Use the
target contract to determine which related rows belong in the change set.

Preserve both application short-name columns as exported. Resolve
ApplicationShortName first, then ApplicationShortNameXLA if the first is empty.
An empty XLA column alone is valid in this layout.

## Required Groups

Use the field map below to translate business labels into the identities required
by the task. Equal display values in two fields can represent separate attributes.

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task/operation | Project binding, target, desired read/create/copy/update/delete and native contract | Block operation | Establish native support before source preparation | All requests | resolve_acu_fsm_contract |
| Process | Unique name plus application context or ProgramCode/ProgramOwnerCode; creation also needs Name and portable application | Block missing identity/value | Resolve business names; ask only for desired values/disambiguation | Process/descendant work | resolve_acu_program |
| Usage | Unique usage name under process or full assignment key; creation needs AssignmentCode, Name, EnabledFlag and owner semantics | Block required gap | Resolve existing setup; do not invent creation codes | Assignment/child work | resolve_acu_assignments |
| Class | Accounting class name or AccountingClassCode under exact assignment | Block unresolved value | Resolve accounting-class domain, not event-class domain | Class addition/change | resolve_acu_domains |
| Ledger | Canonical name or reconciled target ID; explicit blank requests global scope | Block ambiguity/unsupported clear | Resolve automatically; preserve omitted scope | Nonblank ledger or change | resolve_acu_ledger |

## Edit Page Field Map

| Page region | UI label | Meaning for the task |
|---|---|---|
| Header | Application | ApplicationName selects the process application. Resolve its portable target identity through resolve_acu_program. |
| Header | Name, Short Name, Description | Process Name, ProgramCode and Description, respectively. Short Name identifies the process within its owner scope. Preserve it when editing the display name. |
| Usages | Usage Name, Usage Short Name | Assignment Name and AssignmentCode within the selected process. Preserve the usage short name on a display-name edit. Resolve both owners from target evidence. |
| Usages | Ledger, Status | LedgerName and EnabledFlag belong to this usage row. Resolve the ledger and status using resolve_acu_ledger and resolve_acu_domains. |
| Accounting Class Assignments | Accounting Class | The control displays AccountingClassName. Resolve its meaning to AccountingClassCode and bind the membership to the selected usage's full key. The required field applies when a child row is supplied. |
| Header and Usages | Created By | DefinedByName is display information. Use the native program and assignment owner codes for ownership checks. |
| Header | Creation Date, Last Updated By, Last Update Date | CreationDate, UpdatedByName and LastUpdateDate are display-only audit information. |

Use the target FSM contract to determine writable fields and supported operations.

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Text constraints | Require nonblank ProgramCode, ProgramOwnerCode, AssignmentCode, AssignmentOwnerCode and AccountingClassCode strings up to 30 characters; required process/assignment Name up to 80; optional process Description up to 240. Respect stricter target limits | Writable input/creation | resolve_acu_fsm_contract |
| Enabled flag | Require supported Y/N after declared normalization; reject arbitrary truthy values and blank | Assignment final state | resolve_acu_domains |
| Identity | All supplied names, codes, owners and target IDs identify same row; reject conflicting/partial keys | Supplied identities | resolve_acu_assignments |
| Native shape | Check mandatory fields, types, relationships and operation representation. Reject unrelated members/unknown edits. IDs, audit and versions are not user-authored changes; preserve structural metadata only as core requires | Source preparation/validation | resolve_acu_fsm_contract |
| Omission | Preserve exact baseline storage including null | Omitted update field | resolve_acu_assignments |
| Explicit blank | Retain clear intent, never convert to omission/default. Required keys, names and EnabledFlag cannot clear. Optional Description/LedgerName clear needs supported serialization; ledger clear changes conflict bucket | Empty input | resolve_acu_fsm_contract |
| Create/update | Verify absence of the requested key for create and resolve exactly one existing row for update | Mutation | resolve_acu_assignments |
| UI placeholder | Use the intended usage short name. Reject generated placeholders in the prepared package | Prepared creation source | resolve_acu_fsm_contract |
| Empty classes | Require a nonempty class list only when target contract or explicit business requirement establishes it | Empty usage/last-class removal | resolve_acu_fsm_contract |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Target differs from expected package layout | Block affected operation | Record exact difference for review rather than force assumptions | resolve_acu_fsm_contract |
| Parent created in same package | Validate supported native topology | Preserve the relationships and order required by the target package | resolve_acu_fsm_contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACU.VALIDATE_INPUT | decision | 20 | validate_input | valid->ACU.CHECK_DEPENDENCIES;invalid->ACU.HANDLE_ERROR | ACU.CHECK_EVIDENCE | stop | Check shape, intent, native representation and required values |
