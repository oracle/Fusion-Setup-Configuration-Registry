# Target reference lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| find_standard_message_by_name | Before every CREATE preview | Proposed Names and bound target | GET /api/boss/data/objects/ora/erpCore/receivablesSetup/v1/receivablesCustomerStatementStandardMessagesView | customerStatementStandardMessageId, name | Page by stable customerStatementStandardMessageId ordering and compare exact Names locally. Qualify scope and freshness before clearing a name. | Per-name matches or qualified zero, target, provider, scope and time | A hit blocks CREATE. An inconclusive or failed selected read selects the FSM data export for unresolved names. |
| resolve_standard_message_type | After duplicate clearance when a current type receipt is unavailable | Proposed Type values and Receivables lookup STANDARD_MSG_TYPES, view application 222 | GET /fscmRestApi/resources/11.13.18.05/genericLookups and its lookupCodes child collection | LookupType, then LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive | Use LookupTypeFinder with LookupType=STANDARD_MSG_TYPES and ViewApplicationId=222, then page lookupCodes. Match exact active code or one localized label. | TextUseType and target lookup evidence | An absent, disabled or ambiguous choice blocks the affected design. A verified current target lookup receipt can supply the same evidence. |

The Receivables Setup v1 registration maps the collection above to the RODS
view receivablesCustomerStatementStandardMessagesExtract. The BO maps Name
directly to AR_STANDARD_TEXT_B.NAME. The view declares list operations and
has no type, date or language filter. Its type accessor joins on the lookup
code with a left outer join. A similarly named translation collection only
provides child details. Source registration was verified in the Receivables
Setup v1 API definition and its collection GET test on the 26.10 maintenance branch.
[Oracle 26D business view](https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreReceivablesSetup_ReceivablesCustomerStatementStandardMessage.html)

Use the shared BOSS REST adapter with the target's BOSS scope. Request
`$fields=customerStatementStandardMessageId,name`,
`$orderBy=customerStatementStandardMessageId:asc`, `$limit=200` and the
native `$offset` progression. Scan once for
the batch. Keep int64 identifiers lossless. Reject missing identity fields,
repeated IDs or pages, uncertain pagination and wrong target responses. An
exact hit clears the question of existence even when the result cannot prove
absence for other keys. [Oracle 26D collection parameters](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/Collections.html)

To accept zero, require all pages, task-wide access to the base rows across
types and effective dates, and current RODS coverage. Qualify with target
visibility, freshness evidence and deployment controls, including a known
row of each relevant type and future or ended rows when available. Deployment
evidence can establish the same coverage. A successful HTTP status alone
leaves absence unresolved.

If BOSS GET is known infeasible before selection, use an authorized Data Extract
of the same RODS view when available. Require a full snapshot with the same
identity fields, scope, successful completion and a current replication
watermark. If neither BOSS method is usable before selection, check for a
documented public ADF GET for the same base entity and qualifier. The
Oracle 26D Financials public endpoint list has no qualifying Standard Messages
collection. On the current contract this branch selects FSM without a network
probe. A future deployed public ADF route must have a reviewed request
and field contract before use. If a selected API read fails or cannot prove
absence, go directly to FSM. [Oracle 26D Financials REST endpoint list](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html)

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| find_standard_message_in_export | API unavailable, failed or inconclusive | Completed target FSM data-export receipt and corresponding ZIP | Compare each exact Name against AR_STANDARD_MESSAGE.csv under the task metadata and full visibility requirements below | Target, scope, export process, timestamp, ZIP digest and per-name counts | Match blocks CREATE. Qualified zero clears it. Unknown coverage blocks. |
| resolve_standard_message_languages | For requested translation rows | Target import-session language and target installed-language evidence | Resolve exact Oracle language codes and confirm each requested additional language is installed and differs from the import language | Import-session code and canonical additional Language values | Missing or ambiguous language evidence blocks that design. |

For the FSM fallback, delegate an unrestricted current **data** export for
Financials → Receivables → Manage Standard Messages with `--data`, using the
shared task-level exporter. Record target, task, source selection, completed
process, time, scope and ZIP digest. Verify the archive and metadata task
identity, parent and translation members, the unique header and nonblank
Name for every parent row. The exporter must have full visibility, including
ended and future rows. A header-only data export needs independent completion
and coverage evidence. A template, filter with uncertain scope, or prior
attachment leaves the outcome unknown. Keep conflicting results and
reconcile them before a new preview.

For the type receipt, qualify the finder result and follow only the documented
lookupCodes child collection link on the bound HTTPS origin. Use the shared
ADF client, cover all child pages and evaluate enabled status and effective
dates for the target's current date. Reuse an equivalent current target
receipt when already available.
The observed choices map to Brazilian legal message → JLBR_LEGAL_MSG,
Holiday → HOLIDAY, Legal message → JLZZ_LEGAL_MSG, and Promotional →
PROMOTIONAL. The UI uses STANDARD_MSG_TYPES and filters its effective
choices. Resolve a tenant-specific or translated label against the same
domain. An observed export value alone does not establish an active target
choice. Source evidence is the Receivables TextUseTypeVVO and
ArLookupTypeSD seed definitions. [Oracle generic lookups REST reference](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-get.html)

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SM.BOSS | decision | 30 | reference_lookup | clear->SM.REFERENCES;existing->SM.ERROR;infeasible->SM.ALTERNATE;inconclusive->SM.FSM | SM.INPUT | continue | Use find_standard_message_by_name when the BOSS GET is feasible and record coverage for every key |
| SM.ALTERNATE | decision | 40 | evaluate_result | clear->SM.REFERENCES;existing->SM.ERROR;inconclusive->SM.FSM | SM.BOSS | continue | GET was infeasible before execution. Evaluate a qualified extract or an approved public ADF read according to the source-selection rules, else select FSM |
| SM.FSM | decision | 50 | evaluate_result | clear->SM.REFERENCES;existing->SM.ERROR;unknown->SM.ERROR | none | stop | Evaluate the current caller-delegated FSM data export for all unresolved keys |
| SM.REFERENCES | decision | 60 | reference_lookup | resolved->SM.DESIGN;blocked->SM.ERROR | none | stop | Require absence for each requested name, use resolve_standard_message_type for current type evidence, then confirm applicable language receipts |
