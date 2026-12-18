# Accounting Class Usages Reference Evidence

## Evidence Authority

Use target-native FSM specifications and setup-data exports
as authoritative evidence. Local resolvers inspect the captured artifacts.
When an applicable reference fact is missing, the live node obtains it through
`core.fusion-api.rest-api-client` with core authentication in the bound target.

Bind evidence to project, target, release, task, producer, capture time, scope
and completeness. Resolve paths canonically inside the project; exports belong
beneath its exports directory and remain untracked. Desired values and source
constants do not establish target setup. Reuse consistent, current evidence.

## Live Lookups

Run only the selected GETs for facts missing from compatible target evidence.
Use the core client's query arguments, same-origin link checks, pagination and
read-error policy. Verify the resource and requested fields through describe.
Retain the target, scope, capture time and completeness with each result. A
lookup receipt supplements the native baseline. Ownership, siblings, native
operation support and stored changes still require FSM evidence.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| verify_acu_application | Missing destination application identity | Supplied application name, short name or target ID | GET /fscmRestApi/resources/11.13.18.05/subledgerApplicationsLOV/describe then GET the collection | ApplicationId, ApplicationShortName, ApplicationName | Match all supplied values on one row. Use a target-supported exact predicate or follow all pages within authorized scope | Application identity receipt for resolve_acu_program. Use the native short-name field bound by the specification | Report ambiguity, disagreement, missing access or incomplete scope for the affected process |
| verify_acu_ledger | Missing destination identity for a nonblank ledger | Ledger name or target ID | GET /fscmRestApi/resources/11.13.18.05/ledgersLOV/describe then GET the collection | Name, LedgerId | Match every supplied identifier exactly, with a supported predicate and complete pagination for the selection | Canonical name and ID receipt for resolve_acu_ledger | Block affected lookup on zero, multiple, conflicting or incomplete results. Explicit global scope needs no ledger GET |
| verify_acu_class | A proposed class needs target lookup evidence | XLA_ACCOUNTING_CLASS, supplied class code or meaning, language and evaluation date | GET /fscmRestApi/resources/11.13.18.05/attributeDerivationEntityObjects/describe then GET the collection using the scoped query below | LookupType, LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive | Require one exact effective match for all supplied identifiers | Target accounting-class code and eligibility evidence for resolve_acu_domains | Report missing, ambiguous, inactive, out-of-date or inaccessible results for the affected membership |

## Accounting Class Labels

Use the core REST client to query `attributeDerivationEntityObjects` in the
target environment. Restrict `q` to `LookupType='XLA_ACCOUNTING_CLASS'` and
add an exact predicate for the supplied `Meaning` or `LookupCode`. Include
both predicates when both identifiers are supplied. For example, pass
`q=LookupType='XLA_ACCOUNTING_CLASS';Meaning='Accounts Payable'` as one query
argument. Escape input as a query literal and let the client encode the URL.

Follow pagination for the selection. Require one matching row, an enabled
flag and an evaluation date within its inclusive start and end dates. An
open date bound imposes no restriction on that side. Record the target,
language, requested value, returned code and eligibility fields. Use that
code for the membership. Report a missing match, ambiguity or inconsistent
identifiers before preparing the affected membership.

The enabled flag uses the Y/N assignment contract and target-native
field representation. A change to that flag alone needs no class-domain GET.
If a selected producer cannot return a required fact, report the exact gap.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_acu_fsm_contract | All operations | Target task specification, native manifest and core task binding | Reconcile XLA_MANAGE_ACCOUNTING_CLASS_USAGES and target. Resolve members, fields, relationships, portable keys, supported operations, null representation and export criteria. Match the native CSV members and qualified headers to the task metadata. | Native mapping, operation support and scope | Block affected operation with exact missing/contradictory contract; never manufacture schema |
| resolve_acu_program | Process/application needed | Target process baseline and application references | Match ProgramCode plus ProgramOwnerCode; resolve name uniquely in application context and reconcile all identifiers. Resolve ApplicationShortName or ApplicationShortNameXLA to destination application | Process, ownership, portable application and before-state | Missing update blocks; creation needs proven absence. Ambiguity needs business disambiguation, never first-row selection |
| resolve_acu_assignments | Assignment/child or enabled checks | Target usage and class rows in the scope required by the operation | Assignment key is ProgramCode, ProgramOwnerCode, AssignmentCode, AssignmentOwnerCode. Membership adds AccountingClassCode. Resolve the selected usage and its affected memberships for a class-only change. For an activation or ledger move, check all enabled usages for the same process and ledger | Before-state, parent links, usage ownership and operation-specific coverage | Report the missing fact if filtered exports omit a required row. An omitted usage or membership cannot establish absence |
| resolve_acu_ledger | Nonblank ledger or ledger change | Target ledger reference evidence from active workflow | Resolve canonical LedgerName uniquely and reconcile supplied target LedgerId. Null means global bucket, never default ledger | Target LedgerName/LedgerId or explicit global bucket | Block unresolved/ambiguous ledger; do not reproduce source first-row choice |
| resolve_acu_domains | Accounting Class or usage Status supplied | XLA_ACCOUNTING_CLASS and the assignment's XLA_ACTIVE_INACTIVE status domain | Resolve AccountingClassName to one accounting-class code and reconcile any supplied code. For Status, interpret English Active as Y and Inactive as N. Accept equivalent Yes/No, Boolean or Y/N input. Resolve localized status labels using target meanings. Check the flag against the supported native field representation | Canonical AccountingClassCode or assignment EnabledFlag for the supplied field, with original input retained | Report the affected field for an unknown label or conflicting inputs. Existing class assignments alone establish only their recorded membership |
| resolve_acu_owner_context | Create/copy, update/delete or ownership review | Captured customer-scoped FSM export, native owner metadata and workflow/session context | Read existing process and usage ownership from native evidence and derive creation ownership from the native session. Do not use display Created By as ownership evidence | Customer-owned scope, existing ownership and customer creation context | Report predefined or unresolved ownership before preview; do not substitute owner codes |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Missing evidence | Acquire through shared.setup-export.task-level-export or supported reference producer selected by workflow; these local resolvers initiate no external operation |
| Scoped export | Verify the process Name and ProgramOwnerCode criteria supported by the target before requesting the approved scope |
| Application-only migration | Published full accounting-rule migration guidance says usages migrate for all applications regardless of application selection. Require proven target task scope or approval of broader scope before export; filtering after download is not scoped acquisition |
| Portable references | The native CSV layout omits ApplicationId, AssignmentId, LedgerId and AcctgClassAssgnsId. Import resolves application short names/LedgerName and regenerates child IDs by alternate keys. Preserve target-native portable representation |
| Immutable source | During Task Hook evaluation, inspect the native members of the final ZIP retained by core preflight. Bind the rule results to that archive's SHA-256. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ACU.VERIFY_REFERENCES | step | 5 | reference_lookup | verified->ACU.CHECK_EVIDENCE;not_required->ACU.CHECK_EVIDENCE;blocked->ACU.HANDLE_ERROR | none | stop | Own Live Lookups. Run application and ledger reads when required. Use the class lookup for unresolved labels or required target facts. Record not_required when local evidence suffices |
| ACU.CHECK_EVIDENCE | decision | 10 | evaluate_result | resolved->ACU.VALIDATE_INPUT;blocked->ACU.HANDLE_ERROR | ACU.VERIFY_REFERENCES | stop | Own Local Lookups. Evaluate captured FSM evidence with applicable reference receipts |
