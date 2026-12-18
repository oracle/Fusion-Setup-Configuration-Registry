# Manage Subledger Accounting Options Reference Evidence

## Evidence Authority

The developer explicitly selected target-generated FSM exports/specifications
and target setup evidence supplied by the active runbook as authoritative local
inputs. The Local Lookups resolvers read only those captured artifacts. A user-entered
desired value, a source-code constant, or an unproven capability assertion is not
target setup evidence. Record the producer, target environment, release or
capability context, capture time, scope, and completeness for each input.

The source-backed domain table below is authoritative for interpreting the
listed English UI labels and technical codes in the reviewed source contract.
It is not evidence of tenant enablement, privileges, or current option values.
The user may supply UI values; resolve them automatically. Do not require the
user to know lookup types, codes, physical keys, or implementation metadata.

Artifact references must resolve within the active project. Native exports stay
under its exports directory; keep customer data untracked. Never dereference an
arbitrary URL or start an export from an artifact reference. The separate live
lookup node may supplement identity evidence through the declared core REST
client. If neither source supplies a required fact, return that specific gap.

## FSM Evidence Without UI Confirmation

Do not ask the operator to confirm UI visibility, editability, enabled controls
or UI behavior, including on retries and cleanup. UI rendering conditions are
not independent gates for an FSM operation. Resolve supported fields from the
native FSM contract, current rows from the scoped baseline, identities and
conditional business facts from the declared reference reads, and active
project/task binding through core. Preserve genuine ledger/application,
transition and data-domain restrictions.

A successful reference GET/export proves only its read access. Core performs
the selected FSM operation's authorization checks at its normal validation and
approved execution gates; do not invent a separate UI-permission prerequisite
or claim write access before it is established. On an authorization denial,
follow core's policy. If a genuinely essential business fact lacks a declared
automatic evidence source, report the exact technical evidence gap and owning
resolver. Do not replace it with a UI questionnaire or browser fallback.

Reuse consistent, environment/application/ledger-bound evidence in the active
workflow while its release, scope and freshness remain valid. Do not re-ask
facts already established; refresh changed or stale facts through their owning
automatic route. Source-code constants alone never prove current tenant setup.

## Application-Scoped FSM Exports and Specification

Resolve the canonical ApplicationShortName before every new export, including
baseline, update readback, cleanup reconciliation and restore readback. For
multiple authorized applications, issue a separate scoped export per application.
Missing or ambiguous application identity blocks dispatch; never export the
whole task and select an application only after download.

Use shared.setup-export.task-level-export in populated data mode only when the
request authorizes configuration data retrieval. Follow the owning export
workflow's authorization requirements and reuse existing approval for the same
operation and scope; do not add a separate accounting-options approval prompt.
Supply this confirmed task
criterion through its structured export-criteria argument/file:

```json
[{
  "TaskCode": "XLA_MANAGE_SUBLEDGER_ACCOUNTING_OPTIONS",
  "BusinessObjectCode": "XLA_SUBLEDGER",
  "AttributeSet": "Set1",
  "AttributeName": "ApplicationShortName",
  "AttributeValue": "<resolved-canonical-application-short-name>"
}]
```

Replace the placeholder with the canonical identity; do not send it literally.
The scope qualifier is ApplicationShortName on XLA_SUBLEDGER. The option data
portable key remains ApplicationShortNameXLA; never substitute the option
business objects or LedgerName as guessed export criteria. The application
export can contain multiple ledgers. Select the exact requested ledger/object
locally for the change; no other application may be retrieved. Before using an
export, require terminal native success, matching target/task, the expected
application scope in its metadata, and agreement of every option row's canonical
ApplicationShortNameXLA key with the requested application. Ignore the obsolete
ApplicationShortName data column for this check; it is not the export qualifier
or the portable option-row key. Treat any canonical-key mismatch as a scope failure.

Reuse a retained target-generated specification when environment/task/release
and native CSV/XML field contracts agree with the fresh scoped baseline.
A populated scoped package can supply its own native member, header, field-type
and path contract; require separate evidence only for facts it does not expose.
Do not launch another template job merely because this is a new run. The shared
template-only endpoint cannot accept application criteria: do not invoke that
unfiltered route from this skill. For a template-only request, use a compatible
existing specification, or report the scoped-template route limitation without
retrieving setup data or broadening the request. Unsupported/rejected scope
never permits an unfiltered export, another endpoint or an automatic POST retry.

## Live Lookup Boundary

The active workflow selects the needed reads, environment, identities and scope
before this node runs. Use core.fusion-api.rest-api-client and its standard
Fusion route, delegating authentication to core.auth.fusion-oauth-authentication.
Read configuration through core/auth/fusionEnv.properties; never copy environment
values or credentials into this skill. These are GET-only reference checks.
They do not change the FSM import mode or verify current option values.
Metadata availability and collection-query availability are separate checks:
a successful describe response does not establish that a finder or exact query
works. A failed response is never an empty collection or absence evidence.
The same request can succeed and later fail; do not infer a permanent encoding,
filter or header defect from one response. For HTTP 500 on a declared GET,
apply the bounded read-retry policy in ora_error_handling.md inside the lookup
node before choosing its outcome. A recoverable 500 is not an immediate blocker.
Preserve completed pages and retry only the failed page; report an incomplete
lookup only if required evidence remains unavailable after the retry budget.

Describe the selected resource before relying on its fields, queryability or
finder binds. Use only returned supported predicates; escape input values with
the client's query mechanism. Follow all pages needed for exact cardinality.
Preserve evidence of visibility and scope; a successful LOV response proves
neither manage permission nor full data access. Select only the required
resolvers below. If none is needed, return not_required without an external call.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| verify_option_lookup_domain | A requested enum or Boolean value needs target-domain validation; only the domains of changed fields | Exact lookup type from Source Domain Mappings, XLA lookup view identity, selected language and evaluation date | GET /fscmRestApi/resources/11.13.18.05/genericLookups/describe; GET its collection with finder=LookupTypeFinder;LookupType=<type>,ViewApplicationId=602 after confirming the finder/binds; follow the one matched parent's returned lookupCodes child link through the core origin guard, with limit/offset pagination | Parent LookupType and ViewApplicationId; child LookupCode, Meaning, EnabledFlag, StartDateActive and EndDateActive; retain links until child traversal finishes | Require exactly one parent in the XLA view and complete successful child coverage. Match the original technical code or UI meaning using UI Value Resolution. Validate enablement and applicable date bounds for new assignments, then apply context restrictions. ViewApplicationId 602 is the reviewed product lookup view, not the owning subledger's tenant ApplicationId; do not substitute the latter or silently query standardLookups view 0 | Unique canonical code, original UI value, target meaning/language, enabled/date result, lookup type/view and completeness receipt | Zero or denied results are unavailable evidence, not an invalid user label or authority to change REST security. Apply the source-domain policy below for supported source-defined labels; report target validation as unavailable and follow the policy's blocking conditions. Never guess another lookup view, create a code, or ask the user for its mapping |
| verify_application_capabilities | A changed field needs FAH mode, valuation support or application balance-default interpretation | Canonical application identity from verify_subledger_application; exact required capability set | GET /fscmRestApi/resources/11.13.18.05/accountingHubApplications/describe, then collection scoped by the described ApplicationId or ApplicationShortName predicate; retrieve one agreeing row and its returned self link if required | ApplicationId, ApplicationName, ApplicationShortName, ValuationMethodFlag, MaintainSupportingReferenceBalancesFlag; ImplementationModeCode and ApplicationTypeCode only if exposed in target describe | Reconcile all identities and explicit returned Boolean values. A positive exact row under the reviewed resource predicate proves a non-seeded SIMPLIFIED application; absence does not prove seeded origin, non-FAH mode, false valuation or false defaults. Convert true/false or Y/N according to the described representation. Do not call the Boolean application default a ledger Y/Z/N maintenance mode | Scoped capability receipt, source predicate basis where used, explicit valuation/default facts and unavailable-field list | Use the Conditional Evidence Producers table for seeded applications or missing required fields. Do not invent false defaults, infer from names or numeric ranges, query another application's row, or block unrelated fields |
| verify_transaction_definition | Assigning a nonblank TAD or enriching an existing assigned identity; not needed for an explicit clear alone | Canonical application; supplied definition code, optional type/name/context; ledger ChartOfAccountsId from verify_ledger_identity or matching runbook evidence | GET /fscmRestApi/resources/11.13.18.05/transactionAccountDefinitions/describe, then its collection using target-described queryable application and supplied identity predicates via core query arguments; use only a target-confirmed scoped finder if predicates are unsupported. Follow all pages in the application scope | AccountDefinitionCode, AccountDefinitionTypeCode, AmbContextCode, ApplicationId, ApplicationShortName, Name, ChartOfAccountsId, ChartOfAccountStrInstCode, Status and Description where exposed | Reconcile canonical application ID/short name and every supplied identifier. Require one full application/context/code/type key across the complete query scope; returned type/context can resolve omitted input only when unique. Preserve explicit null COA versus omitted field. Validate current-edition eligibility, non-inactive status and null-or-matching ledger COA as described below | One complete definition receipt already containing application, accounting context, code, type, status, COA and provenance; no separate operator context/type/status confirmation | Block conflicting, ambiguous, inactive/incompatible or incomplete required evidence. Zero rows or an exhausted GET failure do not prove global absence; complete consistent already-authorized evidence may resolve definitions outside REST coverage. Never invent a finder bind, create/activate a definition, or use UI confirmation |
| verify_subledger_application | The active workflow requests current application identity validation or needs to normalize a supplied name/short name | Every supplied application name, short name and optional ID | GET /fscmRestApi/resources/11.13.18.05/subledgerApplicationsLOV/describe, then its collection with fields=ApplicationId,ApplicationName,ApplicationShortName; follow returned next links through core's origin checks, or target-supported pagination | ApplicationId, ApplicationName, ApplicationShortName | Compare every supplied identifier exactly against the complete collection and require one agreeing row. A supported exact predicate may narrow scope only when its query succeeds and complete coverage is established. Do not require membership in accountingHubApplications | Canonical identity and complete match receipt; map ApplicationShortName to the FSM ApplicationShortNameXLA only through the target specification | Block the affected identity on zero, ambiguity, disagreement, failed pagination or incomplete visibility; one successful page with hasMore true cannot establish uniqueness or absence. Never infer implementation mode, seeded origin or valuation from membership |
| verify_ledger_identity | Ledger selection or TAD COA compatibility needs current evidence | Exact ledger name and optional supplied ID | GET /fscmRestApi/resources/11.13.18.05/ledgersLOV/describe, then its collection with target-supported exact Name predicate and fields projection; otherwise complete declared ledger retrieval | LedgerId, Name, LedgerCategoryCode and LedgerTypeCode where exposed; ChartOfAccountsId is required for nonblank TAD assignment | Require one exact ledger and agreement with supplied ID/category facts. For a TAD require an explicit ChartOfAccountsId; never substitute a chart structure instance ID | Canonical ledger identity, category where exposed, ledger COA and complete-scope provenance | Stop on zero/many/mismatch or missing required COA. Do not ask for manual UI evidence; report the exact unresolved reference field |
| verify_event_class_identity | The active workflow needs current event-class identity evidence | Canonical application, supplied EventClassCode and/or EventClassName, and optional process-category context | GET /fscmRestApi/resources/11.13.18.05/accountingEventClassesLOV/describe, then its collection with finder=findByApplication;bindApplicationId=<resolved ApplicationId> only after verifying that finder and bind | ApplicationId, EventClassCode, EventClassName, ProcessCategoryCode | Exhaust application-scoped pages and compare supplied code/name locally; do not put EventClassName in q. Reconcile any supplied process category. This is event-model identity evidence, not proof of initialized option rows | Canonical application/event-class receipt; retain EntityCode and the ledger-bound full child key from the FSM evidence | Block ambiguous or mismatched required context. Unsupported finder or missing EntityCode evidence is a technical gap, not permission to synthesize a child key |
| verify_journal_category_label | A proposed category label needs current existence validation | Exact user journal category name and the proposed portable category key when supplied | GET /fscmRestApi/resources/11.13.18.05/journalCategoriesLOV/describe, then its collection with onlyData=true, limit=<runbook page size>, offset=<current offset>; begin at the first page and continue while hasMore is true using returned pagination metadata | UserJeCategoryName and JeCategoryName from each returned row; retain the native collection shape without requiring a fields projection or q filter | Compare UserJeCategoryName exactly in memory across all pages and require one match. Validate offset progress and reject repeated or incomplete pages. Reconcile a portable key only when the target response/specification explicitly proves its mapping. JeCategoryName is the target internal name, not an automatic alias for FSM JeCategoryKey | Category existence and internal-name receipt, complete-pagination evidence and any independently proven portable mapping | Block zero/ambiguous labels, conflicting keys or failed/incomplete retrieval. A failed server-side label filter is not absence; this declared collection route supplies independent evidence. Label existence alone does not establish JeCategoryKey |
| verify_subledger_origin | Seeded/custom origin is relevant and the active workflow requests current classification | Canonical application identity and source-proven XLA_OWNER_TYPE code from Application Origin Domain, supplemented by target domain evidence when available | GET subledgerApplicationsLOV/describe at the same versioned base above, then its collection with finder=findByAppTypeCode;appTypeCode=<source-proven-or-target-verified-code> after confirming the finder and bind | ApplicationId, ApplicationName, ApplicationShortName; the type attribute itself may be hidden | Require the exact canonical application in the completely evaluated requested type scope. The ApplicationTCLookupVA source binding proves the domain meaning; exact target finder membership proves this application's origin. Do not derive origin from an ID range, use zero to prove the opposite type, or equate origin with implementation mode | Origin receipt tied to domain provenance, finder and canonical identity | Unsupported finder, service failure, incomplete scope or conflicting membership blocks only origin-dependent decisions; no circular request for an operator-provided domain code |

These contracts reuse the application and event-class lookups in Manage Account
Rules and Manage Subledger Application, and the ledger identity lookup in
Attribute Defaulting Rules. Do not use accountingHubApplications absence to
classify an application as seeded, or its presence to replace the reviewed
ImplementationModeCode branch. The reviewed REST VO hides ApplicationTypeCode
from the payload and exposes its filter through findByAppTypeCode; that origin
filter is distinct from the accounting-options ImplementationModeCode test.
REST fields omitted by those resources still
require target evidence from the local resolvers below.

### TAD Reference Resolution

Apply FSCR TAD Assignment Policy in ora_input_validation.md before these
definition/COA lookups. Resolve one canonical numeric ApplicationId through
verify_subledger_application or its matching captured identity receipt.
ApplicationId > 30000 is FAH under this user-directed TAD policy and rejects
nonblank assignment; ApplicationId <= 30000 continues through normal definition
eligibility checks. No accountingHubApplications query or separate FAH receipt
is required for this threshold. Missing/invalid/ambiguous or conflicting IDs
block application identity resolution. Do not perform definition/COA lookups merely
for a paired clear or an omitted, unchanged assignment.

1. Resolve the canonical application ID/short name. Obtain the exact ledger
   through verify_ledger_identity, including ChartOfAccountsId after confirming
   that field in its describe response. Bind both receipts to this target.
2. Describe transactionAccountDefinitions. When the target exposes the reviewed
   queryable fields, use core query arguments for
   `q=ApplicationShortName='<canonical-short-name>';AccountDefinitionCode='<supplied-code>'`,
   `onlyData=true`, the workflow page limit and subsequent offsets as needed.
   Escape values through core's query mechanism. For a supplied name instead of
   code, use its described Name predicate and resolve the returned code. Add
   supplied context/type predicates only when described and supported. Do not
   add an unverified context default, type or finder bind.
3. Reconcile every supplied identifier with the complete application-scoped
   result. Require one full key; use its returned AmbContextCode and technical
   AccountDefinitionTypeCode when not supplied. Two candidate contexts/types
   are ambiguity, not permission to select the first. Missing required fields
   remain a technical evidence gap.
4. Evaluate the established current-edition/status contract and compare COA:
   explicit null definition COA is unrestricted; otherwise its ID must equal
   the ledger ChartOfAccountsId. Never compare it with a chart structure
   instance ID. Map the resolved code/type to native FSM columns only.
5. The receipt supplies reference details, not the current ledger assignment.
   Use the application-scoped XLA_LEDGER_OPTION baseline for assignment state.
   On explicit removal, validate the blank final pair without querying an empty
   definition. No step asks the operator to inspect the UI.

### Transaction Definition Coverage

The TAD REST resource supplies definition details, not the ledger assignment or
the application's complete transaction-account-type setup. That separate setup
controls UI selector rendering and is not an additional row-enumeration or UI
confirmation gate for this FSM route. Definition owner type,
application seeded/custom origin and FAH implementation mode are separate facts.
A customer definition can belong to a seeded application; do not exclude the
application merely because the REST resource filters definition owner type.

The reviewed REST VO declares findByAcctDefCode, findByAppId and findByCOAId,
but its view criteria require an application bind that is not explicitly mapped
in those finder declarations. Do not invent the external bind syntax or assume
the finders work. Use a finder only after target metadata and a successful scoped
request establish its complete bind contract; otherwise use the declared
collection route. A COA-equality-only query cannot establish the complete eligible
set because a definition with an explicitly null COA can also be eligible.

Source paths below are relative to fusionapps; they establish implementation
rules, not evidence that a particular target has exposed the resource. The REST
contract was verified in the requested ADE view and through the configured
target's core REST client. Describe, complete collection retrieval and an exact
application/context/code/type query with the requested fields each returned
HTTP 200; the exact query returned one agreeing row. This verifies the tested
read contracts, not a particular ledger assignment or universal release support.
Re-describe on the selected target before execution; finder binds remain untested.
The returned ApplicationId/ApplicationShortName and AmbContextCode establish
application/accounting context directly; do not call those facts missing when
already present in a unique complete receipt. A successful query under the
verified REST contract's current-edition compiled-metadata join supplies that
coverage fact; it does not need a duplicate operator attestation. Preserve the
Status value and evaluate its established non-inactive meaning automatically;
unknown status/domain meaning is a technical gap, never a request to inspect UI.
For assignment, combine this receipt with the exact ledger's ChartOfAccountsId
and native FSM field support. Do not require a separate owner-type label when
the returned technical type already identifies the exact supported definition.

| Evidence | Relative source | Establishes |
|---|---|---|
| REST registration and fields | fin/components/ledger/xla/transactionAccountBuilder/restModel/adfmsrc/oracle/apps/financials/subledgerAccounting/transactionAccountBuilder/restModel/applicationModule/rest/r131805/TransactionAccountBuilderRestAM_TransactionAccountDefinitionVOResources.xml and restModel/src/oracle/apps/financials/subledgerAccounting/transactionAccountBuilder/restModel/view/TransactionAccountDefinitionVO.xml under the same transactionAccountBuilder root | Resource name, full application/context/code/type key, definition fields, owner-type exclusion, current-edition compiled-metadata join and finder declarations |
| Definition type domain | fin/components/ledger/xla/transactionAccountBuilder/model/src/oracle/apps/financials/subledgerAccounting/transactionAccountBuilder/model/entity/AccountDefinitionEO.xml | AccountDefinitionTypeCode is validated against XLA_OWNER_TYPE; obtain target code meanings rather than hardcoding labels |
| Assignment compatibility | fin/components/ledger/xla/sharedSetup/accountingOptions/model/src/oracle/apps/financials/subledgerAccounting/sharedSetup/accountingOptions/model/view/TransactionAcctDefVVO.xml | Same application, current-edition compiled metadata, non-inactive status, and either explicit null COA or equality with the selected ledger COA |
| Field applicability and selected values | TransAcctTypeVVO.xml beside TransactionAcctDefVVO.xml, and uiModel/view/LedgerOptionVO.xml under the same accountingOptions package | Application-specific transaction-account-type rows; ledger/application-bound definition LOV maps the selection to definition code and type |

[Oracle Financials 26D TAD guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/faipp/setting-up-transaction-account-definition.html)
documents definition setup and subsequent ledger/subledger assignment. It does
not establish this REST contract. The 27A documentation endpoint was unavailable
when checked; verify the latest release and target capabilities at execution.

## Source Domain Mappings

These are reviewed English seed meanings, not a casing algorithm. The lookup
view is XLA (ViewApplicationId 602). Source: FinXlaSharedObj/XlaLookupTypeSD.xml
and the corresponding ledger/launch VO accessors in the reviewed FusionApps
source. A retained target domain takes precedence for its translated meanings
and enabled/effective status; conflicting code semantics require a contract
review rather than choosing the convenient source.

| Native Field | Lookup Type | UI Meaning to Code | Applicability |
|---|---|---|---|
| RoundingRuleCode | XLA_ROUNDING_RULE | Up = UP; Down = DOWN; Nearest = NEAREST | Ledger options; no valuation, origin, journal-history or daily-balancing dependency |
| AcctReversalOptionCode | XLA_REVERSAL_OPTIONS | Switch debit and credit = SIDE; Change sign = SIGN | Ledger options; label matching ignores case under UI Value Resolution |
| TransferToGlModeCode | XLA_GL_TRANSFER_MODE | Summarize by general ledger date = A; Summarize by general ledger period = P; Group by general ledger date = E; Group by general ledger period = F | Exclude legacy D; FAH SIMPLIFIED excludes E/F; P requires non-daily-balanced ledger evidence; do not infer that all generic values are available |
| CalcSrBalanceFlag | ORA_XLA_CALC_SR_BALANCE_MODE | All = Y; Nonzero balance only = Z; None = N | Three-state maintenance enum, not Boolean; restrictions and transitions remain in design enforcement |
| EnabledFlag, CaptureEventFlag, EnableSubmitPostingFlag, StopOnErrorFlag | XLA_YES_NO | Yes = Y; No = N | Only fields supported by the selected native object; UsePrimaryLedgerAmtFlag maps to capture through the source contract and is not an independent flag |
| AccountingModeCode | XLA_ACCOUNTING_PROG_MODE | Draft = D; Final = F | Historical launch field; accept an explicit request only when native support is verified; not a visible control in the supplied system-options page |
| SummaryReportFlag | XLA_REPORT_LEVEL | Detail = D; Summary = S; No report = N | Enum despite its Flag suffix; never convert Detail or Summary to Y; historical field support is checked separately |
| AccountingModeOverrideFlag, SummaryReportOverrideFlag, SubmitGlPostFlag, SubmitGlPostOverrideFlag, SubmitTransferOverrideFlag, SubmitTransferToGlFlag | XLA_YES_NO | Yes = Y; No = N | Historical launch fields; preserve omitted storage and do not expose unsupported edits from a CSV header alone |
| MergeAcctOptionCode | XLA_MERGE_OPTIONS | Replace third party = CHANGE; None = NONE; Transfer third party control account balances = TRANSFER | UI control is commented in reviewed source; preserve unchanged value; an explicit edit requires a separately established supported FSM operation |
| AccountDefinitionTypeCode and ApplicationTypeCode in their separate contexts | XLA_OWNER_TYPE | User = C; Oracle = S | The reviewed SubledgerApplicationEO ApplicationTCLookupVA also binds XLA_OWNER_TYPE. This shared domain is source-proven; definition ownership, application origin and implementation mode remain distinct facts |

## UI Value Resolution

| Situation | What Happens |
|---|---|
| User gives an English UI label or a technical code | Preserve original text and field/object scope. Match the complete value against the relevant domain, first exact then Unicode case-folded with outer whitespace ignored. Require one code across all matches; code/meaning collisions block. Serialize the canonical code, never the transformed user text. Do not use fuzzy, substring or acronym matching |
| User gives a translated UI label | Use the selected request/UI language with the live domain reader and retain the language in its receipt. English seed meanings are not a translation dictionary. Ask only which language or business value was intended when genuinely ambiguous; do not ask for technical codes |
| Selecting language and evaluation date for a domain read | Send the selected language through the core client's Accept-Language header where supported. Use the run's explicit evaluation date or current environment business date; retain that basis. Check inclusive nonblank start/end bounds as FSCR assignment policy; do not claim the reviewed shared LookupVO itself applied date filtering merely because it selects date columns |
| User says enabled, disabled, checked, unchecked, true or false | For actual Boolean fields only, normalize enabled/checked/true/Yes/Y to Y and disabled/unchecked/false/No/N to N, case-insensitively. Validate the final native representation. This is FSCR input policy, not a new Oracle lookup. Do not apply it to report level or supporting-reference maintenance |
| User explicitly gives blank or asks to clear | Return explicit-clear intent before domain resolution; do not turn it into No, None, N, a default or an omitted field. For CalcSrBalanceFlag the word None is the nonblank code N, not a clear. Required/nullability and transition rules still apply |
| Target domain read is successful | Use complete target code/meaning/enablement evidence and contextual filters. A known disabled, expired, conflicting or context-prohibited code blocks even when the source seed lists it |
| Target domain API is unavailable or access-limited, but the value uniquely matches a listed source-defined code/English meaning | Resolve the label using this versioned source table; record source_contract validation and target_domain_unavailable separately. For rounding, reversal and ordinary Yes/No fields, source-defined normalization plus compatible native field/type and the core FSM validation is sufficient; do not fabricate a tenant-domain PASS or require an extra human mapping receipt. No earlier target evidence may contradict it. Context-sensitive modes still require the relevant context facts. New/unlisted/localized values require target evidence |
| Source revision is incompatible with target behavior or known target data contradicts the mapping | Block the affected field as catalog_or_metadata_mismatch. Source-domain fallback never overrides a known target restriction, an explicit authorization denial for the requested FSM operation, or an incomplete native package |
| Two UI controls have the label Processing Unit Size | Bind to the stated region: Create Accounting, Transfer to General Ledger, or an exact event class. Ask which region only if omitted/ambiguous; never copy one numeric input to all three scopes |

## Conditional Evidence Producers

This table selects producers rather than assuming a Run Book will supply
unspecified facts. Core/shared operations retain their own authorization
requirements. Delegate exports to the owning workflow without a separate
accounting-options approval gate; reuse existing approval for the same operation
and scope. Reuse valid same-target receipts.

| Required Fact | Producer and Declared Route | Applicability and Missing Evidence Behavior |
|---|---|---|
| Application mode, valuation and default maintenance | verify_application_capabilities; exact positive accountingHubApplications row and exposed capability fields. The reviewed restModel SubledgerApplicationVO predicate is APPLICATION_TYPE_CODE != S and IMPLEMENTATION_MODE_CODE = SIMPLIFIED | Positive membership may establish this predicate; zero results establish neither its inverse nor seeded status. Read valuation only for secondary capture/primary-amount changes; read application default only when explaining a stored historical null. Unknown effective display is reported as unknown, without blocking unrelated writes |
| Application origin when independently relevant | verify_subledger_origin with the source application-origin domain described below; no origin check for rounding/reversal/posting or ordinary numeric edits | Resolve only when a changed field needs origin; do not make a generic every-request dependency |
| Daily balancing | Through router, select the existing primary/secondary Specify Ledger Options skill and its documented ledger-scoped populated FSM export; consume the native EnableAverageBalancesFlag field only when present and semantically confirmed for that target contract | Required for a newly selected P transfer mode; do not confuse budgetary-control or ledger-category flags with daily balancing. If the owning contract lacks this fact, return capability_not_exposed for this choice, retain the requested value and stop that field; never ask the user to inspect the UI or mark false from absence |
| Seeded application valuation or application-default facts not returned by accountingHubApplications | Reuse a complete, environment/application-bound target registration receipt from the owning Manage Subledger Application workflow if already available; no guessed alternate endpoint | If absent, report capability_not_exposed for the requested secondary capture change. This is a supported-target limitation, not a request for operator technical metadata. Do not block primary rounding, reversal, posting, counts, or event overrides |
| Journal-history absence for changing UsePrimaryLedgerAmtFlag | Consume a current ledger/application-bound target journal-existence receipt only if already produced by an explicitly selected supported read workflow; the reviewed source JournalEntryHeaderVVO performs the corresponding XLA_AE_HEADERS existence check | No supported public journal-existence adapter was established in this source review. Do not invent one or replace it with GL journals, which do not cover all subledger journals. Mark this conditional operation capability_not_exposed before preview when no receipt exists; never claim this control is live-supported merely because other controls are ready |
| Supporting-reference reverse transition exception | No automatic feature-toggle producer is selected; apply the normal prohibition on N to Y/Z. An existing explicit, target-bound approved exception receipt can be evaluated by design enforcement | Never enable the internal override, request it as routine operator input, or require it for supported Y to Z, Z to Y, or explicitly requested disabling |
| Portable journal-category key | Reuse a current same-target category tuple from the active project, or route shared.setup-export.task-level-export for GL_MANAGE_JOURNAL_CATEGORIES after live catalog/CSV support checks. Authorization belongs to the owning export workflow, with no additional pillar approval. Match the native category display-name/internal-name/JeCategoryKey tuple in that target-generated package | This is a reference export, never an import or category creation. Use only specification-confirmed scope criteria; if none is supported, pass the exact task export scope to the owning workflow instead of guessing criteria. Preserve the native export under the project exports directory. A missing declared category contract is an actionable owning-task limitation, not authority to relabel JeCategoryName as JeCategoryKey |

## Application Origin Domain

The origin finder is optional and is not needed for most visible controls.
The reviewed accountingHubApplications source predicate excludes S (seeded)
and requires SIMPLIFIED. The separately reviewed SubledgerApplicationEO.xml
ApplicationTCLookupVA binds XLA_OWNER_TYPE and validates ApplicationTypeCode
through that accessor. Thus this source contract establishes C/User and
S/Oracle for the origin finder too; this is not an inference from TAD ownership.
Use verify_option_lookup_domain to validate this exact domain when origin is
required, then verify_subledger_origin with the source-proven code. A lookup
domain match does not itself classify an application; exact finder membership
does. Never infer implementation mode from application-origin membership.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_fsm_contract | Package preparation and validation | Matching retained target specification and/or native application-scoped baseline contract, task catalog receipt and package metadata | Exact task/target/release, application scope, member/field identities, supported operations/types and common blank policy in ora_input_validation.md; reuse compatible existing evidence without an unfiltered template export | Verified package/field/null contract, scope, support flags and provenance | Block only missing/conflicting required contract facts; no UI prompt or broad export |
| resolve_options_context | Target selection and application-sensitive changes | Native FSM contract/current scoped rows, canonical ledger/application reference receipts and core project/task/auth context; implementation mode, daily-balancing, origin, valuation and journal history only when relevant to changed fields | One exact ledger/application pair. Apply genuine business restrictions using declared automatic evidence; core owns FSM authorization. Do not require UI visibility/editability or a manual permission confirmation | Normalized FSM context, applicable capability facts and evidence references; do not equate read access with write privilege | Block an essential unresolved technical fact or actual authorization denial; no UI questionnaire, guessed fact or cross-application substitution |
| resolve_options_baseline | Existing-state and transition checks | Active runbook's populated target FSM export for ledger/launch options; scoped target application-default evidence when needed | Exact ledger/application/object key; distinguish missing row, null storage and derived display value; check capture freshness and complete requested scope | Current-state receipt, presence/null state, requested-state comparison and transition facts | Missing row is a prerequisite issue; incomplete scope is not proof of absence |
| resolve_option_domains | Lookup-backed accounting option changes | Source Domain Mappings, UI Value Resolution, verify_option_lookup_domain receipts when available, native field contract and only the required Conditional Evidence Producers | Resolve complete UI label or exact technical code uniquely under the documented source/target policy; retain original input, canonical code, validation basis and any target-domain limitation. Apply only the relevant context restrictions | Canonical values, original UI labels, source_contract or target_domain validation basis, restrictions and provenance | Block conflicting, ambiguous, unsupported or known target-invalid values; do not manufacture codes or ask the user for mappings |
| resolve_event_class_options | Category or per-event-class system changes | Application-scoped initialized native event-class row; additional declared event-model or category reference evidence only when needed by the requested change | Require one exact ledger/application/entity/event-class key. An initialized unique native row suffices for a processing-only change or clear; no separate event-model receipt is required. A category change requires its portable category mapping. Preserve the current category if present; do not invent a category column absent from the native contract | Verified child key, requested category mapping only when changed, and stored override/null state | Stop for missing/ambiguous requested identity or required category mapping; do not demand unrelated category/event-model evidence for an initialized processing-only row |
| resolve_transaction_definition | Nonblank assignment or an explicit assignment clear | Native FSM definition columns and scoped current ledger row; canonical numeric ApplicationId before verify_transaction_definition and ledger COA receipts for a permitted nonblank assignment | Apply FSCR TAD Assignment Policy first: reject nonblank assignment when ApplicationId > 30000. For ApplicationId <= 30000 require one consistent application/context/code/type, current-edition compiled coverage, permitted non-inactive status and explicit null definition COA or equality to ledger COA; no separate FAH lookup. Native field support never overrides the threshold. For explicit clear validate a complete blank pair under the common policy without an empty-code lookup; omitted assignments remain unchanged | Numeric-ID policy disposition, verified assignment or clear intent, native field mapping, compatibility, source provenance and before/after pair | Return input_validation with reason_code fah_tad_assignment_not_allowed for ApplicationId > 30000 assignment; catalog_or_metadata_mismatch for missing/invalid/ambiguous or conflicting application identity. Block conflicting definition identity, incompatible COA, inactive status, incomplete pair or required technical evidence. No definition creation/activation, invented ID, REST-absence inference or UI confirmation |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Evidence provenance or target identity is unconfirmed | Stop the evidence gate; source code proves a rule but not the target's current setup |
| Target package lacks a capability field | Resolve only genuinely required FSM business facts through a declared automatic source. UI presentation-only facts are not prerequisites; unresolved technical facts produce a precise evidence gap, never a UI confirmation request |
| Domain evidence contains labels but no technical mapping | Run the owning automatic resolver and UI Value Resolution. Ask only for business disambiguation or language when required; never ask the user to research technical codes |
| Scope or pagination is incomplete | Do not claim uniqueness, absence, or complete baseline coverage |
| Supplied evidence belongs to a different target or is stale | Reject it for execution and obtain current matching evidence |
| Needed lookup would start a Fusion operation | Only the Live Lookups node may perform its declared GETs through the selected core adapter; exports and all writes remain delegated |
| Live evidence conflicts with a supplied artifact | Stop the affected check and refresh or reconcile evidence; do not silently prefer the convenient source |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSAO.VERIFY_REFERENCES | step | 5 | reference_lookup | verified->MSAO.CHECK_EVIDENCE;not_required->MSAO.CHECK_EVIDENCE;blocked->MSAO.HANDLE_ERROR | none | stop | Own Live Lookups, Source Domain Mappings, UI Value Resolution and Conditional Evidence Producers; run only necessary declared GETs through core with bounded retry; preserve source_contract versus target_domain outcomes and not_required for unrelated facts. Reference exports remain separately delegated before captured-source validation |
| MSAO.CHECK_EVIDENCE | step | 10 | evaluate_result | verified->MSAO.VALIDATE_INPUT;blocked->MSAO.HANDLE_ERROR | MSAO.VERIFY_REFERENCES | stop | Own Local Lookups and producer completeness; require native scoped baseline and relevant context/TAD evidence, apply UI domain policy without a technical-mapping question, and stop only dependent unsupported-capability changes; no external calls or captured-source rewriting |
